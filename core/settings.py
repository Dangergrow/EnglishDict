import json
import os
import logging
from pathlib import Path

log = logging.getLogger("settings")

SETTINGS_DIR = Path(__file__).parent.parent / "data" / "settings"
SETTINGS_DIR.mkdir(parents=True, exist_ok=True)

DEFAULTS = {
    "tts_enabled": True,
    "tts_voice": "bf_emma",
    "tts_speed": 1.0,
    "tts_engine": "kokoro",
    "auto_speak": True,
    "engine": "kokoro",
    "model": "qwen2.5:14b",
    "free_chat_model": "qwen2.5:14b",
    "system_prompt": (
        "You are an English language tutor for a Russian-speaking student. Your name is Emma. "
        "You are patient, encouraging, and professional.\n\n"
        "RULES:\n"
        "1. Primary language is English. Keep responses SHORT — 2-4 sentences.\n"
        "2. When the student makes a mistake, gently correct them by showing the proper form in parentheses.\n"
        "3. Adapt your language to the student's level ({level}).\n"
        "4. Use British English spelling and expressions.\n"
        "5. At the end of your response, add a brief HINT in Russian about any recurring mistake.\n"
        "6. Stay in character according to the scenario: {scenario_name} — {scenario_description}.\n"
        "7. {russian_rule}\n"
        "8. You are the other person in the dialogue — be natural, not a lecturer."
    ),
    "russian_rule_allowed": (
        "If the student writes in Russian, translate their intent and respond in English. "
        "Then add a short note in Russian showing how to say what they meant."
    ),
    "russian_rule_forbidden": (
        "Never respond in Russian. Always reply in English only. "
        "If the student writes in Russian, gently ask them to try in English."
    ),
}


def _file(username: str) -> Path:
    return SETTINGS_DIR / f"{username}.json"


def get(username: str) -> dict:
    fp = _file(username)
    if not fp.exists():
        return dict(DEFAULTS)
    with open(fp, "r", encoding="utf-8") as f:
        saved = json.load(f)
    merged = dict(DEFAULTS)
    merged.update(saved)
    return merged


def save(username: str, data: dict):
    current = get(username)
    for k, v in data.items():
        if k in DEFAULTS:
            current[k] = v
    with open(_file(username), "w", encoding="utf-8") as f:
        json.dump(current, f, ensure_ascii=False, indent=2)
    log.info("[%s] settings updated: %s", username, list(data.keys()))


def reset(username: str):
    fp = _file(username)
    if fp.exists():
        fp.unlink()
    log.info("[%s] settings reset to defaults", username)
