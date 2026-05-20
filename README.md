# ORIZON — ChatBot IA pour l'Orientation en E-Learning

> **PFE B3 DATA & IA — ECE Paris 2025/2026**
> Thème : IT FOR GREEN & SOUVERAINETÉ DATA

[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![JavaScript](https://img.shields.io/badge/JavaScript-Vanilla-F7DF1E?style=flat&logo=javascript)](https://developer.mozilla.org/fr/docs/Web/JavaScript)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker)](https://docker.com)
[![Mistral AI](https://img.shields.io/badge/IA-Mistral-FF7000?style=flat)](https://mistral.ai)

---

## 👥 Équipe

| Membre | Rôle |
|---|---|
| Joan MBALLA | Chef de projet / Développeur IA & Backend |
| Ange Darelle | Développeur Full Stack |
| Maeva Dior | UI/UX Designer & Frontend |
| Bafalack Alane | Développeur Backend & Base de données |

---

## 📌 Ce que fait Orizon

Un apprenant arrive sur Orizon et répond à 5 questions pour créer son profil (domaine, niveau, objectif, budget, disponibilité). Il parle ensuite au chatbot qui lui recommande des formations avec **3 scores** pour chacune :

| Score | Ce qu'il mesure |
|---|---|
| 🎯 **Score de Compatibilité** | Cette formation est-elle adaptée à TON profil spécifiquement ? (0-100%) |
| 🌿 **Score Écologique** | Quelle est l'empreinte carbone de cette plateforme ? (A→F) |
| 🔒 **Score Data Souverain** | Tes données sont-elles hébergées en Europe et protégées par le RGPD ? (A→F) |

À la fin, l'apprenant télécharge un **rapport PDF certifié** qui justifie chaque recommandation.

---

## 🧮 Modèles de Scoring

### Score Écologique
```
Score_Eco = (C1×0.30) + (C2×0.25) + (C3×0.20) + (C4×0.15) + (C5×0.10)
```
| Critère | Poids |
|---|---|
| C1 — Énergie verte | 30% |
| C2 — Localisation serveurs | 25% |
| C3 — Type de contenu (vidéo vs texte) | 20% |
| C4 — Durée de formation | 15% |
| C5 — Optimisation CDN | 10% |

### Score Data Souverain
```
Score_Souv = (S1×0.35) + (S2×0.25) + (S3×0.20) + (S4×0.15) + (S5×0.05)
```
| Critère | Poids |
|---|---|
| S1 — Localisation serveurs | 35% |
| S2 — Cloud provider (OVH vs AWS) | 25% |
| S3 — Conformité RGPD | 20% |
| S4 — Partage données tiers | 15% |
| S5 — Chiffrement | 5% |

### Score de Compatibilité Profil
| Critère | Poids |
|---|---|
| Domaine correspondant | 30 pts |
| Niveau adapté | 25 pts |
| Budget respecté | 20 pts |
| Disponibilité compatible | 15 pts |
| Objectif aligné | 10 pts |

**Grades** : A (≥ 8.0) · B (≥ 6.0) · C (≥ 4.0) · D (≥ 2.0) · F (< 2.0)

---

## 🛠 Stack Technique

| Couche | Technologie | Pourquoi |
|---|---|---|
| Frontend | HTML + CSS + JS Vanilla | Simple, lisible, zéro config |
| Backend | FastAPI Python 3.11 | Léger, doc auto Swagger |
| Base de données | JSON files (SQLite-like) | Zéro installation |
| IA / ChatBot | Mistral AI (open source européen) | Conforme souveraineté |
| Rapport | FPDF2 | PDF généré côté serveur |
| DataViz | Chart.js CDN | Graphiques sans dépendances |
| Conteneurisation | Docker Compose | 2 conteneurs seulement |

---

## 🚀 Lancement

```bash
git clone https://github.com/Shogun44-GT/orizon.git
cd orizon
cp .env.example .env
docker-compose up --build
```

Ouvrir : **http://localhost:3000**

**Pour activer Mistral AI** (clé gratuite sur console.mistral.ai) :
```
MISTRAL_API_KEY=ta_cle_ici
```
Sans clé, le mode mock s'active automatiquement.

---

## 📁 Structure

```
orizon/
├── backend/
│   ├── app/
│   │   ├── api/routes.py          # Toutes les routes FastAPI
│   │   ├── models/
│   │   │   ├── database.py        # Base de données JSON
│   │   │   └── formations.py      # Dataset 40 formations
│   │   └── services/
│   │       ├── scoring.py         # Moteur scoring (3 scores)
│   │       ├── chatbot.py         # Intégration Mistral AI
│   │       └── rapport.py         # Génération PDF
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── index.html                 # Page login/inscription
│   ├── pages/
│   │   ├── profil.html            # Formulaire profil apprenant
│   │   ├── chat.html              # Interface chatbot
│   │   └── dashboard.html         # Tableau de bord DataViz
│   ├── css/style.css
│   └── js/
│       ├── api.js                 # Client HTTP
│       ├── auth.js
│       ├── profil.js
│       ├── chat.js
│       └── dashboard.js
├── docker-compose.yml
├── nginx.conf
└── .env.example
```

---

## 🗺 Routes API

| Méthode | Route | Auth | Description |
|---|---|---|---|
| POST | /auth/register | ❌ | Inscription |
| POST | /auth/login | ❌ | Connexion |
| GET | /auth/me | ✅ | Profil utilisateur |
| POST | /profil | ✅ | Sauvegarder profil apprenant |
| GET | /formations | ✅ | Liste formations avec 3 scores |
| GET | /formations/{id}/scores | ✅ | Scores détaillés d'une formation |
| POST | /chat/message | ✅ | Envoyer message au chatbot |
| GET | /chat/history | ✅ | Historique conversations |
| GET | /dashboard/stats | ✅ | Statistiques dashboard |
| GET | /rapport/pdf | ✅ | Télécharger le rapport PDF |

Documentation interactive : **http://localhost:8000/docs**

---

*Orizon — PFE B3 DATA & IA — ECE Paris 2025/2026*
