"""Voice registry and dynamic speaker resolution.

On startup (or first use), fetches available speakers from the VOICEVOX engine
``/speakers`` endpoint and matches them by name against known aliases.  Falls
back to hardcoded defaults if the engine is not reachable.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

import httpx

from voiceflow.exceptions import EngineConnectionError, VoiceNotFoundError
from voiceflow.settings import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class VoiceConfig:
    """Metadata for a single VOICEVOX speaker style."""

    id: int
    name: str
    style: str
    engine: str = "VOICEVOX"
    alias: str = ""


# ---------------------------------------------------------------------------
# Default / fallback registry  (used when the engine is unreachable)
# ---------------------------------------------------------------------------
_DEFAULT_VOICES: list[VoiceConfig] = [
    VoiceConfig(id=3, name="ずんだもん", style="ノーマル", alias="zundamon"),
    VoiceConfig(id=1, name="四国めたん", style="ノーマル", alias="metan"),
    VoiceConfig(id=2, name="四国めたん", style="あまあま", alias="metan_sweet"),
    VoiceConfig(id=8, name="春日部つむぎ", style="ノーマル", alias="tsumugi"),
    VoiceConfig(id=10, name="雨晴はう", style="ノーマル", alias="hau"),
    VoiceConfig(id=14, name="冥鳴ひまり", style="ノーマル", alias="himari"),
]

# Alias → VoiceConfig mapping (mutable, populated at runtime)
_ALIAS_MAP: dict[str, VoiceConfig] = {}
# speaker_id → VoiceConfig
_ID_MAP: dict[int, VoiceConfig] = {}
# Full voice list
_ALL_VOICES: list[VoiceConfig] = []
# Whether we have loaded from the engine at least once
_loaded: bool = False


# ---------------------------------------------------------------------------
# Alias generation helpers
# ---------------------------------------------------------------------------

# Manual alias overrides for well-known characters
_KNOWN_ALIASES: dict[str, str] = {
    "ずんだもん": "zundamon",
    "四国めたん": "metan",
    "春日部つむぎ": "tsumugi",
    "雨晴はう": "hau",
    "冥鳴ひまり": "himari",
    "波音リツ": "ritsu",
    "玄野武宏": "takehiro",
    "白上虎太郎": "kotaro",
    "青山龍星": "ryusei",
    "九州そら": "sora",
    "もち子さん": "mochiko",
    "剣崎雌雄": "tsurugi",
    "WhiteCUL": "whitecul",
    "後鬼": "goki",
    "No.7": "no7",
    "ちび式じい": "chibishiki",
    "櫻歌ミコ": "miko",
    "小夜/SAYO": "sayo",
    "ナースロボ＿タイプＴ": "nurserobot",
}


def _make_style_alias(base_alias: str, style_name: str) -> str:
    """Create a composite alias like ``zundamon_normal`` from base + style."""
    # Normalise the style name to an ASCII-safe suffix
    _STYLE_MAP = {
        "ノーマル": "normal",
        "あまあま": "sweet",
        "ツンツン": "tsun",
        "セクシー": "sexy",
        "ささやき": "whisper",
        "ヒソヒソ": "whisper",
        "怒り": "angry",
        "悲しみ": "sad",
        "喜び": "happy",
        "クール": "cool",
        "癒やし": "healing",
    }
    suffix = _STYLE_MAP.get(style_name, style_name.lower().replace(" ", "_"))
    return f"{base_alias}_{suffix}"


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------


def _populate_maps(voices: list[VoiceConfig]) -> None:
    """Rebuild the internal lookup maps from a voice list."""
    global _ALL_VOICES, _loaded
    _ALIAS_MAP.clear()
    _ID_MAP.clear()
    _ALL_VOICES = list(voices)

    for v in voices:
        _ID_MAP[v.id] = v
        if v.alias:
            _ALIAS_MAP[v.alias] = v

    _loaded = True


def _load_defaults() -> None:
    """Populate maps from hardcoded defaults (offline fallback)."""
    _populate_maps(_DEFAULT_VOICES)


async def load_voices_from_engine() -> list[VoiceConfig]:
    """Fetch speaker list from the running VOICEVOX engine and build the
    voice registry dynamically.

    Returns the list of ``VoiceConfig`` objects discovered.  Raises
    ``EngineConnectionError`` if the engine is not reachable.
    """
    try:
        async with httpx.AsyncClient(
            base_url=settings.voicevox_url, timeout=10.0
        ) as client:
            resp = await client.get("/speakers")
            resp.raise_for_status()
            speakers = resp.json()
    except (httpx.ConnectError, httpx.TimeoutException, httpx.HTTPStatusError) as exc:
        raise EngineConnectionError(
            f"Cannot reach VOICEVOX engine at {settings.voicevox_url}: {exc}"
        ) from exc

    voices: list[VoiceConfig] = []
    for speaker in speakers:
        name: str = speaker["name"]
        base_alias = _KNOWN_ALIASES.get(name, "")
        for style in speaker["styles"]:
            style_name: str = style["name"]
            speaker_id: int = style["id"]

            # Build alias
            alias = ""
            if base_alias:
                if len(speaker["styles"]) == 1:
                    alias = base_alias
                else:
                    # First style also gets the bare alias
                    if style == speaker["styles"][0]:
                        alias = base_alias
                    else:
                        alias = _make_style_alias(base_alias, style_name)

            voices.append(
                VoiceConfig(
                    id=speaker_id,
                    name=name,
                    style=style_name,
                    engine="VOICEVOX",
                    alias=alias,
                )
            )

    _populate_maps(voices)

    # Also register composite aliases for non-first styles
    for speaker in speakers:
        name = speaker["name"]
        base_alias = _KNOWN_ALIASES.get(name, "")
        if base_alias and len(speaker["styles"]) > 1:
            for style in speaker["styles"][1:]:
                composite = _make_style_alias(base_alias, style["name"])
                match = _ID_MAP.get(style["id"])
                if match and composite not in _ALIAS_MAP:
                    _ALIAS_MAP[composite] = match

    logger.info("Loaded %d voices from VOICEVOX engine", len(voices))
    return voices


async def ensure_loaded() -> None:
    """Make sure the voice registry is populated.  Tries the engine first,
    falls back to hardcoded defaults."""
    global _loaded
    if _loaded:
        return
    try:
        await load_voices_from_engine()
    except EngineConnectionError:
        logger.warning(
            "VOICEVOX engine not reachable — using default voice registry"
        )
        _load_defaults()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


async def resolve_voice(alias_or_id: str | int) -> int:
    """Return the VOICEVOX speaker ID for a given alias string or numeric ID.

    Raises ``VoiceNotFoundError`` if no match is found.
    """
    await ensure_loaded()

    # Numeric passthrough
    if isinstance(alias_or_id, int):
        if alias_or_id in _ID_MAP:
            return alias_or_id
        raise VoiceNotFoundError(f"Unknown speaker ID: {alias_or_id}")

    if alias_or_id.isdigit():
        sid = int(alias_or_id)
        if sid in _ID_MAP:
            return sid
        raise VoiceNotFoundError(f"Unknown speaker ID: {sid}")

    # Alias lookup
    voice = _ALIAS_MAP.get(alias_or_id.lower())
    if voice:
        return voice.id

    raise VoiceNotFoundError(
        f"Unknown voice: '{alias_or_id}'. Use 'voiceflow voices list' to see available voices."
    )


async def list_voices() -> list[VoiceConfig]:
    """Return all registered voices."""
    await ensure_loaded()
    return list(_ALL_VOICES)


async def get_voice_config(alias_or_id: str | int) -> VoiceConfig:
    """Return the full ``VoiceConfig`` for a given alias or ID."""
    await ensure_loaded()

    if isinstance(alias_or_id, int) or (
        isinstance(alias_or_id, str) and alias_or_id.isdigit()
    ):
        sid = int(alias_or_id)
        cfg = _ID_MAP.get(sid)
        if cfg:
            return cfg
        raise VoiceNotFoundError(f"Unknown speaker ID: {sid}")

    voice = _ALIAS_MAP.get(alias_or_id.lower())
    if voice:
        return voice
    raise VoiceNotFoundError(f"Unknown voice: '{alias_or_id}'")
