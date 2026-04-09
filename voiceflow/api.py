"""FastAPI REST API for VoiceFlow AI.

Endpoints:
    GET  /health    — Health check (pings VOICEVOX engine)
    GET  /voices    — List available voices
    POST /generate  — Generate voice audio (returns WAV bytes)
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from voiceflow import __version__
from voiceflow.core import generate
from voiceflow.exceptions import (
    EngineConnectionError,
    SynthesisError,
    VoiceFlowError,
    VoiceNotFoundError,
)
from voiceflow.schemas import (
    ErrorResponse,
    GenerateRequest,
    HealthResponse,
    VoiceItem,
)
from voiceflow.settings import settings
from voiceflow.voices import list_voices, load_voices_from_engine

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Lifespan — load voices once at startup
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load voice registry from VOICEVOX on startup."""
    try:
        await load_voices_from_engine()
        logger.info("Voice registry loaded from VOICEVOX engine")
    except EngineConnectionError:
        logger.warning("VOICEVOX engine not available at startup — using defaults")
    yield


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="VoiceFlow AI",
    version=__version__,
    description="Japanese anime-style voice generation API powered by VOICEVOX.",
    lifespan=lifespan,
)

# CORS — allow all origins for MVP; tighten in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Exception handlers
# ---------------------------------------------------------------------------


@app.exception_handler(VoiceFlowError)
async def voiceflow_error_handler(request, exc: VoiceFlowError):
    """Map domain errors to structured JSON responses."""
    if isinstance(exc, VoiceNotFoundError):
        status_code = 404
        code = "VOICE_NOT_FOUND"
    elif isinstance(exc, EngineConnectionError):
        status_code = 503
        code = "ENGINE_UNAVAILABLE"
    elif isinstance(exc, SynthesisError):
        status_code = 502
        code = "SYNTHESIS_FAILED"
    else:
        status_code = 500
        code = "INTERNAL_ERROR"

    return Response(
        content=ErrorResponse(error=str(exc), code=code).model_dump_json(),
        status_code=status_code,
        media_type="application/json",
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/health", response_model=HealthResponse)
async def health():
    """Health check — pings VOICEVOX engine to verify connectivity."""
    voicevox_status = "disconnected"
    try:
        async with httpx.AsyncClient(
            base_url=settings.voicevox_url, timeout=5.0
        ) as client:
            resp = await client.get("/version")
            if resp.status_code == 200:
                voicevox_status = "connected"
    except Exception:
        voicevox_status = "disconnected"

    return HealthResponse(
        status="ok",
        voicevox=voicevox_status,
        version=__version__,
    )


@app.get("/voices", response_model=list[VoiceItem])
async def get_voices():
    """List all available VOICEVOX voices."""
    voices = await list_voices()
    return [
        VoiceItem(
            id=v.id,
            name=v.name,
            style=v.style,
            engine=v.engine,
            alias=v.alias,
        )
        for v in voices
    ]


@app.post(
    "/generate",
    responses={
        200: {"content": {"audio/wav": {}}, "description": "Generated WAV audio"},
        404: {"model": ErrorResponse, "description": "Voice not found"},
        502: {"model": ErrorResponse, "description": "Synthesis failed"},
        503: {"model": ErrorResponse, "description": "VOICEVOX engine unavailable"},
    },
)
async def generate_audio(req: GenerateRequest):
    """Generate anime-style voice audio from Japanese text.

    Returns raw WAV bytes with ``Content-Type: audio/wav``.
    """
    wav_bytes = await generate(
        text=req.text,
        voice=req.voice,
        speed=req.speed,
        pitch=req.pitch,
        slow=req.slow,
        output_format="wav",
    )

    return Response(
        content=wav_bytes,
        media_type="audio/wav",
        headers={
            "Content-Disposition": 'attachment; filename="voiceflow_output.wav"',
        },
    )
