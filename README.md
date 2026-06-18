# English Tutor AI

ИИ-репетитор британского английского языка с голосовым сопровождением.  
Работает полностью локально на вашем ПК, без интернета и облачных сервисов.

## Возможности

- **Текстовый чат** с ИИ-репетитором — 10 сценариев, 5 уровней (A1–C1), автоисправление ошибок
- **Свободный чат** — общение с ИИ на любые темы без промптов репетитора
- **Голосовое озвучивание** ответов ИИ — 2 движка на выбор: Kokoro (7 голосов) и Piper TTS (2 голоса)
- **Голосовой ввод** через микрофон (браузерный Speech API)
- **120 уроков** с теорией, примерами и интерактивной практикой (A1–C1, по 24 на уровень)
- **Тесты** на 25 вопросов (multiple choice + «Не знаю») в конце каждого уровня
- **Словарь** — 3 вкладки: генератор слов на день (не повторяет выученные), выученные, ручное добавление
- **Переводчик** (русский ↔ английский через ИИ)
- **Заметки** — личный блокнот с сохранением
- **Тест уровня английского** — 25 вопросов с проверкой ИИ и разбором ошибок
- **Мультипользовательский режим** — у каждого своя история, прогресс, словарь и настройки
- **Настройки**: голос, скорость, движок TTS, системный промпт, LLM-модель, русский язык вкл/выкл
- **Журнал событий** — все логи в реальном времени в интерфейсе

## Системные требования

| Компонент | Минимально | Рекомендуется |
|-----------|-----------|---------------|
| ОС | Windows 10/11 | Windows 11 |
| RAM | 16 GB | 32 GB |
| VRAM | 8 GB | 12 GB |
| Диск | ~20 GB свободно | 25 GB |
| Python | 3.11+ | 3.12+ |
| Браузер | Chrome / Edge | Chrome |

## Установка на новом ПК

### 1. Установите Python

Скачайте с [python.org](https://www.python.org/downloads/), при установке отметьте «Add Python to PATH».

```powershell
python --version
```

### 2. Установите Ollama

Скачайте с [ollama.com](https://ollama.com/download/windows). Появится значок в трее.

```powershell
ollama list
```

### 3. Скачайте LLM-модель

```powershell
ollama pull qwen2.5:14b
ollama pull gemma2:9b
```

Qwen (~9 GB) — билингвальная RU/EN, но может давать китайские символы.  
Gemma2 (~5.4 GB) — чисто английская от Google, без иероглифов. Рекомендуется для репетитора.

### 4. Скопируйте папку проекта на новый ПК

### 5. Установите Python-зависимости

```powershell
cd english-tutor
pip install fastapi uvicorn httpx websockets soundfile numpy
pip install kokoro-onnx huggingface_hub piper-tts
```

### 6. Скачайте TTS-модели

Папка `models/` уже содержит файлы при копировании проекта. Если нет:

**Kokoro (основной):**
- [kokoro-v1.0.onnx](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx) (325 MB)
- [voices-v1.0.bin](https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin) (27 MB)

Положить в `models/`.

**Piper (альтернативный):** голоса скачиваются автоматически при первом использовании, либо вручную из [Piper voices](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_GB) в `models/piper/`.

### 7. Запуск

```powershell
python server.py
```

Или дважды кликните `run.bat`. Браузер откроется автоматически — `http://localhost:8000`.

---

## Структура проекта

```
english-tutor/
├── server.py              # FastAPI-сервер
├── run.bat                # Запуск (Windows), автооткрытие браузера
├── requirements.txt       # Python-зависимости
├── README.md              # Документация
├── core/
│   ├── config.py          # Конфигурация
│   ├── tts.py             # TTS-движки (Kokoro, Piper)
│   ├── users.py           # Пользователи и история чата
│   ├── prompts.py         # Описания сценариев
│   ├── settings.py        # Настройки пользователей
│   ├── lessons.py         # 120 уроков
│   ├── level_tests.py     # Тесты уровней (25 вопросов каждый)
│   ├── progress.py        # Прогресс по урокам
│   ├── notes.py           # Заметки
│   └── dictionary.py      # Словарь (180+ слов, генератор)
├── static/
│   ├── index.html         # Страница логина
│   ├── app.html           # Основной интерфейс
│   ├── css/
│   │   └── style.css      # Стили (светлая тема)
│   └── js/
│       ├── login.js       # Логика логина
│       ├── app.js         # Чат, TTS, режимы, настройки, логи
│       ├── lessons.js     # Уроки и тесты уровней
│       ├── notes.js       # Заметки
│       ├── dictionary.js  # Словарь
│       ├── translator.js  # Переводчик
│       └── leveltest.js   # Тест уровня английского
├── models/
│   ├── kokoro-v1.0.onnx   # ONNX-модель Kokoro (325 MB)
│   ├── voices-v1.0.bin    # Голоса Kokoro (27 MB)
│   └── piper/             # Голоса Piper TTS
└── data/
    ├── users.json         # База пользователей
    ├── settings/          # Настройки
    ├── history/           # История диалогов
    ├── progress/          # Прогресс уроков
    ├── notes/             # Заметки
    └── dictionary/        # Словари
```

---

## API

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Страница логина |
| GET | `/app` | Интерфейс чата |
| POST | `/api/register` | Регистрация |
| POST | `/api/login` | Вход |
| GET | `/api/scenarios` | Сценарии |
| GET | `/api/levels` | Уровни |
| GET | `/api/voices` | TTS-голоса (Kokoro + Piper) |
| GET | `/api/models` | Модели Ollama |
| GET | `/api/settings/{user}` | Настройки |
| PUT | `/api/settings/{user}` | Сохранить настройки |
| POST | `/api/settings/{user}/reset` | Сброс настроек |
| GET | `/api/history/{user}` | История чата |
| DELETE | `/api/history/{user}` | Очистить историю |
| POST | `/api/tts` | Озвучка `{text, voice?, speed?, engine?}` |
| GET | `/api/logs?since=N` | Журнал событий |
| GET | `/api/lessons` | Все 120 уроков |
| GET | `/api/lessons/{id}` | Конкретный урок |
| GET | `/api/lessons/test/{level}` | Тест уровня (25 вопросов) |
| GET | `/api/progress/{user}` | Прогресс по урокам |
| POST | `/api/progress/{user}/complete/{id}` | Завершить урок |
| POST | `/api/progress/{user}/test/{level}` | Сохранить результат теста |
| GET | `/api/notes/{user}` | Заметки |
| PUT | `/api/notes/{user}` | Сохранить заметки |
| GET | `/api/dictionary/{user}` | Словарь |
| POST | `/api/dictionary/{user}/generate` | Сгенерировать слова на день |
| POST | `/api/dictionary/{user}/learn/{word}` | Отметить слово выученным |
| POST | `/api/dictionary/{user}/unlearn/{word}` | Убрать из выученных |
| POST | `/api/dictionary/{user}/add` | Добавить своё слово |
| DELETE | `/api/dictionary/{user}/manual/{word}` | Удалить своё слово |
| POST | `/api/translate` | Перевод `{text, direction}` |
| POST | `/api/leveltest/generate` | Сгенерировать тест уровня (25 вопросов) |
| POST | `/api/leveltest` | Проверить тест `{answers}` → `{level, results, feedback}` |
| WS | `/ws/chat` | WebSocket-чат |

### WebSocket

**Клиент → Сервер:** `init | chat | change_scenario | change_level | clear_history | get_history`

**Сервер → Клиент:** `message | settings | ready | scenario_changed | level_changed | history_cleared | history`

---

## Голоса TTS

### Kokoro

| ID | Имя | Пол |
|----|-----|-----|
| `bf_emma` | Emma | Ж |
| `bf_isabella` | Isabella | Ж |
| `bf_alice` | Alice | Ж |
| `bf_lily` | Lily | Ж |
| `bm_george` | George | М |
| `bm_fable` | Fable | М |
| `bm_lewis` | Lewis | М |

### Piper

| ID | Имя | Пол |
|----|-----|-----|
| `alan` | Alan | М |
| `southern_english_female` | Southern English | Ж |

---

## Устранение неполадок

**Не открывается localhost:8000**
- Сервер запущен? Окно PowerShell не закрыто?
- Порт 8000 не занят другим приложением?

**ИИ не отвечает / WebSocket 404**
```powershell
pip install websockets
```
- Ollama запущена? (значок в трее)
- Модель скачана? `ollama list`
- Смотрите логи: кнопка «Журнал событий» в интерфейсе

**TTS не работает**
- Проверьте файлы в `models/`: `kokoro-v1.0.onnx` (~325 MB) и `voices-v1.0.bin` (~27 MB)
- Для Piper: файлы в `models/piper/`

**Голосовой ввод не работает**
- Chrome или Edge, разрешить доступ к микрофону

**Китайские иероглифы в ответах**
- Смените модель на `gemma2:9b` в настройках (репетитор)

**Уроки не открываются / тест не работает**
- Очистите кэш браузера (Ctrl+F5), в консоли F12 не должно быть красных ошибок

---

## Лицензия

Kokoro TTS модель: Apache 2.0  
Piper TTS: MIT  
Код проекта: MIT
