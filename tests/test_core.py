"""Tests for the core generation engine (with mocked VOICEVOX)."""

import pytest
import respx
import httpx

from voiceflow.core import generate, apply_params
from voiceflow.exceptions import EngineConnectionError, SynthesisError
from voiceflow.schemas import GenerateParams, SLOW_MODE
from voiceflow.voices import _load_defaults


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

# Minimal valid WAV header (44 bytes) + tiny silent PCM payload
_FAKE_WAV = (
    b"RIFF"
    + (44 + 100 - 8).to_bytes(4, "little")   # ChunkSize
    + b"WAVE"
    + b"fmt "
    + (16).to_bytes(4, "little")               # Subchunk1Size
    + (1).to_bytes(2, "little")                # AudioFormat (PCM)
    + (1).to_bytes(2, "little")                # NumChannels
    + (24000).to_bytes(4, "little")            # SampleRate
    + (48000).to_bytes(4, "little")            # ByteRate
    + (2).to_bytes(2, "little")                # BlockAlign
    + (16).to_bytes(2, "little")               # BitsPerSample
    + b"data"
    + (100).to_bytes(4, "little")              # Subchunk2Size
    + b"\x00" * 100                            # PCM data (silence)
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


# ---------------------------------------------------------------------------
# apply_params
# ---------------------------------------------------------------------------


class TestApplyParams:
    def test_default_params_no_change(self):
        """Default params should not modify the query."""
        query = dict(_FAKE_AUDIO_QUERY)
        params = GenerateParams(text="テスト", voice="zundamon")
        result = apply_params(query, params)
        assert result["speedScale"] == 1.0
        assert result["pitchScale"] == 0.0

    def test_slow_mode_applies_preset(self):
        """--slow should apply the slow mode preset values."""
        query = dict(_FAKE_AUDIO_QUERY)
        params = GenerateParams(text="テスト", voice="zundamon", slow=True)
        result = apply_params(query, params)
        assert result["speedScale"] == SLOW_MODE.speed
        assert result["intonationScale"] == SLOW_MODE.intonation
        assert result["prePhonemeLength"] == SLOW_MODE.pre_phoneme
        assert result["postPhonemeLength"] == SLOW_MODE.post_phoneme

    def test_explicit_speed_overrides_slow(self):
        """Explicit --speed should override the slow preset speed."""
        query = dict(_FAKE_AUDIO_QUERY)
        params = GenerateParams(text="テスト", voice="zundamon", slow=True, speed=0.6)
        result = apply_params(query, params)
        assert result["speedScale"] == 0.6  # explicit override

    def test_explicit_pitch(self):
        """Explicit --pitch should set pitchScale."""
        query = dict(_FAKE_AUDIO_QUERY)
        params = GenerateParams(text="テスト", voice="zundamon", pitch=0.1)
        result = apply_params(query, params)
        assert result["pitchScale"] == 0.1


# ---------------------------------------------------------------------------
# generate (integration with mocked VOICEVOX)
# ---------------------------------------------------------------------------


class TestGenerate:
    @respx.mock
    @pytest.mark.asyncio
    async def test_happy_path(self):
        """Full generation should return WAV bytes."""
        respx.post("http://localhost:50021/audio_query").mock(
            return_value=httpx.Response(200, json=_FAKE_AUDIO_QUERY)
        )
        respx.post("http://localhost:50021/synthesis").mock(
            return_value=httpx.Response(200, content=_FAKE_WAV)
        )

        result = await generate(text="テスト音声です", voice="zundamon")
        assert isinstance(result, bytes)
        assert len(result) > 0
        assert result[:4] == b"RIFF"  # WAV header

    @respx.mock
    @pytest.mark.asyncio
    async def test_slow_mode_generation(self):
        """Generation with slow=True should succeed."""
        respx.post("http://localhost:50021/audio_query").mock(
            return_value=httpx.Response(200, json=_FAKE_AUDIO_QUERY)
        )
        respx.post("http://localhost:50021/synthesis").mock(
            return_value=httpx.Response(200, content=_FAKE_WAV)
        )

        result = await generate(text="ゆっくりテスト", voice="zundamon", slow=True)
        assert isinstance(result, bytes)
        assert len(result) > 0

    @respx.mock
    @pytest.mark.asyncio
    async def test_audio_query_failure(self):
        """Should raise SynthesisError if audio_query returns non-200."""
        respx.post("http://localhost:50021/audio_query").mock(
            return_value=httpx.Response(422, text="Invalid speaker")
        )

        with pytest.raises(SynthesisError, match="audio_query failed"):
            await generate(text="テスト", voice="zundamon")

    @respx.mock
    @pytest.mark.asyncio
    async def test_synthesis_failure(self):
        """Should raise SynthesisError if synthesis returns non-200."""
        respx.post("http://localhost:50021/audio_query").mock(
            return_value=httpx.Response(200, json=_FAKE_AUDIO_QUERY)
        )
        respx.post("http://localhost:50021/synthesis").mock(
            return_value=httpx.Response(500, text="Internal error")
        )

        with pytest.raises(SynthesisError, match="synthesis failed"):
            await generate(text="テスト", voice="zundamon")

    @respx.mock
    @pytest.mark.asyncio
    async def test_engine_connection_error(self):
        """Should raise EngineConnectionError on connection failure."""
        respx.post("http://localhost:50021/audio_query").mock(
            side_effect=httpx.ConnectError("refused")
        )

        with pytest.raises(EngineConnectionError, match="Cannot connect"):
            await generate(text="テスト", voice="zundamon")
