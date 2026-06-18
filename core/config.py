import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
USERS_FILE = os.path.join(DATA_DIR, "users.json")
HISTORY_DIR = os.path.join(DATA_DIR, "history")

OLLAMA_HOST = "http://localhost:11434"
LLM_MODEL = "qwen2.5:14b"

TTS_ENGINE = "kokoro"  # "kokoro" | "styletto" (future)
TTS_VOICE = "bf_emma"  # British female - Emma
TTS_SPEED = 1.0

SCENARIOS = [
    {"id": "cafe", "name": "В кафе", "emoji": "☕"},
    {"id": "airport", "name": "В аэропорту", "emoji": "✈️"},
    {"id": "hotel", "name": "В отеле", "emoji": "🏨"},
    {"id": "shop", "name": "В магазине", "emoji": "🛍️"},
    {"id": "doctor", "name": "У врача", "emoji": "🏥"},
    {"id": "work", "name": "На работе", "emoji": "💼"},
    {"id": "interview", "name": "Собеседование", "emoji": "🎯"},
    {"id": "phone", "name": "Телефонный звонок", "emoji": "📞"},
    {"id": "smalltalk", "name": "Small talk", "emoji": "💬"},
    {"id": "travel", "name": "Путешествие", "emoji": "🧳"},
]

LEVELS = ["A1 (Beginner)", "A2 (Elementary)", "B1 (Intermediate)", "B2 (Upper-Intermediate)", "C1 (Advanced)"]

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(HISTORY_DIR, exist_ok=True)
