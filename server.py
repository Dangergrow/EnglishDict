import json
import logging
import time
import re
import collections
from datetime import datetime
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from core.config import OLLAMA_HOST, LLM_MODEL, SCENARIOS, LEVELS, BASE_DIR, HISTORY_DIR
from core.users import register, login, save_message, load_history
from core.prompts import SCENARIO_DESCRIPTIONS
from core.tts import create_engine, KokoroEngine, PiperEngine, get_piper_voices
from core.settings import get as get_settings, save as save_settings, reset as reset_settings, DEFAULTS as DEFAULT_SETTINGS
from core.lessons import LESSONS
from core.level_tests import LEVEL_TESTS
from core.progress import get as get_progress, complete_lesson, complete_test, get_stats
from core.notes import get as get_notes, save as save_notes
from core.dictionary import (get as get_dict, generate_daily, learn_word, unlearn_word,
                              add_manual, remove_manual, get_learned_with_translations)

# ── Log collection ──

_MAX_LOGS = 1000
_log_entries = collections.deque(maxlen=_MAX_LOGS)


class _LogHandler(logging.Handler):
    def emit(self, record):
        _log_entries.append({
            "ts": datetime.fromtimestamp(record.created).strftime("%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "msg": self.format(record),
        })


_handler = _LogHandler()
_handler.setFormatter(logging.Formatter("%(message)s"))
logging.basicConfig(level=logging.INFO, handlers=[_handler], force=True)

log = logging.getLogger("server")

app = FastAPI(title="English Tutor AI")

_default_engine = create_engine()
current_engine = _default_engine
engine_lock = None  # not needed for kokoro but keeps API clean

static_dir = Path(BASE_DIR) / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


def _build_prompt(username: str, scenario_id: str, level: str) -> str:
    st = get_settings(username)
    sc_name = next((s["name"] for s in SCENARIOS if s["id"] == scenario_id), scenario_id)
    sc_desc = SCENARIO_DESCRIPTIONS.get(scenario_id, "Casual conversation.")

    if st.get("allow_russian", True):
        ru = st.get("russian_rule_allowed", DEFAULT_SETTINGS["russian_rule_allowed"])
    else:
        ru = st.get("russian_rule_forbidden", DEFAULT_SETTINGS["russian_rule_forbidden"])

    template = st.get("system_prompt", DEFAULT_SETTINGS["system_prompt"])
    return template.format(scenario_name=sc_name, scenario_description=sc_desc, level=level, russian_rule=ru)


# ── Routes ──

@app.get("/")
async def root():
    return FileResponse(str(static_dir / "index.html"))


@app.get("/app")
async def app_page():
    return FileResponse(str(static_dir / "app.html"))


# ── Auth ──

@app.post("/api/register")
async def api_register(data: dict):
    ok, msg = register(data["username"], data["password"])
    if not ok:
        log.warning("REGISTER fail: %s — %s", data["username"], msg)
        raise HTTPException(400, msg)
    log.info("REGISTER ok: %s", data["username"])
    return {"ok": True, "message": msg}


@app.post("/api/login")
async def api_login(data: dict):
    ok, msg = login(data["username"], data["password"])
    if not ok:
        log.warning("LOGIN fail: %s — %s", data["username"], msg)
        raise HTTPException(401, msg)
    log.info("LOGIN ok: %s", data["username"])
    return {"ok": True, "message": msg, "username": data["username"]}


# ── Config ──

@app.get("/api/scenarios")
async def api_scenarios():
    return SCENARIOS


@app.get("/api/levels")
async def api_levels():
    return LEVELS


@app.get("/api/models")
async def api_models():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{OLLAMA_HOST}/api/tags")
            models = r.json().get("models", [])
        result = []
        for m in models:
            name = m["name"]
            size_gb = m.get("size", 0) / (1024**3)
            result.append({"id": name, "name": name, "size_gb": round(size_gb, 1)})
        log.info("Found %d Ollama models", len(result))
        return result
    except Exception as e:
        log.warning("Failed to scan Ollama models: %s", e)
        return [{"id": "qwen2.5:14b", "name": "qwen2.5:14b (default)", "size_gb": 9.0}]


@app.get("/api/voices")
async def api_voices():
    kokoro = [
        {"id": "bf_emma", "name": "Emma (Kokoro, British Female)", "gender": "female", "accent": "British", "engine": "kokoro"},
        {"id": "bf_isabella", "name": "Isabella (Kokoro, British Female)", "gender": "female", "accent": "British", "engine": "kokoro"},
        {"id": "bf_alice", "name": "Alice (Kokoro, British Female)", "gender": "female", "accent": "British", "engine": "kokoro"},
        {"id": "bf_lily", "name": "Lily (Kokoro, British Female)", "gender": "female", "accent": "British", "engine": "kokoro"},
        {"id": "bm_george", "name": "George (Kokoro, British Male)", "gender": "male", "accent": "British", "engine": "kokoro"},
        {"id": "bm_fable", "name": "Fable (Kokoro, British Male)", "gender": "male", "accent": "British", "engine": "kokoro"},
        {"id": "bm_lewis", "name": "Lewis (Kokoro, British Male)", "gender": "male", "accent": "British", "engine": "kokoro"},
    ]
    piper = [
        {"id": "alan", "name": "Alan (Piper, British Male)", "gender": "male", "accent": "British", "engine": "piper"},
        {"id": "southern_english_female", "name": "Southern English Female (Piper)", "gender": "female", "accent": "British", "engine": "piper"},
    ]
    return kokoro + piper


# ── Settings ──

@app.get("/api/settings/{username}")
async def api_get_settings(username: str):
    return get_settings(username)


@app.put("/api/settings/{username}")
async def api_save_settings(username: str, data: dict):
    allowed = {"tts_enabled", "tts_voice", "tts_speed", "tts_engine", "allow_russian", "auto_speak", "system_prompt",
               "russian_rule_allowed", "russian_rule_forbidden", "engine", "model", "free_chat_model"}
    filtered = {k: v for k, v in data.items() if k in allowed}
    save_settings(username, filtered)
    return {"ok": True, "settings": get_settings(username)}


@app.post("/api/settings/{username}/reset")
async def api_reset_settings(username: str):
    reset_settings(username)
    return {"ok": True, "settings": get_settings(username)}


# ── History ──

@app.get("/api/history/{username}")
async def api_history(username: str):
    return load_history(username)


@app.delete("/api/history/{username}")
async def api_clear_history(username: str):
    user_dir = Path(HISTORY_DIR) / username
    chat_file = user_dir / "chat.json"
    if chat_file.exists():
        chat_file.unlink()
    return {"ok": True}


# ── Chat WebSocket ──

@app.websocket("/ws/chat")
async def ws_chat(ws: WebSocket):
    await ws.accept()
    username = None
    scenario_id = "smalltalk"
    level = "B1 (Intermediate)"
    mode = "tutor"
    wslog = logging.getLogger("ws")

    try:
        while True:
            raw = await ws.receive_text()
            msg = json.loads(raw)
            msg_type = msg.get("type")

            if msg_type == "init":
                username = msg["username"]
                scenario_id = msg.get("scenario", "smalltalk")
                level = msg.get("level", "B1 (Intermediate)")
                mode = msg.get("mode", "tutor")
                st = get_settings(username)
                await ws.send_json({"type": "settings", "settings": st})
                if mode == "free":
                    if not hasattr(ws, '_free_history'):
                        ws._free_history = []
                    wslog.info("[%s] connected — FREE CHAT mode", username)
                    await ws.send_json({"type": "message", "role": "assistant", "content": "Free chat mode. Ask me anything!"})
                else:
                    sc_name = next((s["name"] for s in SCENARIOS if s["id"] == scenario_id), scenario_id)
                    wslog.info("[%s] connected — scenario=%s level=%s", username, sc_name, level)
                    first_msg = "Hi! How can I help you today?"
                    save_message(username, "assistant", first_msg)
                    await ws.send_json({"type": "message", "role": "assistant", "content": first_msg})
                await ws.send_json({"type": "ready"})

            elif msg_type == "chat":
                content = msg["content"]
                if mode != "free":
                    save_message(username, "user", content)
                wslog.info("[%s] ➤ %s", username, content[:80])

                if mode == "free":
                    if not hasattr(ws, '_free_history'):
                        ws._free_history = []
                    ws._free_history.append({"role": "user", "content": content})
                    messages = list(ws._free_history[-20:])
                else:
                    system_prompt = _build_prompt(username, scenario_id, level)
                    history = load_history(username)
                    messages = [{"role": "system", "content": system_prompt}]
                    for h in history[-20:]:
                        messages.append({"role": h["role"], "content": h["content"]})

                t0 = time.time()
                try:
                    st = get_settings(username)
                    model_name = st.get("free_chat_model" if mode == "free" else "model", LLM_MODEL)
                    async with httpx.AsyncClient(timeout=60.0) as client:
                        response = await client.post(
                            f"{OLLAMA_HOST}/api/chat",
                            json={"model": model_name, "messages": messages, "stream": False},
                        )
                        data = response.json()
                        reply = data["message"]["content"]
                    dt = time.time() - t0
                    wslog.info("[%s] LLM(%s) reply in %.1fs (%d chars)", username, model_name, dt, len(reply))
                except Exception as e:
                    wslog.error("[%s] Ollama error: %s", username, e)
                    reply = "Sorry, I'm having trouble processing that. Could you repeat?"

                if mode == "free":
                    if not hasattr(ws, '_free_history'):
                        ws._free_history = []
                    ws._free_history.append({"role": "assistant", "content": reply})
                else:
                    save_message(username, "assistant", reply)
                await ws.send_json({"type": "message", "role": "assistant", "content": reply})

            elif msg_type == "get_history":
                h = load_history(username)
                await ws.send_json({"type": "history", "messages": h})

            elif msg_type == "change_scenario":
                scenario_id = msg["scenario"]
                sc_name = next((s["name"] for s in SCENARIOS if s["id"] == scenario_id), scenario_id)
                wslog.info("[%s] scenario → %s", username, sc_name)
                await ws.send_json({"type": "scenario_changed", "scenario": scenario_id, "name": sc_name})

            elif msg_type == "change_level":
                level = msg["level"]
                wslog.info("[%s] level → %s", username, level)
                await ws.send_json({"type": "level_changed", "level": level})

            elif msg_type == "clear_history":
                user_dir = Path(HISTORY_DIR) / username
                chat_file = user_dir / "chat.json"
                if chat_file.exists():
                    chat_file.unlink()
                wslog.info("[%s] history cleared", username)
                await ws.send_json({"type": "history_cleared"})

    except WebSocketDisconnect:
        wslog.info("[%s] disconnected", username)
    except Exception as e:
        wslog.error("[%s] WS error: %s", username, e)


# ── Lessons API ──

@app.get("/api/lessons")
async def api_lessons():
    return LESSONS


@app.get("/api/lessons/{lesson_id}")
async def api_lesson_detail(lesson_id: str):
    for l in LESSONS:
        if l["id"] == lesson_id:
            return l
    raise HTTPException(404, "Lesson not found")


@app.get("/api/lessons/test/{level}")
async def api_lesson_test(level: str):
    if level not in LEVEL_TESTS:
        raise HTTPException(404, "No test for this level")
    return LEVEL_TESTS[level]


# ── Progress API ──

@app.get("/api/progress/{username}")
async def api_progress(username: str):
    return {"progress": get_progress(username), "stats": get_stats(username)}


@app.post("/api/progress/{username}/complete/{lesson_id}")
async def api_complete_lesson(username: str, lesson_id: str):
    complete_lesson(username, lesson_id)
    return {"ok": True, "stats": get_stats(username)}


@app.post("/api/progress/{username}/test/{level}")
async def api_complete_test(username: str, level: str, data: dict):
    score = data.get("score", 0)
    complete_test(username, level, score)
    return {"ok": True, "stats": get_stats(username)}


# ── Notes API ──

@app.get("/api/notes/{username}")
async def api_get_notes(username: str):
    return {"text": get_notes(username)}


@app.put("/api/notes/{username}")
async def api_save_notes(username: str, data: dict):
    save_notes(username, data.get("text", ""))
    return {"ok": True}


# ── Dictionary API ──

@app.get("/api/dictionary/{username}")
async def api_get_dict(username: str):
    data = get_dict(username)
    learned_words = get_learned_with_translations(username)
    return {"learned": learned_words, "manual": data.get("manual", [])}


@app.post("/api/dictionary/{username}/generate")
async def api_generate_words(username: str, data: dict = None):
    count = data.get("count", 10) if data else 10
    words = generate_daily(username, count)
    return {"words": words}


@app.post("/api/dictionary/{username}/learn/{word_en}")
async def api_learn_word(username: str, word_en: str):
    learn_word(username, word_en)
    return {"ok": True}


@app.post("/api/dictionary/{username}/unlearn/{word_en}")
async def api_unlearn_word(username: str, word_en: str):
    unlearn_word(username, word_en)
    return {"ok": True}


@app.post("/api/dictionary/{username}/add")
async def api_add_word(username: str, data: dict):
    add_manual(username, data["en"], data["ru"])
    return {"ok": True}


@app.delete("/api/dictionary/{username}/manual/{word_en}")
async def api_remove_word(username: str, word_en: str):
    remove_manual(username, word_en)
    return {"ok": True}


# ── Translator API ──

@app.post("/api/translate")
async def api_translate(data: dict):
    text = data.get("text", "").strip()
    direction = data.get("direction", "ru-en")
    if not text:
        raise HTTPException(400, "No text")
    if direction == "ru-en":
        prompt = f"Translate this Russian text to English. Return ONLY the translation, no explanations:\n\n{text}"
    else:
        prompt = f"Translate this English text to Russian. Return ONLY the translation, no explanations:\n\n{text}"
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.post(f"{OLLAMA_HOST}/api/chat", json={
                "model": LLM_MODEL, "stream": False,
                "messages": [{"role": "user", "content": prompt}]
            })
            resp_data = r.json()
            result = resp_data.get("message", {}).get("content", "").strip()
            if not result:
                raise Exception("Empty response from LLM")
    except Exception as e:
        log.error("Translate error: %s", e)
        raise HTTPException(500, f"Translation failed: {e}")
    log.info("Translate %s: %.40s → %.40s", direction, text, result)
    return {"translation": result}


# ── Level Test API ──

@app.post("/api/leveltest/generate")
async def api_level_test_generate():
    questions = [
        {"q":"She ___ a teacher.","type":"choice","options":["am","is","are","be"],"a":"is"},
        {"q":"I ___ to the cinema yesterday.","type":"choice","options":["go","went","gone","going"],"a":"went"},
        {"q":"___ you ever been to London?","type":"choice","options":["Did","Have","Are","Do"],"a":"Have"},
        {"q":"If I ___ rich, I would travel the world.","type":"choice","options":["am","was","were","be"],"a":"were"},
        {"q":"The book ___ by Mark Twain.","type":"choice","options":["wrote","written","was written","has written"],"a":"was written"},
        {"q":"I don't know ___ she is coming.","type":"choice","options":["if","what","that","which"],"a":"if"},
        {"q":"She has been working here ___ 2018.","type":"choice","options":["for","since","during","from"],"a":"since"},
        {"q":"You ___ see a doctor immediately.","type":"choice","options":["should","must","can","will"],"a":"should"},
        {"q":"He suggested ___ to the cinema.","type":"choice","options":["go","going","to go","gone"],"a":"going"},
        {"q":"By the time we arrived, the film ___.","type":"choice","options":["started","had started","has started","starts"],"a":"had started"},
        {"q":"I wish I ___ more time.","type":"choice","options":["have","will have","had","having"],"a":"had"},
        {"q":"Neither my brother ___ my sister speaks French.","type":"choice","options":["or","nor","and","but"],"a":"nor"},
        {"q":"She is ___ than her sister.","type":"choice","options":["tall","taller","tallest","more tall"],"a":"taller"},
        {"q":"How ___ milk do you need?","type":"choice","options":["many","much","few","little"],"a":"much"},
        {"q":"I ___ drink coffee, but now I prefer tea.","type":"choice","options":["use to","used to","using to","am used to"],"a":"used to"},
        {"q":"___ the bad weather, we went for a walk.","type":"choice","options":["Although","Despite","However","Because"],"a":"Despite"},
        {"q":"The man ___ is standing there is my uncle.","type":"choice","options":["who","which","what","whose"],"a":"who"},
        {"q":"She ___ when I called her.","type":"choice","options":["sleeps","slept","was sleeping","has slept"],"a":"was sleeping"},
        {"q":"I'd rather you ___ here tomorrow.","type":"choice","options":["come","came","coming","to come"],"a":"came"},
        {"q":"Had I known about the party, I ___ come.","type":"choice","options":["will","would","would have","had"],"a":"would have"},
        {"q":"Barely ___ arrived when the phone rang.","type":"choice","options":["he had","had he","he was","was he"],"a":"had he"},
        {"q":"The house needs ___.","type":"choice","options":["paint","painting","to paint","painted"],"a":"painting"},
        {"q":"He denied ___ the money.","type":"choice","options":["steal","stealing","to steal","stolen"],"a":"stealing"},
        {"q":"Not only ___ late, but he also forgot the documents.","type":"choice","options":["he was","was he","did he","he did"],"a":"was he"},
        {"q":"It is imperative that he ___ present at the meeting.","type":"choice","options":["is","be","was","being"],"a":"be"},
    ]
    return questions[:25]


@app.post("/api/leveltest")
async def api_level_test(data: dict):
    answers = data.get("answers", {})
    if not answers:
        raise HTTPException(400, "No answers")
    prompt = """You are an English language assessment expert. A student answered 25 English test questions.
Their answers are below. For each question:
1. Mark it CORRECT or INCORRECT
2. If incorrect, explain the right answer in Russian briefly
3. At the end, determine the CEFR level (A1, A2, B1, B2, C1) based on performance
4. Write a short overall feedback in Russian (3-5 sentences)

Return ONLY valid JSON, nothing else:
{"level": "B1", "results": [{"q": 1, "correct": true, "explanation": "..."}, ...], "feedback": "..."}

Questions and answers:
"""
    for q_num, ans in sorted(answers.items(), key=lambda x: int(x[0])):
        prompt += f"\nQ{q_num}: Answer was: {ans}"

    try:
        async with httpx.AsyncClient(timeout=180.0) as client:
            r = await client.post(f"{OLLAMA_HOST}/api/chat", json={
                "model": LLM_MODEL, "stream": False,
                "messages": [{"role": "user", "content": prompt}]
            })
            raw = r.json()["message"]["content"]
            # Try to extract JSON from response
            match = re.search(r'\{[\s\S]*\}', raw)
            result = json.loads(match.group(0) if match else raw)
    except Exception as e:
        log.error("Level test grading error: %s", e)
        raise HTTPException(500, str(e))
    log.info("Level test graded: %s", result.get("level", "?"))
    return result


# ── TTS ──

@app.post("/api/tts")
async def api_tts(data: dict):
    text = data.get("text", "")
    voice = data.get("voice", "bf_emma")
    speed = float(data.get("speed", 1.0))
    engine_type = data.get("engine", "kokoro")
    if not text:
        raise HTTPException(400, "No text provided")
    t0 = time.time()
    try:
        if engine_type == "piper":
            ee = PiperEngine(voice=voice, speed=speed)
        else:
            ee = KokoroEngine(voice=voice, speed=speed)
        audio = await ee.generate(text)
        dt = time.time() - t0
        log.info("TTS engine=%s voice=%s speed=%.1f in %.2fs (%d chars, %d bytes)", engine_type, voice, speed, dt, len(text), len(audio))
        return StreamingResponse(iter([audio]), media_type="audio/wav",
                                 headers={"Content-Disposition": "inline"})
    except Exception as e:
        log.error("TTS error: %s", e)
        raise HTTPException(500, str(e))


# ── Logs ──

@app.get("/api/logs")
async def api_logs(since: int = Query(0)):
    logs = list(_log_entries)
    total = len(logs)
    if since >= total:
        return {"logs": [], "total": total}
    return {"logs": logs[since:], "total": total}


# ── Launch ──

if __name__ == "__main__":
    print("\n  English Tutor AI")
    print("  Open http://localhost:8000 in your browser\n")
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
