import json
import logging
from pathlib import Path

log = logging.getLogger("notes")

NOTES_DIR = Path(__file__).parent.parent / "data" / "notes"
NOTES_DIR.mkdir(parents=True, exist_ok=True)


def get(username: str) -> str:
    fp = NOTES_DIR / f"{username}.txt"
    if not fp.exists():
        return ""
    return fp.read_text(encoding="utf-8")


def save(username: str, text: str):
    fp = NOTES_DIR / f"{username}.txt"
    fp.write_text(text, encoding="utf-8")
    log.info("[%s] notes saved (%d chars)", username, len(text))
