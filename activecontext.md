# 📍 Active Context — VoiceFlow AI

> Living document. Updated as work progresses.  
> Tracks current focus, decisions in flight, and known issues.  
> **Not a backlog** — only what's actively being worked on or needs immediate attention.

---

## Current Status

**Phase:** 🏗️ MVP Build — v0.1.0  
**Last updated:** 2025-Q2  
**Active branch:** `feat/cli-core`

---

## What's Working ✅

- VOICEVOX Docker engine starts and responds on `:50021`
- `/audio_query` + `/synthesis` two-step flow confirmed working
- `voiceflow generate` CLI command produces valid WAV output
- `--slow` flag applies slow mode preset to AudioQuery
- Voice alias resolution: `zundamon`, `yukari`, `metan` aliases confirmed
- Basic error handling: `VoiceNotFoundError`, `EngineConnectionError`
- `voiceflow voices list` command prints voice table via Rich

---

## In Progress 🔄

### 1. MP3 export via FFmpeg

**Branch:** `feat/mp3-export`  
**Status:** pydub integration works locally; need to verify FFmpeg is present in Docker image  
**Blocker:** Dockerfile needs `RUN apt-get install -y ffmpeg` — not yet added  
**Next step:** Add to Dockerfile, test `--format mp3` in container

### 2. FastAPI server (`voiceflow serve`)

**Branch:** `feat/api-server`  
**Status:** Basic routes scaffolded (`/health`, `/voices`, `/generate`)  
**In progress:** Pydantic schema for `GenerateRequest` and `GenerateResponse`  
**Blocker:** Deciding on audio delivery method — return bytes directly vs. return a storage URL  
**Decision needed:** See open question #1 below

### 3. Batch JSONL processing

**Branch:** `feat/batch`  
**Status:** Not started  
**Design:** See `systempattern.md` → Batch Processing Pattern  
**Dependency:** MP3 export (feat/mp3-export) should land first

---

## Open Questions ❓

### Q1: Audio delivery from API — bytes or URL?

**Options:**
- A) Return WAV bytes directly in response body (`Content-Type: audio/wav`)
- B) Save to Supabase Storage, return a signed URL
- C) Both — bytes for small requests (<10s), URL for longer

**Leaning toward:** Option A for MVP (simpler), add Option B as opt-in when Supabase is configured.  
**Impact:** Affects `GenerateResponse` schema, API server design.

### Q2: Slow mode — preset only, or fully configurable?

**Current:** `--slow` applies fixed preset (`speed=0.80, intonation=0.85`)  
**Alternative:** Make all params configurable individually, remove `--slow` as shorthand  
**Leaning toward:** Keep `--slow` as preset shorthand AND allow individual overrides. `--slow` sets defaults; explicit flags override.

### Q3: Web UI — Astro SSR or pure static?

**SSR:** Needed if generate API calls happen server-side (avoids CORS)  
**Static:** Simpler, faster, deployable anywhere  
**Current thinking:** Static with client-side fetch to API. CORS handled by Cloudflare reverse proxy.

---

## Recent Decisions 📝

| Decision | Rationale | Date |
|----------|-----------|------|
| Use `httpx` not `requests` | Async-native; needed for FastAPI compatibility | 2025-05-01 |
| VOICEVOX as primary engine | Only Japanese TTS with free anime-style voices + REST API | 2025-04-20 |
| Fly.io for API hosting | Low-latency Tokyo region; good Docker support; simple secrets management | 2025-05-10 |
| Cloudflare Pages for frontend | Free tier; edge CDN; integrates with existing Cloudflare DNS | 2025-05-10 |
| Pydantic v2 (not v1) | v2 is now stable, better performance, better settings support | 2025-05-01 |

---

## Known Issues 🐛

| Issue | Severity | Status |
|-------|----------|--------|
| VOICEVOX engine takes ~15s to start cold (Docker) | Medium | Investigating warm-up ping |
| Long scripts (>500 chars) occasionally timeout at 30s | Medium | Need to increase httpx timeout + chunking |
| `--pitch` values outside -0.15/+0.15 cause VOICEVOX 422 error | Low | Add input validation in `apply_params()` |
| Rich table breaks on narrow terminals (<60 cols) | Low | Add `min_width` guard |

---

## Next Milestone — v0.1.0 Release

**Target:** Fully functional CLI with WAV + MP3 output, deployed VOICEVOX engine.

**Checklist:**
- [ ] MP3 export working in Docker
- [ ] `voiceflow serve` basic API running
- [ ] README demo commands all verified working
- [ ] Dockerfile finalized with FFmpeg
- [ ] CI pipeline: lint + test on push
- [ ] Fly.io deployment tested end-to-end
- [ ] Voice list includes all 8 supported voices

---

## Upcoming — v0.2.0

- Multi-speaker JSONL batch mode
- SRT subtitle export sync
- Web UI (Astro) live at `app.voiceflow.ai`
- Supabase audio file storage option
- Rate limiting on public API

---

## Notes for Next Dev Session

1. FFmpeg in Dockerfile — finish this first, unblocks MP3 export
2. Confirm VOICEVOX speaker IDs for all 8 voices (some may differ by engine version)
3. Add `respx` mock tests before merging `feat/api-server`
4. Check VOICEVOX terms for commercial use clarification before public launch
