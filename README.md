# AI Assistant — Phase 1: Telegram Bot Foundation

This is Phase 1 of a long-term personal AI Assistant project. It is only
the communication gateway: a Telegram bot that receives text, voice, and
files, stores them locally in an organized structure, and forwards
everything into a private Telegram group used as temporary "memory."

No AI processing, no database, no Docker. Just the foundation.

## Setup

1. Install [uv](https://docs.astral.sh/uv/) if you don't have it.
2. Create the virtual environment and install dependencies:
```bash
   uv venv
   uv pip install -e ".[dev]"
```
3. Copy `.env.example` to `.env` and fill in real values:
```bash
   cp .env.example .env
```
   - `BOT_TOKEN`: from [@BotFather](https://t.me/BotFather)
   - `MEMORY_GROUP_ID`: ID of a private group where the bot is an admin
     (negative number, e.g. `-1001234567890`)
4. Run the bot:
```bash
   uv run python main.py
```

## Architecture notes

- **`memory/`** — `MemoryBackend` is an abstract interface. Today the only
  implementation, `TelegramMemoryBackend`, forwards messages into a
  Telegram group. Swapping in a real memory system later (SQLite, a vector
  store, etc.) means writing one new class and changing one line in
  `bot/app.py` — no handler code changes.
- **`storage/` + `services/`** — `PathBuilder` owns the on-disk directory
  scheme (`data/<category>/<year>/<month>/`); `FileStorageService` owns
  talking to Telegram's File API. Handlers stay thin.
- **`models/events.py`** — typed, immutable metadata objects instead of
  passing raw dicts around.
- **Dependency injection** — all services are constructed once in
  `bot/app.py` and passed to handlers via `context.bot_data["deps"]`,
  avoiding global state.
- **Error isolation** — every handler wraps its body in try/except and
  logs; a global error handler catches anything else so one bad message
  can never take the whole bot down.

## What's intentionally NOT here (future phases)

AI/LLM processing, Whisper transcription, scheduling, a real database,
Docker, a web dashboard, OCR, RAG, multi-agent orchestration, browser/OS
automation. The architecture is shaped to make adding these later
straightforward without refactoring what's already built.