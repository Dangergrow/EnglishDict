import json
import random
import logging
from pathlib import Path

log = logging.getLogger("dict")

DICT_DIR = Path(__file__).parent.parent / "data" / "dictionary"
DICT_DIR.mkdir(parents=True, exist_ok=True)

WORD_BANK = [
    {"en": "apple", "ru": "яблоко"}, {"en": "book", "ru": "книга"}, {"en": "cat", "ru": "кот"},
    {"en": "dog", "ru": "собака"}, {"en": "house", "ru": "дом"}, {"en": "water", "ru": "вода"},
    {"en": "food", "ru": "еда"}, {"en": "friend", "ru": "друг"}, {"en": "family", "ru": "семья"},
    {"en": "school", "ru": "школа"}, {"en": "work", "ru": "работа"}, {"en": "money", "ru": "деньги"},
    {"en": "time", "ru": "время"}, {"en": "day", "ru": "день"}, {"en": "night", "ru": "ночь"},
    {"en": "week", "ru": "неделя"}, {"en": "month", "ru": "месяц"}, {"en": "year", "ru": "год"},
    {"en": "breakfast", "ru": "завтрак"}, {"en": "lunch", "ru": "обед"}, {"en": "dinner", "ru": "ужин"},
    {"en": "bread", "ru": "хлеб"}, {"en": "milk", "ru": "молоко"}, {"en": "tea", "ru": "чай"},
    {"en": "coffee", "ru": "кофе"}, {"en": "sugar", "ru": "сахар"}, {"en": "salt", "ru": "соль"},
    {"en": "meat", "ru": "мясо"}, {"en": "fish", "ru": "рыба"}, {"en": "fruit", "ru": "фрукт"},
    {"en": "vegetable", "ru": "овощ"}, {"en": "weather", "ru": "погода"}, {"en": "rain", "ru": "дождь"},
    {"en": "snow", "ru": "снег"}, {"en": "sun", "ru": "солнце"}, {"en": "wind", "ru": "ветер"},
    {"en": "city", "ru": "город"}, {"en": "street", "ru": "улица"}, {"en": "shop", "ru": "магазин"},
    {"en": "market", "ru": "рынок"}, {"en": "hospital", "ru": "больница"}, {"en": "doctor", "ru": "врач"},
    {"en": "teacher", "ru": "учитель"}, {"en": "student", "ru": "студент"}, {"en": "child", "ru": "ребёнок"},
    {"en": "mother", "ru": "мать"}, {"en": "father", "ru": "отец"}, {"en": "brother", "ru": "брат"},
    {"en": "sister", "ru": "сестра"}, {"en": "husband", "ru": "муж"}, {"en": "wife", "ru": "жена"},
    {"en": "morning", "ru": "утро"}, {"en": "evening", "ru": "вечер"}, {"en": "today", "ru": "сегодня"},
    {"en": "tomorrow", "ru": "завтра"}, {"en": "yesterday", "ru": "вчера"}, {"en": "always", "ru": "всегда"},
    {"en": "never", "ru": "никогда"}, {"en": "often", "ru": "часто"}, {"en": "sometimes", "ru": "иногда"},
    {"en": "beautiful", "ru": "красивый"}, {"en": "big", "ru": "большой"}, {"en": "small", "ru": "маленький"},
    {"en": "good", "ru": "хороший"}, {"en": "bad", "ru": "плохой"}, {"en": "new", "ru": "новый"},
    {"en": "old", "ru": "старый"}, {"en": "young", "ru": "молодой"}, {"en": "happy", "ru": "счастливый"},
    {"en": "sad", "ru": "грустный"}, {"en": "tired", "ru": "уставший"}, {"en": "hungry", "ru": "голодный"},
    {"en": "thirsty", "ru": "жаждущий"}, {"en": "cold", "ru": "холодный"}, {"en": "hot", "ru": "горячий"},
    {"en": "important", "ru": "важный"}, {"en": "difficult", "ru": "трудный"}, {"en": "easy", "ru": "лёгкий"},
    {"en": "interesting", "ru": "интересный"}, {"en": "different", "ru": "разный"},
    {"en": "to go", "ru": "идти"}, {"en": "to come", "ru": "приходить"}, {"en": "to see", "ru": "видеть"},
    {"en": "to hear", "ru": "слышать"}, {"en": "to speak", "ru": "говорить"}, {"en": "to read", "ru": "читать"},
    {"en": "to write", "ru": "писать"}, {"en": "to eat", "ru": "есть"}, {"en": "to drink", "ru": "пить"},
    {"en": "to sleep", "ru": "спать"}, {"en": "to work", "ru": "работать"}, {"en": "to play", "ru": "играть"},
    {"en": "to buy", "ru": "покупать"}, {"en": "to sell", "ru": "продавать"}, {"en": "to open", "ru": "открывать"},
    {"en": "to close", "ru": "закрывать"}, {"en": "to begin", "ru": "начинать"}, {"en": "to finish", "ru": "заканчивать"},
    {"en": "to help", "ru": "помогать"}, {"en": "to ask", "ru": "спрашивать"}, {"en": "to answer", "ru": "отвечать"},
    {"en": "to wait", "ru": "ждать"}, {"en": "to forget", "ru": "забывать"}, {"en": "to remember", "ru": "помнить"},
    {"en": "to think", "ru": "думать"}, {"en": "to know", "ru": "знать"}, {"en": "to understand", "ru": "понимать"},
    {"en": "to learn", "ru": "учить"}, {"en": "to teach", "ru": "преподавать"}, {"en": "to love", "ru": "любить"},
    {"en": "to hate", "ru": "ненавидеть"}, {"en": "to want", "ru": "хотеть"}, {"en": "to need", "ru": "нуждаться"},
    {"en": "opportunity", "ru": "возможность"}, {"en": "experience", "ru": "опыт"},
    {"en": "knowledge", "ru": "знание"}, {"en": "information", "ru": "информация"},
    {"en": "advice", "ru": "совет"}, {"en": "decision", "ru": "решение"}, {"en": "opinion", "ru": "мнение"},
    {"en": "reason", "ru": "причина"}, {"en": "result", "ru": "результат"}, {"en": "problem", "ru": "проблема"},
    {"en": "solution", "ru": "решение"}, {"en": "difference", "ru": "разница"},
    {"en": "to suggest", "ru": "предлагать"}, {"en": "to agree", "ru": "соглашаться"},
    {"en": "to refuse", "ru": "отказываться"}, {"en": "to choose", "ru": "выбирать"},
    {"en": "to decide", "ru": "решать"}, {"en": "to explain", "ru": "объяснять"},
    {"en": "to describe", "ru": "описывать"}, {"en": "to imagine", "ru": "представлять"},
    {"en": "to develop", "ru": "развивать"}, {"en": "to improve", "ru": "улучшать"},
    {"en": "to achieve", "ru": "достигать"}, {"en": "to succeed", "ru": "преуспевать"},
    {"en": "to fail", "ru": "терпеть неудачу"}, {"en": "to depend", "ru": "зависеть"},
    {"en": "to belong", "ru": "принадлежать"}, {"en": "to matter", "ru": "иметь значение"},
    {"en": "environment", "ru": "окружающая среда"}, {"en": "government", "ru": "правительство"},
    {"en": "society", "ru": "общество"}, {"en": "education", "ru": "образование"},
    {"en": "technology", "ru": "технология"}, {"en": "science", "ru": "наука"},
    {"en": "art", "ru": "искусство"}, {"en": "music", "ru": "музыка"},
    {"en": "culture", "ru": "культура"}, {"en": "tradition", "ru": "традиция"},
    {"en": "conversation", "ru": "разговор"}, {"en": "communication", "ru": "общение"},
    {"en": "relationship", "ru": "отношения"}, {"en": "responsibility", "ru": "ответственность"},
    {"en": "achievement", "ru": "достижение"}, {"en": "development", "ru": "развитие"},
    {"en": "improvement", "ru": "улучшение"}, {"en": "attention", "ru": "внимание"},
    {"en": "patience", "ru": "терпение"}, {"en": "courage", "ru": "смелость"},
    {"en": "however", "ru": "однако"}, {"en": "therefore", "ru": "поэтому"},
    {"en": "moreover", "ru": "более того"}, {"en": "nevertheless", "ru": "тем не менее"},
    {"en": "meanwhile", "ru": "тем временем"}, {"en": "furthermore", "ru": "кроме того"},
    {"en": "otherwise", "ru": "в противном случае"}, {"en": "instead", "ru": "вместо"},
    {"en": "actually", "ru": "на самом деле"}, {"en": "probably", "ru": "вероятно"},
    {"en": "definitely", "ru": "определённо"}, {"en": "absolutely", "ru": "абсолютно"},
    {"en": "especially", "ru": "особенно"}, {"en": "exactly", "ru": "точно"},
    {"en": "immediately", "ru": "немедленно"}, {"en": "suddenly", "ru": "внезапно"},
    {"en": "fortunately", "ru": "к счастью"}, {"en": "unfortunately", "ru": "к сожалению"},
    {"en": "obviously", "ru": "очевидно"}, {"en": "apparently", "ru": "по-видимому"},
]


def _file(username: str) -> Path:
    return DICT_DIR / f"{username}.json"


def get(username: str) -> dict:
    fp = _file(username)
    if not fp.exists():
        return {"learned": [], "manual": []}
    with open(fp, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(username: str, data: dict):
    with open(_file(username), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_daily(username: str, count: int = 10) -> list:
    data = get(username)
    learned = set(data.get("learned", []))
    available = [w for w in WORD_BANK if w["en"] not in learned]
    if len(available) < count:
        count = len(available)
    chosen = random.sample(available, min(count, len(available)))
    log.info("[%s] generated %d daily words", username, count)
    return chosen


def learn_word(username: str, word_en: str):
    data = get(username)
    if word_en not in data["learned"]:
        data["learned"].append(word_en)
        _save(username, data)
        log.info("[%s] learned word: %s", username, word_en)


def unlearn_word(username: str, word_en: str):
    data = get(username)
    if word_en in data["learned"]:
        data["learned"].remove(word_en)
        _save(username, data)


def add_manual(username: str, word_en: str, word_ru: str):
    data = get(username)
    data["manual"].append({"en": word_en, "ru": word_ru})
    _save(username, data)
    log.info("[%s] added manual word: %s — %s", username, word_en, word_ru)


def remove_manual(username: str, word_en: str):
    data = get(username)
    data["manual"] = [w for w in data["manual"] if w["en"] != word_en]
    _save(username, data)


def get_learned_with_translations(username: str) -> list:
    data = get(username)
    learned = set(data.get("learned", []))
    result = []
    for w in WORD_BANK:
        if w["en"] in learned:
            result.append(w)
    return result
