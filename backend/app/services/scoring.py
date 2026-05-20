"""
Service de scoring Orizon — 3 scores :
1. Score Écologique (empreinte carbone)
2. Score Data Souverain (souveraineté des données)
3. Score de Compatibilité (adéquation profil ↔ formation)
"""

def compute_grade(score: float) -> str:
    if score >= 8.0: return "A"
    if score >= 6.0: return "B"
    if score >= 4.0: return "C"
    if score >= 2.0: return "D"
    return "F"

def grade_color(grade: str) -> str:
    return {"A": "#52B788", "B": "#95D5B2", "C": "#F4A261", "D": "#E76F51", "F": "#d62828"}.get(grade, "#888")

# ────────────────────────────────────────────
# SCORE ÉCOLOGIQUE
# Formule : Score_Eco = C1×0.30 + C2×0.25 + C3×0.20 + C4×0.15 + C5×0.10
# ────────────────────────────────────────────
def score_ecologique(f: dict) -> dict:
    # C1 — Énergie verte (poids 30%)
    c1 = 10.0 if f.get("energie_verte") else 2.0

    # C2 — Localisation serveurs (poids 25%)
    pays = (f.get("pays_serveur") or "").lower()
    if any(p in pays for p in ["france", "allemagne", "pays-bas", "europe", "suède", "finlande"]):
        c2 = 9.0
    elif any(p in pays for p in ["uk", "canada", "suisse", "espagne"]):
        c2 = 6.0
    elif any(p in pays for p in ["usa", "états-unis", "etats-unis"]):
        c2 = 3.0
    else:
        c2 = 2.0

    # C3 — Type de contenu (poids 20%)
    contenu = (f.get("type_contenu") or "mixte").lower()
    c3 = {"texte": 9.0, "mixte": 6.0, "video": 3.0}.get(contenu, 5.0)

    # C4 — Durée (poids 15%) — inversé : plus c'est long, plus l'impact est élevé
    duree = f.get("duree_heures", 30)
    if duree <= 10: c4 = 9.0
    elif duree <= 20: c4 = 7.0
    elif duree <= 40: c4 = 5.0
    elif duree <= 80: c4 = 3.0
    else: c4 = 1.0

    # C5 — CDN / optimisation (poids 10%)
    c5 = 8.0 if f.get("cdn_actif") else 3.0

    score = round((c1*0.30) + (c2*0.25) + (c3*0.20) + (c4*0.15) + (c5*0.10), 2)
    grade = compute_grade(score)
    return {
        "score": score,
        "grade": grade,
        "couleur": grade_color(grade),
        "details": {
            "energie_verte": {"note": c1, "poids": "30%", "valeur": f.get("energie_verte")},
            "localisation_serveur": {"note": c2, "poids": "25%", "valeur": f.get("pays_serveur")},
            "type_contenu": {"note": c3, "poids": "20%", "valeur": f.get("type_contenu")},
            "duree": {"note": c4, "poids": "15%", "valeur": f"{duree}h"},
            "cdn": {"note": c5, "poids": "10%", "valeur": f.get("cdn_actif")},
        }
    }

# ────────────────────────────────────────────
# SCORE DATA SOUVERAIN
# Formule : Score_Souv = S1×0.35 + S2×0.25 + S3×0.20 + S4×0.15 + S5×0.05
# ────────────────────────────────────────────
def score_souverain(f: dict) -> dict:
    # S1 — Localisation serveurs (poids 35%)
    pays = (f.get("pays_serveur") or "").lower()
    if any(p in pays for p in ["france", "allemagne", "europe", "pays-bas"]):
        s1 = 10.0
    elif any(p in pays for p in ["uk", "canada", "suisse", "espagne"]):
        s1 = 6.0
    elif any(p in pays for p in ["usa", "états-unis", "etats-unis"]):
        s1 = 2.0
    else:
        s1 = 3.0

    # S2 — Cloud provider (poids 25%)
    cloud = (f.get("cloud_provider") or "").lower()
    if any(c in cloud for c in ["ovh", "scaleway", "outscale", "hetzner"]):
        s2 = 10.0
    elif any(c in cloud for c in ["azure", "microsoft"]):
        s2 = 5.0
    elif any(c in cloud for c in ["aws", "amazon", "gcp", "google"]):
        s2 = 2.0
    else:
        s2 = 4.0

    # S3 — RGPD (poids 20%)
    s3 = 10.0 if f.get("conformite_rgpd") else 2.0

    # S4 — Partage tiers (poids 15%)
    s4 = 8.0 if not f.get("partage_tiers") else 1.0

    # S5 — Chiffrement (poids 5%)
    s5 = 9.0 if f.get("chiffrement") else 1.0

    score = round((s1*0.35) + (s2*0.25) + (s3*0.20) + (s4*0.15) + (s5*0.05), 2)
    grade = compute_grade(score)
    return {
        "score": score,
        "grade": grade,
        "couleur": grade_color(grade),
        "details": {
            "localisation_serveur": {"note": s1, "poids": "35%", "valeur": f.get("pays_serveur")},
            "cloud_provider": {"note": s2, "poids": "25%", "valeur": f.get("cloud_provider")},
            "conformite_rgpd": {"note": s3, "poids": "20%", "valeur": f.get("conformite_rgpd")},
            "partage_tiers": {"note": s4, "poids": "15%", "valeur": not f.get("partage_tiers")},
            "chiffrement": {"note": s5, "poids": "5%", "valeur": f.get("chiffrement")},
        }
    }

# ────────────────────────────────────────────
# SCORE DE COMPATIBILITÉ PROFIL ↔ FORMATION
# Certifie que la formation est adaptée à l'apprenant
# ────────────────────────────────────────────
def score_compatibilite(formation: dict, profil: dict) -> dict:
    points = 0
    max_points = 100
    raisons = []
    alertes = []

    # Critère 1 — Domaine (30 pts)
    domaine_profil = (profil.get("domaine") or "").lower()
    domaine_formation = (formation.get("domaine") or "").lower()
    if domaine_profil and domaine_profil in domaine_formation:
        points += 30
        raisons.append(f"✅ Correspond à votre domaine cible ({formation['domaine']})")
    elif domaine_profil:
        alertes.append(f"⚠️ Domaine différent de votre cible ({formation['domaine']} vs {profil.get('domaine')})")
        points += 5

    # Critère 2 — Niveau (25 pts)
    niveau_profil = profil.get("niveau", "debutant")
    niveau_formation = formation.get("niveau", "debutant")
    niveaux = ["debutant", "intermediaire", "avance"]
    idx_profil = niveaux.index(niveau_profil) if niveau_profil in niveaux else 0
    idx_formation = niveaux.index(niveau_formation) if niveau_formation in niveaux else 0
    diff = abs(idx_profil - idx_formation)
    if diff == 0:
        points += 25
        raisons.append(f"✅ Niveau parfaitement adapté ({niveau_formation})")
    elif diff == 1:
        points += 12
        raisons.append(f"⚡ Niveau légèrement différent — formation {niveau_formation} pour profil {niveau_profil}")
    else:
        alertes.append(f"❌ Écart de niveau important — formation {niveau_formation} pour profil {niveau_profil}")

    # Critère 3 — Budget (20 pts)
    budget_profil = profil.get("budget_max", 9999)
    prix = formation.get("prix_euros", 0)
    if prix == 0:
        points += 20
        raisons.append("✅ Formation gratuite — dans votre budget")
    elif prix <= budget_profil:
        points += 20
        raisons.append(f"✅ Prix ({prix}€) dans votre budget ({budget_profil}€)")
    else:
        alertes.append(f"❌ Prix ({prix}€) dépasse votre budget ({budget_profil}€)")

    # Critère 4 — Disponibilité / Durée (15 pts)
    heures_semaine = profil.get("heures_semaine", 5)
    duree = formation.get("duree_heures", 30)
    semaines_estimees = duree / heures_semaine if heures_semaine > 0 else 999
    if semaines_estimees <= 12:
        points += 15
        raisons.append(f"✅ Finissable en ~{round(semaines_estimees)} semaines avec votre disponibilité")
    elif semaines_estimees <= 24:
        points += 8
        raisons.append(f"⚡ Formation longue — environ {round(semaines_estimees)} semaines")
    else:
        alertes.append(f"⚠️ Formation très longue avec votre disponibilité ({round(semaines_estimees)} semaines)")
        points += 2

    # Critère 5 — Objectif (10 pts)
    objectif_profil = profil.get("objectif", "competences")
    objectifs_formation = formation.get("objectifs", [])
    if objectif_profil in objectifs_formation:
        points += 10
        labels = {"emploi": "trouver un emploi", "reconversion": "reconversion", "competences": "monter en compétences"}
        raisons.append(f"✅ Formation adaptée à votre objectif : {labels.get(objectif_profil, objectif_profil)}")
    else:
        alertes.append(f"⚠️ Formation peu orientée vers votre objectif ({objectif_profil})")

    grade = compute_grade(points / 10)
    return {
        "score": points,
        "score_sur_100": points,
        "pourcentage": f"{points}%",
        "grade": grade,
        "couleur": grade_color(grade),
        "raisons": raisons,
        "alertes": alertes,
        "verdict": _verdict(points),
    }

def _verdict(score: int) -> str:
    if score >= 80: return "Excellente adéquation — Formation fortement recommandée pour votre profil"
    if score >= 60: return "Bonne adéquation — Formation adaptée à votre profil"
    if score >= 40: return "Adéquation partielle — Formation possible avec quelques ajustements"
    return "Adéquation faible — D'autres formations correspondent mieux à votre profil"

# ────────────────────────────────────────────
# CALCUL GLOBAL — les 3 scores d'un coup
# ────────────────────────────────────────────
def compute_all_scores(formation: dict, profil: dict = None) -> dict:
    eco = score_ecologique(formation)
    souv = score_souverain(formation)
    score_global = round((eco["score"] * 0.5) + (souv["score"] * 0.5), 2)

    result = {
        "score_ecologique": eco,
        "score_souverain": souv,
        "score_global": score_global,
        "grade_global": compute_grade(score_global),
    }

    if profil:
        result["score_compatibilite"] = score_compatibilite(formation, profil)

    return result
