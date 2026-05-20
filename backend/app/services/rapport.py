"""
Service de génération du rapport PDF personnalisé Orizon.
Certifie que les formations recommandées sont adaptées au profil de l'apprenant.
"""
from fpdf import FPDF
from datetime import datetime
import io

class OrIzonPDF(FPDF):
    def header(self):
        self.set_fill_color(13, 17, 23)
        self.rect(0, 0, 210, 30, 'F')
        self.set_font('Helvetica', 'B', 18)
        self.set_text_color(82, 183, 136)
        self.set_xy(10, 8)
        self.cell(0, 12, 'ORIZON', ln=False)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(150, 150, 150)
        self.set_xy(40, 12)
        self.cell(0, 8, '— Rapport de Recommandation Personnalise')
        self.set_xy(0, 30)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f'Orizon — PFE B3 DATA & IA ECE Paris 2025/2026 | Page {self.page_no()}', align='C')

def generate_rapport_pdf(user: dict, profil: dict, formations_avec_scores: list) -> bytes:
    pdf = OrIzonPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ── En-tête rapport ──
    pdf.set_y(38)
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(13, 17, 23)
    pdf.cell(0, 10, 'Rapport de Recommandation Personnalise', ln=True)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(107, 114, 128)
    pdf.cell(0, 6, f"Genere le {datetime.now().strftime('%d/%m/%Y a %H:%M')} pour {user.get('prenom', '')} {user.get('nom', '')}", ln=True)
    pdf.ln(5)

    # ── Profil apprenant ──
    pdf.set_fill_color(247, 246, 242)
    pdf.set_draw_color(229, 227, 220)
    pdf.rect(10, pdf.get_y(), 190, 45, 'FD')
    pdf.set_xy(14, pdf.get_y() + 4)
    pdf.set_font('Helvetica', 'B', 11)
    pdf.set_text_color(45, 106, 79)
    pdf.cell(0, 7, 'Profil Apprenant', ln=True)
    pdf.set_x(14)
    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(13, 17, 23)

    labels = {
        "domaine": "Domaine cible",
        "niveau": "Niveau actuel",
        "objectif": "Objectif",
        "budget_max": "Budget maximum",
        "heures_semaine": "Disponibilite",
    }
    vals = {
        "domaine": profil.get("domaine", "Non precise"),
        "niveau": profil.get("niveau", "debutant").capitalize(),
        "objectif": {"emploi": "Trouver un emploi", "reconversion": "Reconversion professionnelle", "competences": "Monter en competences"}.get(profil.get("objectif", ""), profil.get("objectif", "")),
        "budget_max": f"{profil.get('budget_max', 0)}EUR max",
        "heures_semaine": f"{profil.get('heures_semaine', 5)}h / semaine",
    }

    col = 0
    for key, label in labels.items():
        x = 14 + (col % 2) * 95
        pdf.set_x(x)
        pdf.set_font('Helvetica', 'B', 9)
        pdf.set_text_color(107, 114, 128)
        pdf.cell(90, 5, label.upper(), ln=(col % 2 == 1))
        if col % 2 == 0:
            pdf.set_x(x)
        pdf.set_font('Helvetica', '', 10)
        pdf.set_text_color(13, 17, 23)
        pdf.cell(90, 6, vals[key], ln=(col % 2 == 1))
        col += 1

    pdf.ln(10)

    # ── Formations recommandées ──
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(13, 17, 23)
    pdf.cell(0, 8, 'Formations Recommandees', ln=True)
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(107, 114, 128)
    pdf.cell(0, 5, f'{len(formations_avec_scores)} formation(s) selectionnee(s) et certifiee(s) adaptees a votre profil', ln=True)
    pdf.ln(4)

    for i, item in enumerate(formations_avec_scores, 1):
        f = item["formation"]
        scores = item["scores"]
        compat = scores.get("score_compatibilite", {})
        eco = scores["score_ecologique"]
        souv = scores["score_souverain"]

        # Card formation
        y_start = pdf.get_y()
        card_h = 70
        pdf.set_fill_color(255, 255, 255)
        pdf.set_draw_color(229, 227, 220)
        pdf.rect(10, y_start, 190, card_h, 'FD')

        # Numéro + titre
        pdf.set_xy(14, y_start + 4)
        pdf.set_font('Helvetica', 'B', 11)
        pdf.set_text_color(13, 17, 23)
        pdf.cell(0, 7, f"{i}. {f['nom']}", ln=True)

        pdf.set_x(14)
        pdf.set_font('Helvetica', '', 9)
        pdf.set_text_color(82, 183, 136)
        prix_txt = "Gratuit" if f['prix_euros'] == 0 else f"{f['prix_euros']}EUR"
        pdf.cell(0, 5, f"{f['plateforme']} | {f['domaine']} | {f['niveau'].capitalize()} | {f['duree_heures']}h | {prix_txt}", ln=True)

        pdf.set_x(14)
        pdf.set_font('Helvetica', 'I', 9)
        pdf.set_text_color(107, 114, 128)
        pdf.multi_cell(180, 4, f.get('description', ''))

        # Scores (3 colonnes)
        y_scores = y_start + 32
        score_data = [
            ("Compatibilite", f"{compat.get('score', 0)}%", compat.get('grade', 'C')),
            ("Score Ecologique", f"{eco['score']}/10", eco['grade']),
            ("Score Souverain", f"{souv['score']}/10", souv['grade']),
        ]
        grade_colors = {"A": (82,183,136), "B": (149,213,178), "C": (244,162,97), "D": (231,111,81), "F": (214,40,40)}

        for j, (label, val, grade) in enumerate(score_data):
            x = 14 + j * 63
            pdf.set_fill_color(247, 246, 242)
            pdf.rect(x, y_scores, 60, 22, 'F')
            pdf.set_xy(x + 2, y_scores + 2)
            pdf.set_font('Helvetica', '', 7)
            pdf.set_text_color(107, 114, 128)
            pdf.cell(56, 4, label.upper(), ln=True)
            pdf.set_x(x + 2)
            r, g, b = grade_colors.get(grade, (136,136,136))
            pdf.set_text_color(r, g, b)
            pdf.set_font('Helvetica', 'B', 13)
            pdf.cell(30, 8, grade, ln=False)
            pdf.set_font('Helvetica', '', 9)
            pdf.set_text_color(13, 17, 23)
            pdf.cell(26, 8, val, ln=True)

        # Verdict compatibilité
        verdict = compat.get("verdict", "")
        if verdict:
            pdf.set_xy(14, y_scores + 26)
            pdf.set_font('Helvetica', 'I', 8)
            pdf.set_text_color(45, 106, 79)
            pdf.multi_cell(183, 4, verdict)

        pdf.set_y(y_start + card_h + 6)

    # ── Certification finale ──
    pdf.ln(4)
    pdf.set_fill_color(13, 17, 23)
    cert_y = pdf.get_y()
    pdf.rect(10, cert_y, 190, 28, 'F')
    pdf.set_xy(14, cert_y + 5)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(82, 183, 136)
    pdf.cell(0, 6, 'CERTIFICATION ORIZON', ln=True)
    pdf.set_x(14)
    pdf.set_font('Helvetica', '', 8)
    pdf.set_text_color(200, 200, 200)
    pdf.multi_cell(183, 4,
        f"Ce rapport certifie que les formations ci-dessus ont ete selectionnees et evaluees par le systeme Orizon "
        f"sur la base du profil de {user.get('prenom','')} {user.get('nom','')} selon trois criteres : "
        f"compatibilite profil, impact ecologique et souverainete des donnees. "
        f"Genere automatiquement le {datetime.now().strftime('%d/%m/%Y')}."
    )

    buf = io.BytesIO()
    pdf_bytes = pdf.output()
    return bytes(pdf_bytes)
