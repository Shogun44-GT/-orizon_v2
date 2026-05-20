"""
Service ChatBot — Mistral AI avec fallback mock.
"""
import os
import httpx

MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"

SYSTEM_PROMPT = """Tu es Orizon, un assistant IA spécialisé dans l'orientation en formation e-learning.
Tu connais le profil de l'apprenant et tu lui recommandes des formations personnalisées.

Tu dois :
- Être bienveillant, concis et pédagogue
- Poser des questions si le profil est incomplet
- Expliquer clairement pourquoi tu recommandes une formation
- Mentionner les scores écologique et souverain de façon simple
- Répondre TOUJOURS en français

Format de tes réponses : naturel et conversationnel, pas de listes à puces excessives.
Maximum 3 formations recommandées par réponse.
"""

MOCK_RESPONSES = [
    "Bonjour ! Je suis Orizon, votre assistant en orientation e-learning 🎓\n\nJe connais déjà votre profil. Dites-moi simplement ce que vous cherchez et je vous recommande les meilleures formations avec leurs scores écologique et souverain.",
    "Très bien ! Basé sur votre profil, voici mes recommandations personnalisées. J'ai sélectionné des formations qui correspondent à votre niveau, votre budget et votre objectif, tout en privilégiant les plateformes responsables écologiquement.",
    "Je comprends votre besoin. Parmi les formations de notre catalogue, celles-ci correspondent le mieux à votre profil. Le score de compatibilité indique à quel point chaque formation est adaptée à VOUS spécifiquement.",
    "Excellente question ! Pour votre niveau et vos objectifs, je recommande de commencer par les formations avec un score de compatibilité élevé. Les scores écologique et souverain vous permettent aussi de choisir des plateformes responsables.",
]
_idx = 0

async def get_chatbot_response(messages: list, formations_context: str = "", profil_context: str = "") -> str:
    global _idx
    api_key = os.getenv("MISTRAL_API_KEY", "mock")

    if api_key == "mock":
        resp = MOCK_RESPONSES[_idx % len(MOCK_RESPONSES)]
        _idx += 1
        return resp

    system = SYSTEM_PROMPT
    if profil_context:
        system += f"\n\nPROFIL DE L'APPRENANT :\n{profil_context}"
    if formations_context:
        system += f"\n\nFORMATIONS DISPONIBLES (avec scores) :\n{formations_context}"

    payload = {
        "model": "mistral-small-latest",
        "messages": [{"role": "system", "content": system}, *messages],
        "temperature": 0.7,
        "max_tokens": 600,
    }

    async with httpx.AsyncClient() as client:
        r = await client.post(
            MISTRAL_API_URL,
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json=payload,
            timeout=30.0,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

def build_context(formations: list, profil: dict = None) -> tuple[str, str]:
    """Construit les contextes formations et profil pour le prompt."""
    from app.services.scoring import compute_all_scores

    lines = []
    for f in formations[:15]:
        scores = compute_all_scores(f, profil)
        compat = scores.get("score_compatibilite", {})
        lines.append(
            f"- {f['nom']} | {f['plateforme']} | {f['domaine']} | {f['niveau']} | "
            f"{f['duree_heures']}h | {f['prix_euros']}€ | "
            f"Éco:{scores['score_ecologique']['grade']} | "
            f"Souv:{scores['score_souverain']['grade']} | "
            f"Compat:{compat.get('score', 'N/A')}%"
        )

    profil_lines = ""
    if profil:
        profil_lines = (
            f"Domaine cible: {profil.get('domaine', 'Non précisé')}\n"
            f"Niveau actuel: {profil.get('niveau', 'debutant')}\n"
            f"Objectif: {profil.get('objectif', 'competences')}\n"
            f"Budget max: {profil.get('budget_max', 'Non précisé')}€\n"
            f"Disponibilité: {profil.get('heures_semaine', 5)}h/semaine"
        )

    return "\n".join(lines), profil_lines
