# 🏛️ System Patterns — VoiceFlow AI

> Architectural decisions, design patterns, and system-level conventions used across the codebase.

---

## Architectural Style

**CLI-first, service-oriented.**

The system is structured as a thin CLI / API shell over a stateless core module. There is no persistent application state — each generation request is fully self-contained.

```
User Input (text + params)
       │
       ▼
  [VoiceFlow Core]  ← stateless, pure function-like
       │
       ▼
  [VOICEVOX Engine]  ← external service, Docker
       │
       ▼
  WAV bytes → file or HTTP response
```

---

## Module Responsibilities

| Module | Responsibility | Pattern |
|--------|---------------|---------|
| `cli.py` | Parse CLI args, call core, write output file | Thin adapter |
| `api.py` | HTTP routing, request validation, call core | Thin adapter |
| `core.py` | Orchestrate generation: query → slow-mode → synthesis | Orchestrator |
| `voices.py` | Voice alias resolution, voice registry | Registry pattern |
| `audio.py` | Post-processing: format conversion, pitch shift | Transformer |
| `settings.py` | Env-driven config, singleton | Settings object |
| `schemas.py` | Shared Pydantic models | DTO / Schema |

**Rule:** `cli.py` and `api.py` must never contain business logic. They translate input → core call → output only.

---

## Core Generation Flow

```
generate(text, voice_id, params)
  │
  ├─ 1. resolve_voice(alias or id)  → speaker_id: int
  │
  ├─ 2. POST /audio_query           → AudioQuery: dict
  │       ?text={text}&speaker={id}
  │
  ├─ 3. apply_params(query, params)
  │       ├─ slow mode → adjust speedScale, intonationScale
  │       ├─ custom speed → query["speedScale"] = speed
  │       └─ custom pitch → query["pitchScale"] = pitch
  │
  ├─ 4. POST /synthesis             → wav_bytes: bytes
  │       ?speaker={id}
  │       body: modified AudioQuery
  │
  └─ 5. export(wav_bytes, format, path)
          ├─ WAV → write directly
          └─ MP3 → pydub convert → write
```

---

## VOICEVOX AudioQuery — Key Fields

These are the fields VoiceFlow modifies. Do not touch others unless necessary.

```python
{
  "speedScale": 1.0,         # 0.5–2.0, normal=1.0, slow=0.8
  "pitchScale": 0.0,         # -0.15 to 0.15
  "intonationScale": 1.0,    # 0.0–2.0, flatter=lower
  "volumeScale": 1.0,
  "prePhonemeLength": 0.1,   # Pause before speech (seconds)
  "postPhonemeLength": 0.1,  # Pause after speech (seconds)
}
```

---

## Voice Registry Pattern

Voices are stored as a flat dictionary with string aliases mapping to VOICEVOX speaker IDs.

```python
# voices.py
VOICE_REGISTRY: dict[str, VoiceConfig] = {
    "zundamon": VoiceConfig(id=3,  name="ずんだもん",    style="ノーマル"),
    "metan":    VoiceConfig(id=2,  name="四国めたん",    style="ノーマル"),
    "yukari":   VoiceConfig(id=1,  name="ゆっくりボイス", style="定番実況"),
    # ...
}

def resolve_voice(alias_or_id: str | int) -> int:
    """Returns VOICEVOX speaker ID from alias or numeric string."""
    if isinstance(alias_or_id, int) or alias_or_id.isdigit():
        return int(alias_or_id)
    voice = VOICE_REGISTRY.get(alias_or_id)
    if not voice:
        raise VoiceNotFoundError(f"Unknown voice: {alias_or_id}")
    return voice.id
```

---

## Error Handling

All domain errors are typed subclasses of `VoiceFlowError`:

```python
class VoiceFlowError(Exception): ...
class VoiceNotFoundError(VoiceFlowError): ...
class EngineConnectionError(VoiceFlowError): ...
class SynthesisError(VoiceFlowError): ...
class AudioExportError(VoiceFlowError): ...
```

**CLI layer:** Catch `VoiceFlowError`, print formatted message via `rich`, exit code 1.  
**API layer:** Catch `VoiceFlowError`, return structured JSON `{"error": "...", "code": "..."}` with appropriate HTTP status.

---

## Async Strategy

All I/O is async via `httpx.AsyncClient`. VOICEVOX calls are the only real I/O in the system.

```python
async def generate(...) -> bytes:
    async with httpx.AsyncClient(base_url=settings.VOICEVOX_URL) as client:
        query_resp = await client.post("/audio_query", ...)
        query = query_resp.json()
        query = apply_params(query, params)
        synth_resp = await client.post("/synthesis", ...)
        return synth_resp.content
```

**CLI bridge:** `asyncio.run(generate(...))` is called once at the CLI entry point to bridge sync → async.

---

## Slow Mode Design

Slow mode is a **parameter preset**, not a separate code path. It modifies the AudioQuery before synthesis:

```python
SLOW_MODE_PRESET = SlowModeParams(
    speed=0.80,
    intonation=0.85,
    pre_phoneme=0.15,
    post_phoneme=0.10,
)

def apply_slow_mode(query: dict) -> dict:
    query["speedScale"] = SLOW_MODE_PRESET.speed
    query["intonationScale"] = SLOW_MODE_PRESET.intonation
    query["prePhonemeLength"] = SLOW_MODE_PRESET.pre_phoneme
    query["postPhonemeLength"] = SLOW_MODE_PRESET.post_phoneme
    return query
```

If `--slow` is passed, slow mode is applied **before** any explicit `--speed` or `--pitch` flags, so those can still override.

---

## Configuration Pattern

All config comes from environment variables via Pydantic Settings:

```python
class Settings(BaseSettings):
    voicevox_url: str = "http://localhost:50021"
    api_port: int = 8080
    default_format: str = "wav"
    output_dir: Path = Path("./output")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()  # singleton, imported everywhere
```

**Never hardcode URLs or ports** — always reference `settings.*`.

---

## Batch Processing Pattern (planned)

Batch input format (`.jsonl`):

```jsonl
{"text": "シーン1のセリフです", "voice": "zundamon", "slow": true, "out": "scene_01.wav"}
{"text": "シーン2のセリフです", "voice": "metan", "out": "scene_02.wav"}
```

Processing: async gather with concurrency limit (semaphore, max 3 parallel):

```python
sem = asyncio.Semaphore(3)
async def limited_generate(scene):
    async with sem:
        return await generate(**scene)

results = await asyncio.gather(*[limited_generate(s) for s in scenes])
```

---

## Testing Strategy

| Test Type | Scope | Tool |
|-----------|-------|------|
| Unit | `voices.py`, `audio.py`, `core.py` logic | pytest |
| Integration | Full generate() flow with mock VOICEVOX | pytest + httpx mock |
| API | FastAPI endpoint tests | pytest + httpx `AsyncClient` |
| CLI | CLI command invocations | Click `CliRunner` |
| E2E (manual) | Real VOICEVOX engine, real WAV output | Manual / Docker |

Mock VOICEVOX with `respx` (httpx mock library) for all automated tests.
