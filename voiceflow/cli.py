"""Click CLI entry point for VoiceFlow AI.

Commands:
    voiceflow generate   — Generate voice audio from text
    voiceflow voices     — List available voices
    voiceflow serve      — Start the REST API server
    voiceflow --version  — Show version
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from voiceflow import __version__

console = Console()


# ---------------------------------------------------------------------------
# Root group
# ---------------------------------------------------------------------------


@click.group()
@click.version_option(version=__version__, prog_name="VoiceFlow AI")
def cli():
    """🎙️ VoiceFlow AI — Japanese anime-style voice generation."""


# ---------------------------------------------------------------------------
# generate
# ---------------------------------------------------------------------------


@cli.command()
@click.option("--text", "-t", default=None, help="Japanese text to synthesise.")
@click.option("--file", "-f", "input_file", default=None, type=click.Path(exists=True),
              help="Read text from a file instead of --text.")
@click.option("--voice", "-v", default="zundamon",
              help="Voice alias or numeric speaker ID. (default: zundamon)")
@click.option("--slow", is_flag=True, default=False,
              help="Enable slow / calm narration preset.")
@click.option("--speed", type=float, default=1.0,
              help="Speed scale (0.5–2.0). Overrides --slow preset.")
@click.option("--pitch", type=float, default=0.0,
              help="Pitch scale (-0.15–+0.15).")
@click.option("--format", "output_format", type=click.Choice(["wav", "mp3"]), default=None,
              help="Output format. Default: from settings (wav).")
@click.option("--out", "-o", default=None, type=click.Path(),
              help="Output file path.")
def generate(
    text: str | None,
    input_file: str | None,
    voice: str,
    slow: bool,
    speed: float,
    pitch: float,
    output_format: str | None,
    out: str | None,
):
    """Generate voice audio from Japanese text."""
    from voiceflow.core import generate as core_generate
    from voiceflow.audio import get_audio_info
    from voiceflow.settings import settings
    from voiceflow.voices import get_voice_config
    from voiceflow.exceptions import VoiceFlowError

    # Resolve text input
    if text is None and input_file is None:
        # Try stdin
        if not sys.stdin.isatty():
            text = sys.stdin.read().strip()
        else:
            console.print("[red]Error:[/red] Provide --text, --file, or pipe via stdin.")
            raise SystemExit(1)

    if input_file is not None:
        text = Path(input_file).read_text(encoding="utf-8").strip()

    if not text:
        console.print("[red]Error:[/red] Empty text input.")
        raise SystemExit(1)

    # Resolve format
    fmt = output_format or settings.default_format

    # Resolve output path
    if out is None:
        settings.output_dir.mkdir(parents=True, exist_ok=True)
        out = str(settings.output_dir / f"voiceflow_output.{fmt}")

    output_path = Path(out)

    # Header
    console.print()
    console.print(f"  [bold]VoiceFlow AI[/bold] v{__version__}")
    console.print("  " + "─" * 36)

    try:
        voice_cfg = asyncio.run(get_voice_config(voice))
        console.print(f"  Voice     : {voice_cfg.name} (ID: {voice_cfg.id})")
    except VoiceFlowError:
        console.print(f"  Voice     : {voice}")

    mode_label = "スロー" if slow else "ノーマル"
    console.print(f"  Mode      : {mode_label} (speed: {speed:.2f}, pitch: {pitch})")
    console.print(f"  Input     : {len(text)} chars")
    console.print(f"  Engine    : VOICEVOX @ {settings.voicevox_url}")
    console.print("  " + "─" * 36)

    # Generate
    try:
        with console.status("[bold green]Generating audio...", spinner="dots"):
            audio_bytes = asyncio.run(
                core_generate(
                    text=text,
                    voice=voice,
                    speed=speed,
                    pitch=pitch,
                    slow=slow,
                    output_format=fmt,
                    output_path=output_path,
                )
            )

        info = get_audio_info(audio_bytes) if fmt == "wav" else {"duration": 0, "size_bytes": len(audio_bytes)}
        console.print(f"  [green]✔[/green] Saved → {output_path}  "
                       f"({info.get('size_bytes', 0) / 1024 / 1024:.1f} MB, "
                       f"{info.get('duration', 0):.1f}s duration)")
        console.print()

    except VoiceFlowError as exc:
        console.print(f"\n  [red]✖ Error:[/red] {exc}\n")
        raise SystemExit(1)


# ---------------------------------------------------------------------------
# voices
# ---------------------------------------------------------------------------


@cli.group()
def voices():
    """Manage and list available voices."""


@voices.command("list")
def voices_list():
    """List all available VOICEVOX voices."""
    from voiceflow.voices import list_voices
    from voiceflow.exceptions import VoiceFlowError

    try:
        all_voices = asyncio.run(list_voices())
    except VoiceFlowError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise SystemExit(1)

    table = Table(title="🎌 Available Voices", min_width=60)
    table.add_column("ID", justify="right", style="cyan", no_wrap=True)
    table.add_column("Name", style="bold")
    table.add_column("Style", style="dim")
    table.add_column("Engine", style="green")
    table.add_column("Alias", style="yellow")

    for v in all_voices:
        table.add_row(str(v.id), v.name, v.style, v.engine, v.alias or "—")

    console.print()
    console.print(table)
    console.print()


# ---------------------------------------------------------------------------
# serve
# ---------------------------------------------------------------------------


@cli.command()
@click.option("--host", default=None, help="Bind host (default: from settings).")
@click.option("--port", "-p", type=int, default=None, help="Bind port (default: from settings).")
def serve(host: str | None, port: int | None):
    """Start the VoiceFlow AI REST API server."""
    import uvicorn
    from voiceflow.settings import settings

    bind_host = host or settings.api_host
    bind_port = port or settings.api_port

    console.print(f"\n  [bold]VoiceFlow AI[/bold] API Server v{__version__}")
    console.print(f"  Listening on http://{bind_host}:{bind_port}")
    console.print(f"  Docs:       http://{bind_host}:{bind_port}/docs\n")

    uvicorn.run(
        "voiceflow.api:app",
        host=bind_host,
        port=bind_port,
        reload=False,
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    cli()
