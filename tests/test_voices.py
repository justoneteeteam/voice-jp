"""Tests for the voice registry."""

import pytest

from voiceflow.exceptions import VoiceNotFoundError
from voiceflow.voices import (
    VoiceConfig,
    _load_defaults,
    _ALIAS_MAP,
    _ID_MAP,
    resolve_voice,
    list_voices,
    get_voice_config,
)


@pytest.fixture(autouse=True)
def _reset_registry():
    """Ensure we start from defaults for every test."""
    _load_defaults()
    yield


# ---------------------------------------------------------------------------
# resolve_voice
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_resolve_voice_by_alias():
    """Known alias should return the correct speaker ID."""
    sid = await resolve_voice("zundamon")
    assert sid == 3


@pytest.mark.asyncio
async def test_resolve_voice_by_numeric_string():
    """Numeric string should pass through to int."""
    sid = await resolve_voice("3")
    assert sid == 3


@pytest.mark.asyncio
async def test_resolve_voice_by_int():
    """Integer argument should pass through."""
    sid = await resolve_voice(3)
    assert sid == 3


@pytest.mark.asyncio
async def test_resolve_voice_unknown_alias():
    """Unknown alias should raise VoiceNotFoundError."""
    with pytest.raises(VoiceNotFoundError, match="Unknown voice"):
        await resolve_voice("totally_fake_voice")


@pytest.mark.asyncio
async def test_resolve_voice_unknown_id():
    """Unknown numeric ID should raise VoiceNotFoundError."""
    with pytest.raises(VoiceNotFoundError, match="Unknown speaker ID"):
        await resolve_voice(99999)


# ---------------------------------------------------------------------------
# list_voices
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_list_voices_returns_non_empty():
    """Default registry should contain multiple voices."""
    voices = await list_voices()
    assert len(voices) > 0
    assert all(isinstance(v, VoiceConfig) for v in voices)


# ---------------------------------------------------------------------------
# get_voice_config
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_get_voice_config_by_alias():
    """Should return full VoiceConfig for a known alias."""
    cfg = await get_voice_config("zundamon")
    assert cfg.name == "ずんだもん"
    assert cfg.id == 3
    assert cfg.engine == "VOICEVOX"


@pytest.mark.asyncio
async def test_get_voice_config_by_id():
    """Should return VoiceConfig for a numeric ID."""
    cfg = await get_voice_config(3)
    assert cfg.name == "ずんだもん"


@pytest.mark.asyncio
async def test_get_voice_config_unknown():
    """Should raise for unknown voice."""
    with pytest.raises(VoiceNotFoundError):
        await get_voice_config("nope")
