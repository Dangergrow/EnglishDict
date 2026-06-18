import json
import logging
from pathlib import Path

log = logging.getLogger("progress")

PROGRESS_DIR = Path(__file__).parent.parent / "data" / "progress"
PROGRESS_DIR.mkdir(parents=True, exist_ok=True)


def _file(username: str) -> Path:
    return PROGRESS_DIR / f"{username}.json"


def get(username: str) -> dict:
    fp = _file(username)
    if not fp.exists():
        return {"completed_lessons": [], "completed_tests": [], "current_lesson": None}
    with open(fp, "r", encoding="utf-8") as f:
        return json.load(f)


def save(username: str, data: dict):
    current = get(username)
    current.update(data)
    with open(_file(username), "w", encoding="utf-8") as f:
        json.dump(current, f, ensure_ascii=False, indent=2)


def complete_lesson(username: str, lesson_id: str):
    p = get(username)
    if lesson_id not in p["completed_lessons"]:
        p["completed_lessons"].append(lesson_id)
    p["current_lesson"] = lesson_id
    save(username, p)
    log.info("[%s] lesson completed: %s (%d total)", username, lesson_id, len(p["completed_lessons"]))


def complete_test(username: str, level: str, score: int):
    p = get(username)
    p["completed_tests"].append({"level": level, "score": score})
    save(username, p)
    log.info("[%s] test completed: %s score=%d", username, level, score)


def is_lesson_completed(username: str, lesson_id: str) -> bool:
    return lesson_id in get(username)["completed_lessons"]


def get_stats(username: str) -> dict:
    p = get(username)
    return {
        "completed": len(p["completed_lessons"]),
        "total": 120,
        "tests_passed": len(p["completed_tests"]),
        "current_lesson": p.get("current_lesson"),
    }
