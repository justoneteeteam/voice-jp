# 🤖 claude.md — AI Context for VoiceFlow AI

> This file provides context for AI assistants (Claude, Copilot, Cursor, etc.) working on this codebase.  
> Keep this file updated as the project evolves.

---

## Project Summary

**VoiceFlow AI** is a CLI-first, API-ready Japanese text-to-speech tool that uses VOICEVOX to generate anime-style voice audio.

Primary users: Japanese YouTube / TikTok creators and developers building voice automation.

Core value proposition:
- One command to generate anime-style narration (ずんだもん, ゆっくり, etc.)
- スロー音声モード (slow/calm narration) built-in
- Cloud-ready, no local GPU required

---

## Repo Structure

```
voiceflow-ai/
├── voiceflow/              # Python package (core logic + CLI + API)
│   ├── __init__.py
│   ├── cli.py              # Click CLI entry point
│   ├── api.py              # FastAPI app
│   ├── core.py             # Main generation logic
│   ├── voices.py           # Voice registry and aliases
│   ├── audio.py            # Audio post-processing (speed, pitch, export)
│   ├── settings.py         # Pydantic settings (env vars)
│   └── schemas.py          # Pydantic request/response models
│
├── tests/                  # pytest test suite
│   ├── test_core.py
│   ├── test_voices.py
│   └── test_api.py
│
├── web/                    # Astro frontend (optional web UI)
│   ├── src/
│   │   ├── pages/
│   │   │   ├── index.astro       # Landing page
│   │   │   └── app.astro         # Editor UI
│   │   └── components/
│   └── package.json
│
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── .env.example
└── docs/                   # Markdown docs (this folder)
    ├── README.md
    ├── techstack.md
    ├── UI.md
    ├── deployment.md
    ├── systempattern.md
    ├── activecontext.md
    └── claude.md           # ← you are here
```

---

## Key Concepts for AI Assistants

### VOICEVOX Integration

VOICEVOX exposes a local REST API. The core generation flow is a **two-step HTTP call**:

```python
# Step 1: Create audio query
POST http://localhost:50021/audio_query?text={text}&speaker={speaker_id}
→ returns JSON AudioQuery object

# Step 2: Synthesize to PCM/WAV
POST http://localhost:50021/synthesis?speaker={speaker_id}
body: AudioQuery JSON
→ returns raw WAV bytes
```

Never skip step 1 — the AudioQuery contains timing/intonation data that must be passed to synthesis.

### Slow Mode (スロー音声)

Slow mode adjusts `speedScale` and `intonationScale` in the AudioQuery before synthesis:

```python
def apply_slow_mode(query: dict) -> dict:
    query["speedScale"] = 0.80        # Reduce speed to 80%
    query["intonationScale"] = 0.85   # Flatten intonation slightly
    query["prePhonemeLength"] = 0.15  # Add slight pre-phoneme pause
    query["postPhonemeLength"] = 0.10
    return query
```

This is done server-side before calling `/synthesis`, not via post-processing.

### Voice Registry

Voices are registered in `voiceflow/voices.py` with a human-friendly alias system:

```python
VOICES = {
    "zundamon": {"id": 3, "name": "ずんだもん", "style": "ノーマル", "engine": "VOICEVOX"},
    "yukari":   {"id": 1, "name": "ゆっくりボイス", "style": "定番実況", "engine": "STANDARD"},
    # ...
}
```

Always look up by alias first, fall back to numeric ID.

---

## Coding Conventions

- **Python style:** `ruff` enforced, line length 100, double quotes
- **Async everywhere:** All VOICEVOX calls use `httpx.AsyncClient`
- **Error handling:** Raise typed exceptions (`VoiceFlowError`, `VoiceNotFoundError`, `EngineConnectionError`)
- **Type hints:** Required on all public functions
- **Tests:** Every new feature needs at least one happy-path test in `tests/`
- **Japanese strings:** Use UTF-8 string literals directly — do not escape

---

## Common Tasks

### Add a new voice

1. Add entry to `VOICES` dict in `voiceflow/voices.py`
2. Add alias to `VOICE_ALIASES` map
3. Test: `voiceflow voices list` should show the new entry
4. Update `docs/README.md` supported voices table

### Add a new CLI flag

1. Add `@click.option(...)` decorator in `voiceflow/cli.py`
2. Pass value through to `core.generate()`
3. Document in README example commands section

### Add a new API endpoint

1. Add route in `voiceflow/api.py`
2. Add Pydantic schema in `voiceflow/schemas.py`
3. Add integration test in `tests/test_api.py`
4. FastAPI auto-generates OpenAPI docs at `/docs`

---

## What NOT to Do

- Do not store generated audio files in the Git repo
- Do not hardcode `localhost:50021` — always use `settings.VOICEVOX_URL`
- Do not call `/synthesis` without first calling `/audio_query`
- Do not use `requests` (sync) — use `httpx` (async) throughout
- Do not modify `web/` files for backend logic changes

---

## External Links

- [VOICEVOX API docs](http://localhost:50021/docs) (when engine is running)
- [VOICEVOX GitHub](https://github.com/VOICEVOX/voicevox_engine)
- [VOICEVOX Terms of Use](https://voicevox.hiroshiba.jp/term/)
- [Fly.io docs](https://fly.io/docs/)
- [Astro docs](https://docs.astro.build/)
