"""Tests for the FastAPI endpoints (with mocked VOICEVOX)."""

import pytest
import respx
import httpx
from httpx import AsyncClient, ASGITransport

from voiceflow.api import app
from voiceflow.voices import _load_defaults


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

_FAKE_WAV = (
    b"RIFF"
    + (44 + 100 - 8).to_bytes(4, "little")
    + b"WAVE"
    + b"fmt "
    + (16).to_bytes(4, "little")
    + (1).to_bytes(2, "little")
    + (1).to_bytes(2, "little")
    + (24000).to_bytes(4, "little")
    + (48000).to_bytes(4, "little")
    + (2).to_bytes(2, "little")
    + (16).to_bytes(2, "little")
    + b"data"
    + (100).to_bytes(4, "little")
    + b"\x00" * 100
)

_FAKE_AUDIO_QUERY = {
    "accent_phrases": [],
    "speedScale": 1.0,
    "pitchScale": 0.0,
    "intonationScale": 1.0,
    "volumeScale": 1.0,
    "prePhonemeLength": 0.1,
    "postPhonemeLength": 0.1,
    "outputSamplingRate": 24000,
    "outputStereo": False,
}


@pytest.fixture(autouse=True)
def _reset():
    _load_defaults()


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


# ---------------------------------------------------------------------------
# GET /health
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Health endpoint should return status ok."""
    resp = await client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "voicevox" in data


# ---------------------------------------------------------------------------
# GET /voices
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_voices_endpoint(client):
    """Voices endpoint should return a list of voice objects."""
    resp = await client.get("/voices")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) > 0
    first = data[0]
    assert "id" in first
    assert "name" in first
    assert "style" in first


# ---------------------------------------------------------------------------
# POST /generate
# ---------------------------------------------------------------------------


@respx.mock
@pytest.mark.asyncio
async def test_generate_endpoint(client):
    """Generate endpoint should return WAV bytes."""
    respx.post("http://localhost:50021/audio_query").mock(
        return_value=httpx.Response(200, json=_FAKE_AUDIO_QUERY)
    )
    respx.post("http://localhost:50021/synthesis").mock(
        return_value=httpx.Response(200, content=_FAKE_WAV)
    )

    resp = await client.post("/generate", json={
        "text": "テスト音声です",
        "voice": "zundamon",
    })
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "audio/wav"
    assert resp.content[:4] == b"RIFF"


@pytest.mark.asyncio
async def test_generate_empty_text(client):
    """Generate with empty text should return 422."""
    resp = await client.post("/generate", json={
        "text": "",
        "voice": "zundamon",
    })
    assert resp.status_code == 422


@respx.mock
@pytest.mark.asyncio
async def test_generate_unknown_voice(client):
    """Generate with unknown voice should return 404."""
    # Mock audio_query to not interfere — the voice resolution should fail first
    resp = await client.post("/generate", json={
        "text": "テスト",
        "voice": "nonexistent_voice_xyz",
    })
    assert resp.status_code == 404
    data = resp.json()
    assert data["code"] == "VOICE_NOT_FOUND"
