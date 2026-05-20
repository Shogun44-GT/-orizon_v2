from fastapi import APIRouter, HTTPException, Header, Depends
from fastapi.responses import Response
from pydantic import BaseModel, EmailStr
from typing import Optional
from app.models import database as db
from app.models.formations import get_all_formations, get_formations_by_domaine, get_formation_by_id
from app.services.auth import hash_password, verify_password, create_token, decode_token
from app.services.scoring import compute_all_scores
from app.services.chatbot import get_chatbot_response, build_context
from app.services.rapport import generate_rapport_pdf

router = APIRouter()

# ── Dépendance auth ──
def get_current_user(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token manquant")
    token = authorization.replace("Bearer ", "")
    user_id = decode_token(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Token invalide")
    user = db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    return user

# ════════════════════════════════
# AUTH
# ════════════════════════════════
class RegisterBody(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    password: str

class LoginBody(BaseModel):
    email: EmailStr
    password: str

@router.post("/auth/register")
async def register(body: RegisterBody):
    if db.get_user_by_email(body.email):
        raise HTTPException(status_code=400, detail="Email déjà utilisé")
    user = db.create_user(body.nom, body.prenom, body.email, hash_password(body.password))
    token = create_token(user["id"])
    return {"token": token, "user": {k: v for k, v in user.items() if k != "password_hash"}}

@router.post("/auth/login")
async def login(body: LoginBody):
    user = db.get_user_by_email(body.email)
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")
    token = create_token(user["id"])
    return {"token": token, "user": {k: v for k, v in user.items() if k != "password_hash"}}

@router.get("/auth/me")
async def me(user=Depends(get_current_user)):
    return {k: v for k, v in user.items() if k != "password_hash"}

# ════════════════════════════════
# PROFIL
# ════════════════════════════════
class ProfilBody(BaseModel):
    domaine: str
    niveau: str          # debutant / intermediaire / avance
    objectif: str        # emploi / reconversion / competences
    budget_max: float
    heures_semaine: float

@router.post("/profil")
async def save_profil(body: ProfilBody, user=Depends(get_current_user)):
    updated = db.update_user_profil(user["id"], body.model_dump())
    return {"message": "Profil sauvegardé", "profil": updated["profil"]}

@router.get("/profil")
async def get_profil(user=Depends(get_current_user)):
    return {"profil": user.get("profil")}

# ════════════════════════════════
# FORMATIONS + SCORING
# ════════════════════════════════
@router.get("/formations")
async def formations(
    domaine: Optional[str] = None,
    niveau: Optional[str] = None,
    prix_max: Optional[float] = None,
    user=Depends(get_current_user)
):
    profil = user.get("profil")
    data = get_formations_by_domaine(domaine) if domaine else get_all_formations()

    if niveau:
        data = [f for f in data if f["niveau"] == niveau]
    if prix_max is not None:
        data = [f for f in data if f["prix_euros"] <= prix_max]

    result = []
    for f in data:
        scores = compute_all_scores(f, profil)
        result.append({**f, "scores": scores})

    # Tri par compatibilité si profil disponible, sinon par score global
    if profil:
        result.sort(key=lambda x: x["scores"].get("score_compatibilite", {}).get("score", 0), reverse=True)
    else:
        result.sort(key=lambda x: x["scores"]["score_global"], reverse=True)

    return result

@router.get("/formations/{fid}/scores")
async def formation_scores(fid: int, user=Depends(get_current_user)):
    f = get_formation_by_id(fid)
    if not f:
        raise HTTPException(status_code=404, detail="Formation non trouvée")
    profil = user.get("profil")
    scores = compute_all_scores(f, profil)
    return {"formation": f, "scores": scores}

# ════════════════════════════════
# CHAT
# ════════════════════════════════
class MessageBody(BaseModel):
    contenu: str
    conversation_id: Optional[int] = None

@router.post("/chat/message")
async def chat_message(body: MessageBody, user=Depends(get_current_user)):
    profil = user.get("profil")

    # Créer ou récupérer la conversation
    if body.conversation_id:
        conv = db.get_conversation_by_id(body.conversation_id)
        if not conv or conv["user_id"] != user["id"]:
            raise HTTPException(status_code=404, detail="Conversation non trouvée")
    else:
        conv = db.create_conversation(user["id"])

    # Sauvegarder le message utilisateur
    db.add_message(conv["id"], "user", body.contenu)

    # Récupérer formations pertinentes
    domaine = profil.get("domaine", "") if profil else ""
    formations = get_formations_by_domaine(domaine) if domaine else get_all_formations()[:15]

    # Construire contexte
    formations_ctx, profil_ctx = build_context(formations, profil)

    # Historique pour Mistral
    conv_updated = db.get_conversation_by_id(conv["id"])
    history = [{"role": m["role"], "content": m["contenu"]} for m in conv_updated["messages"]]

    # Appel IA
    bot_response = await get_chatbot_response(history, formations_ctx, profil_ctx)

    # Sauvegarder la réponse
    db.add_message(conv["id"], "assistant", bot_response)

    # Top 3 formations recommandées avec scores
    top_formations = []
    for f in formations[:3]:
        scores = compute_all_scores(f, profil)
        top_formations.append({**f, "scores": scores})

    # Sauvegarder les recommandations
    db.save_recommandations(conv["id"], [f["id"] for f in formations[:3]])

    return {
        "conversation_id": conv["id"],
        "response": bot_response,
        "formations_recommandees": top_formations,
    }

@router.get("/chat/history")
async def chat_history(user=Depends(get_current_user)):
    convs = db.get_user_conversations(user["id"])
    return sorted(convs, key=lambda c: c["created_at"], reverse=True)

@router.get("/chat/history/{conv_id}")
async def get_conversation(conv_id: int, user=Depends(get_current_user)):
    conv = db.get_conversation_by_id(conv_id)
    if not conv or conv["user_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Conversation non trouvée")
    return conv

# ════════════════════════════════
# DASHBOARD STATS
# ════════════════════════════════
@router.get("/dashboard/stats")
async def dashboard_stats(user=Depends(get_current_user)):
    toutes = get_all_formations()
    convs = db.get_user_conversations(user["id"])
    profil = user.get("profil")

    scores_eco = [compute_all_scores(f)["score_ecologique"]["score"] for f in toutes]
    scores_souv = [compute_all_scores(f)["score_souverain"]["score"] for f in toutes]

    domaines = {}
    for f in toutes:
        d = f["domaine"]
        domaines[d] = domaines.get(d, 0) + 1

    domaines_list = [{"domaine": k, "count": v} for k, v in sorted(domaines.items(), key=lambda x: x[1], reverse=True)]

    return {
        "total_conversations": len(convs),
        "total_formations": len(toutes),
        "score_eco_moyen": round(sum(scores_eco) / len(scores_eco), 2),
        "score_souverain_moyen": round(sum(scores_souv) / len(scores_souv), 2),
        "domaines": domaines_list,
        "profil_complet": profil is not None,
    }

# ════════════════════════════════
# RAPPORT PDF
# ════════════════════════════════
@router.get("/rapport/pdf")
async def telecharger_rapport(user=Depends(get_current_user)):
    profil = user.get("profil")
    if not profil:
        raise HTTPException(status_code=400, detail="Complétez votre profil avant de générer le rapport")

    domaine = profil.get("domaine", "")
    formations = get_formations_by_domaine(domaine) if domaine else get_all_formations()

    top = []
    for f in formations[:5]:
        scores = compute_all_scores(f, profil)
        top.append({"formation": f, "scores": scores})

    top.sort(key=lambda x: x["scores"].get("score_compatibilite", {}).get("score", 0), reverse=True)

    pdf_bytes = generate_rapport_pdf(user, profil, top[:3])

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=rapport_orizon_{user['id']}.pdf"}
    )
