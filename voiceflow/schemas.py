"""Pydantic schemas / DTOs shared across CLI, core, and API layers."""

from __future__ import annotations

from dataclasses import dataclass

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Slow-mode preset
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SlowModePreset:
    """Parameter preset for slow / calm narration mode (ゆっくりナレーション)."""

    speed: float = 0.80
    intonation: float = 0.85
    pre_phoneme: float = 0.15
    post_phoneme: float = 0.10


SLOW_MODE = SlowModePreset()


# ---------------------------------------------------------------------------
# Generation parameters (internal)
# ---------------------------------------------------------------------------


class GenerateParams(BaseModel):
    """Parameters for a single voice generation request (internal use)."""

    voice: str = Field(default="zundamon", description="Voice alias or numeric speaker ID")
    text: str = Field(..., min_length=1, description="Japanese text to synthesise")
    speed: float = Field(default=1.0, ge=0.5, le=2.0, description="Speed scale (0.5–2.0)")
    pitch: float = Field(default=0.0, ge=-0.15, le=0.15, description="Pitch scale (-0.15–0.15)")
    slow: bool = Field(default=False, description="Enable slow narration preset")
    format: str = Field(default="wav", pattern=r"^(wav|mp3)$", description="Output format")


# ---------------------------------------------------------------------------
# API schemas
# ---------------------------------------------------------------------------


class GenerateRequest(BaseModel):
    """POST /generate request body."""

    text: str = Field(..., min_length=1, description="Japanese text to synthesise")
    voice: str = Field(default="zundamon", description="Voice alias or numeric speaker ID")
    speed: float = Field(default=1.0, ge=0.5, le=2.0)
    pitch: float = Field(default=0.0, ge=-0.15, le=0.15)
    slow: bool = Field(default=False)


class VoiceItem(BaseModel):
    """Single voice entry returned by GET /voices."""

    id: int
    name: str
    style: str
    engine: str = "VOICEVOX"
    alias: str = ""


class HealthResponse(BaseModel):
    """GET /health response."""

    status: str = "ok"
    voicevox: str = "unknown"
    version: str = ""


class ErrorResponse(BaseModel):
    """Standard error envelope."""

    error: str
    code: str
