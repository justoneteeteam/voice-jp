"""Core generation engine — stateless orchestrator for VOICEVOX TTS.

The generation flow:
  1. resolve_voice(alias) → speaker_id
  2. POST /audio_query     → AudioQuery dict
  3. apply_params(query)   → modified AudioQuery
  4. POST /synthesis       → WAV bytes
  5. (optional) export to MP3
"""

from __future__ import annotations

import logging
from pathlib import Path

import httpx

from voiceflow.audio import export_audio, get_audio_info
from voiceflow.exceptions import EngineConnectionError, SynthesisError
from voiceflow.schemas import SLOW_MODE, GenerateParams
from voiceflow.settings import settings
from voiceflow.voices import get_voice_config, resolve_voice

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# AudioQuery parameter manipulation
# ---------------------------------------------------------------------------


def apply_params(query: dict, params: GenerateParams) -> dict:
    """Apply user-requested modifications to a VOICEVOX AudioQuery dict.

    If ``params.slow`` is True, the slow-mode preset is applied **first**, then
    any explicit speed/pitch values override it.
    """
    if params.slow:
        query["speedScale"] = SLOW_MODE.speed
        query["intonationScale"] = SLOW_MODE.intonation
        query["prePhonemeLength"] = SLOW_MODE.pre_phoneme
        query["postPhonemeLength"] = SLOW_MODE.post_phoneme

    # Explicit overrides (only if user set non-default values)
    if params.speed != 1.0 or not params.slow:
        if params.speed != 1.0:
            query["speedScale"] = params.speed

    if params.pitch != 0.0:
        query["pitchScale"] = params.pitch

    return query


# ---------------------------------------------------------------------------
# Main generation function
# ---------------------------------------------------------------------------


async def generate(
    text: str,
    voice: str | int = "zundamon",
    *,
    speed: float = 1.0,
    pitch: float = 0.0,
    slow: bool = False,
    output_format: str = "wav",
    output_path: Path | None = None,
) -> bytes:
    """Generate voice audio from Japanese text.

    Args:
        text: Japanese text to synthesise.
        voice: Voice alias string or numeric speaker ID.
        speed: Speed scale (0.5–2.0). Default 1.0.
        pitch: Pitch scale (-0.15–0.15). Default 0.0.
        slow: Enable slow narration preset before applying speed/pitch.
        output_format: ``"wav"`` or ``"mp3"``.
        output_path: If given, write the audio file to this path.

    Returns:
        Raw audio bytes (WAV or MP3 depending on *output_format*).

    Raises:
        EngineConnectionError: VOICEVOX engine unreachable.
        SynthesisError: VOICEVOX returned an error.
    """
    # 1. Resolve voice
    speaker_id = await resolve_voice(voice)
    voice_cfg = await get_voice_config(voice)

    params = GenerateParams(
        voice=str(voice),
        text=text,
        speed=speed,
        pitch=pitch,
        slow=slow,
        format=output_format,
    )

    logger.info(
        "Generating: voice=%s (id=%d), %d chars, slow=%s",
        voice_cfg.name,
        speaker_id,
        len(text),
        slow,
    )

    try:
        async with httpx.AsyncClient(
            base_url=settings.voicevox_url,
            timeout=httpx.Timeout(60.0),
        ) as client:
            # 2. Create audio query
            query_resp = await client.post(
                "/audio_query",
                params={"text": text, "speaker": speaker_id},
            )
            if query_resp.status_code != 200:
                raise SynthesisError(
                    f"audio_query failed (HTTP {query_resp.status_code}): "
                    f"{query_resp.text}"
                )
            audio_query = query_resp.json()

            # 3. Apply parameter modifications
            audio_query = apply_params(audio_query, params)

            # 4. Synthesize
            synth_resp = await client.post(
                "/synthesis",
                params={"speaker": speaker_id},
                json=audio_query,
            )
            if synth_resp.status_code != 200:
                raise SynthesisError(
                    f"synthesis failed (HTTP {synth_resp.status_code}): "
                    f"{synth_resp.text}"
                )
            wav_bytes = synth_resp.content

    except httpx.ConnectError as exc:
        raise EngineConnectionError(
            f"Cannot connect to VOICEVOX engine at {settings.voicevox_url}: {exc}"
        ) from exc
    except httpx.TimeoutException as exc:
        raise EngineConnectionError(
            f"VOICEVOX engine timed out: {exc}"
        ) from exc

    # 5. Export (format conversion + optional file write)
    audio_bytes = export_audio(wav_bytes, output_format, output_path)

    info = get_audio_info(wav_bytes)
    logger.info(
        "Generated: %.1fs duration, %s format, %.1f KB",
        info.get("duration", 0),
        output_format.upper(),
        len(audio_bytes) / 1024,
    )

    return audio_bytes
