# 🛠️ Tech Stack — VoiceFlow AI

> Complete overview of technologies, libraries, and infrastructure choices.

---

## Core Language

| Layer | Choice | Reason |
|-------|--------|--------|
| Primary language | **Python 3.10+** | Async support, rich audio/HTTP ecosystem |
| CLI framework | **Click** | Clean, composable command definitions |
| API framework | **FastAPI** | Async-native, auto OpenAPI docs, fast |
| Frontend (beta) | **Astro + Tailwind** | SSR, zero JS by default, fast landing pages |

---

## Voice Engine

| Component | Choice | Notes |
|-----------|--------|-------|
| TTS Engine | **VOICEVOX** | Open-source, free, high-quality Japanese voices |
| Engine transport | **HTTP REST** (localhost:50021) | VOICEVOX exposes a local REST API |
| Engine runtime | **Docker** | CPU and GPU variants available |
| Audio format | **WAV** (primary), **MP3** (via FFmpeg) | WAV lossless for editing; MP3 for web/TikTok |

---

## Audio Processing

| Library | Purpose |
|---------|---------|
| `soundfile` | WAV read/write |
| `pydub` | Format conversion (WAV → MP3), speed/pitch manipulation |
| `ffmpeg-python` | Advanced encoding, MP3 output |
| `numpy` | Audio buffer manipulation for slow-mode processing |

---

## HTTP / API

| Library | Purpose |
|---------|---------|
| `httpx` | Async HTTP client for VOICEVOX engine calls |
| `fastapi` | REST API server (`voiceflow serve`) |
| `uvicorn` | ASGI server for FastAPI |
| `pydantic v2` | Request/response validation and settings management |

---

## CLI

| Library | Purpose |
|---------|---------|
| `click` | CLI commands and options |
| `rich` | Terminal output formatting (progress bars, tables) |
| `typer` | (future) typed CLI alternative |

---

## Storage & Config

| Tool | Purpose |
|------|---------|
| `.env` / `python-dotenv` | Local environment config |
| `pydantic-settings` | Typed settings with env override |
| Local filesystem | Audio output (WAV/MP3 files) |
| Supabase (optional) | Cloud storage for generated audio files |

---

## Infrastructure

| Component | Choice | Notes |
|-----------|--------|-------|
| Container runtime | **Docker** | VOICEVOX engine, app container |
| Orchestration | **Docker Compose** | Local dev multi-service setup |
| Cloud deployment | **Fly.io** / **Railway** | Lightweight container hosting |
| CDN / Edge | **Cloudflare** | Static assets, DDoS protection for web frontend |
| CI/CD | **GitHub Actions** | Lint, test, Docker build on push |

---

## Dev Tooling

| Tool | Purpose |
|------|---------|
| `ruff` | Fast Python linter + formatter |
| `pytest` + `pytest-asyncio` | Unit and integration tests |
| `pre-commit` | Enforce lint/format on commit |
| `pyproject.toml` | Single config file (PEP 517) |

---

## Dependency Map

```
voiceflow-ai/
├── CLI (Click + Rich)
│   └── calls → Core (voiceflow.core)
│               └── HTTP → VOICEVOX Engine (Docker:50021)
│                          └── returns PCM audio bytes
│               └── Audio (pydub / soundfile)
│                          └── WAV / MP3 file output
│
├── API (FastAPI + Uvicorn)
│   └── same Core module
│
└── Web UI (Astro, optional)
    └── calls → API server
```

---

## Version Constraints

```toml
[tool.poetry.dependencies]
python = "^3.10"
click = "^8.1"
httpx = "^0.27"
fastapi = "^0.111"
uvicorn = "^0.30"
pydantic = "^2.7"
pydub = "^0.25"
soundfile = "^0.12"
rich = "^13"
python-dotenv = "^1.0"
```
