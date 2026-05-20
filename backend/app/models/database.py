"""
Base de données légère basée sur JSON + fichiers.
Zéro configuration requise — SQLite via fichiers JSON.
"""
import json
import os
from pathlib import Path
from datetime import datetime

DATA_DIR = Path("/app/data")
DATA_DIR.mkdir(exist_ok=True)

USERS_FILE = DATA_DIR / "users.json"
CONVERSATIONS_FILE = DATA_DIR / "conversations.json"

def _read(file: Path) -> list:
    if not file.exists():
        return []
    try:
        return json.loads(file.read_text(encoding="utf-8"))
    except Exception:
        return []

def _write(file: Path, data: list):
    file.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

# ── USERS ──
def get_users() -> list:
    return _read(USERS_FILE)

def get_user_by_email(email: str) -> dict | None:
    return next((u for u in get_users() if u["email"] == email), None)

def get_user_by_id(user_id: int) -> dict | None:
    return next((u for u in get_users() if u["id"] == user_id), None)

def create_user(nom: str, prenom: str, email: str, password_hash: str) -> dict:
    users = get_users()
    user = {
        "id": len(users) + 1,
        "nom": nom,
        "prenom": prenom,
        "email": email,
        "password_hash": password_hash,
        "profil": None,
        "created_at": datetime.now().isoformat(),
    }
    users.append(user)
    _write(USERS_FILE, users)
    return user

def update_user_profil(user_id: int, profil: dict) -> dict:
    users = get_users()
    for u in users:
        if u["id"] == user_id:
            u["profil"] = profil
            break
    _write(USERS_FILE, users)
    return get_user_by_id(user_id)

# ── CONVERSATIONS ──
def get_conversations() -> list:
    return _read(CONVERSATIONS_FILE)

def get_user_conversations(user_id: int) -> list:
    return [c for c in get_conversations() if c["user_id"] == user_id]

def get_conversation_by_id(conv_id: int) -> dict | None:
    return next((c for c in get_conversations() if c["id"] == conv_id), None)

def create_conversation(user_id: int, titre: str = "Nouvelle conversation") -> dict:
    convs = get_conversations()
    conv = {
        "id": len(convs) + 1,
        "user_id": user_id,
        "titre": titre,
        "messages": [],
        "formations_recommandees": [],
        "rapport_genere": False,
        "created_at": datetime.now().isoformat(),
    }
    convs.append(conv)
    _write(CONVERSATIONS_FILE, convs)
    return conv

def add_message(conv_id: int, role: str, contenu: str) -> dict:
    convs = get_conversations()
    for c in convs:
        if c["id"] == conv_id:
            msg = {"role": role, "contenu": contenu, "created_at": datetime.now().isoformat()}
            c["messages"].append(msg)
            if role == "user" and c["titre"] == "Nouvelle conversation":
                c["titre"] = contenu[:50] + ("..." if len(contenu) > 50 else "")
            _write(CONVERSATIONS_FILE, convs)
            return msg
    return {}

def save_recommandations(conv_id: int, formations: list):
    convs = get_conversations()
    for c in convs:
        if c["id"] == conv_id:
            c["formations_recommandees"] = formations
            c["rapport_genere"] = True
            break
    _write(CONVERSATIONS_FILE, convs)
