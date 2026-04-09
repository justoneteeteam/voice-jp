"""Audio post-processing — format conversion and file I/O.

Handles WAV → MP3 conversion via pydub (requires FFmpeg) and provides
utility functions for inspecting audio buffers.
"""

from __future__ import annotations

import io
import logging
import wave
from pathlib import Path

from voiceflow.exceptions import AudioExportError

logger = logging.getLogger(__name__)


def export_audio(
    wav_bytes: bytes,
    output_format: str = "wav",
    output_path: Path | None = None,
) -> bytes:
    """Convert WAV bytes to the requested format and optionally write to disk.

    Args:
        wav_bytes: Raw WAV audio bytes from VOICEVOX.
        output_format: ``"wav"`` or ``"mp3"``.
        output_path: If given, write the result to this file (parent dirs created).

    Returns:
        Audio bytes in the requested format.

    Raises:
        AudioExportError: Conversion or write failed.
    """
    try:
        if output_format == "wav":
            result = wav_bytes
        elif output_format == "mp3":
            result = _wav_to_mp3(wav_bytes)
        else:
            raise AudioExportError(f"Unsupported format: {output_format}")

        if output_path is not None:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(result)
            logger.info("Saved → %s (%.1f KB)", output_path, len(result) / 1024)

        return result

    except AudioExportError:
        raise
    except Exception as exc:
        raise AudioExportError(f"Audio export failed: {exc}") from exc


def _wav_to_mp3(wav_bytes: bytes) -> bytes:
    """Convert WAV bytes to MP3 using pydub + FFmpeg."""
    try:
        from pydub import AudioSegment
    except ImportError as exc:
        raise AudioExportError(
            "pydub is required for MP3 export. Install it with: pip install pydub"
        ) from exc

    try:
        audio = AudioSegment.from_wav(io.BytesIO(wav_bytes))
        mp3_buffer = io.BytesIO()
        audio.export(mp3_buffer, format="mp3", bitrate="192k")
        return mp3_buffer.getvalue()
    except Exception as exc:
        raise AudioExportError(
            f"WAV → MP3 conversion failed (is FFmpeg installed?): {exc}"
        ) from exc


def get_audio_info(wav_bytes: bytes) -> dict:
    """Extract basic metadata from WAV bytes.

    Returns:
        dict with keys: ``duration`` (seconds), ``sample_rate`` (Hz),
        ``channels``, ``size_bytes``.
    """
    try:
        with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            channels = wf.getnchannels()
            duration = frames / rate if rate > 0 else 0.0
            return {
                "duration": round(duration, 2),
                "sample_rate": rate,
                "channels": channels,
                "size_bytes": len(wav_bytes),
            }
    except Exception:
        return {
            "duration": 0.0,
            "sample_rate": 0,
            "channels": 0,
            "size_bytes": len(wav_bytes),
        }
