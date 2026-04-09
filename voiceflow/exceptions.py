"""Typed exception hierarchy for VoiceFlow AI.

All domain errors subclass ``VoiceFlowError`` so they can be caught in a single
handler at the CLI and API adapter layers.
"""


class VoiceFlowError(Exception):
    """Base exception for all VoiceFlow domain errors."""


class VoiceNotFoundError(VoiceFlowError):
    """Raised when a voice alias or ID cannot be resolved."""


class EngineConnectionError(VoiceFlowError):
    """Raised when the VOICEVOX engine is unreachable or returns a connection error."""


class SynthesisError(VoiceFlowError):
    """Raised when VOICEVOX returns an error during audio_query or synthesis."""


class AudioExportError(VoiceFlowError):
    """Raised when audio format conversion or file writing fails."""
