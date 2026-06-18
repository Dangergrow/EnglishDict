import json
import hashlib
import os
import logging
from datetime import datetime
from .config import USERS_FILE, HISTORY_DIR

log = logging.getLogger("users")


def _load():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _hash(password):
    return hashlib.sha256(password.encode()).hexdigest()


def register(username, password):
    users = _load()
    if username in users:
        log.warning("REGISTER: user=%s — already exists", username)
        return False, "Пользователь уже существует"
    users[username] = {"password": _hash(password), "created": datetime.now().isoformat()}
    _save(users)
    _ensure_history(username)
    log.info("REGISTER: user=%s created", username)
    return True, "Создан"


def login(username, password):
    users = _load()
    if username not in users:
        log.warning("LOGIN: user=%s — not found", username)
        return False, "Пользователь не найден"
    if users[username]["password"] != _hash(password):
        log.warning("LOGIN: user=%s — wrong password", username)
        return False, "Неверный пароль"
    _ensure_history(username)
    log.info("LOGIN: user=%s", username)
    return True, "Вход выполнен"


def _ensure_history(username):
    user_dir = os.path.join(HISTORY_DIR, username)
    os.makedirs(user_dir, exist_ok=True)


def save_message(username, role, content):
    user_dir = os.path.join(HISTORY_DIR, username)
    filepath = os.path.join(user_dir, "chat.json")
    history = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            history = json.load(f)
    history.append({"role": role, "content": content, "time": datetime.now().isoformat()})
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def load_history(username):
    user_dir = os.path.join(HISTORY_DIR, username)
    filepath = os.path.join(user_dir, "chat.json")
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
