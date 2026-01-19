"""Command line entrypoints for the transcription toolkit."""
from __future__ import annotations

from contextlib import contextmanager
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, Generator, Optional, Set, Tuple

import typer
from rich import print
from rich.panel import Panel

from .audio import AudioPreparationError, extract_audio, is_audio_file
from .config import Settings, load_settings
from .recorder import (
    ScreenRecordingError,
    find_ffmpeg,
    start_recording,
    stop_recording,
    timestamped_filename,
)
from .transcription import TranscriptionResult, WhisperTranscriber

app = typer.Typer(help="Offline-friendly transcription for Teams recordings.")


def _start_recording_indicator() -> Optional[subprocess.Popen]:
    """Start a visual recording indicator (colored border around screen)."""
    try:
        indicator_script = Path(__file__).parent / "recording_indicator.py"
        process = subprocess.Popen(
            [sys.executable, str(indicator_script)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        time.sleep(0.5)  # Give the window time to appear
        return process
    except Exception:
        return None


def _stop_recording_indicator(process: Optional[subprocess.Popen]) -> None:
    """Stop the visual recording indicator."""
    if process:
        try:
            process.terminate()
            process.wait(timeout=2)
        except Exception:
            try:
                process.kill()
            except Exception:
                pass


def _settings_from_cli(
    model_size: str,
    compute_type: str,
    beam_size: int,
    language: Optional[str],
    translate: bool,
    device: Optional[str],
    output_dir: Path,
    cache_dir: Path,
) -> Settings:
    overrides = {
        "model_size": model_size,
        "compute_type": compute_type,
        "beam_size": beam_size,
        "language": language,
        "translate": translate,
        "device": device,
        "output_dir": output_dir,
        "cache_dir": cache_dir,
    }
    return load_settings(overrides)


def _apply_transcription(
    input_path: Path,
    transcriber: WhisperTranscriber,
    settings: Settings,
    prompt: Optional[str],
    diarize: bool = False,
    num_speakers: Optional[int] = None,
    min_speakers: Optional[int] = None,
    max_speakers: Optional[int] = None,
    hf_token: Optional[str] = None
) -> Tuple["TranscriptionResult", Tuple[Path, ...]]:
    result, outputs = _transcribe_and_save(
        transcriber, 
        settings, 
        input_path, 
        prompt=prompt,
        diarize=diarize,
        num_speakers=num_speakers,
        min_speakers=min_speakers,
        max_speakers=max_speakers,
        hf_token=hf_token
    )
    title = f"Saved {input_path.name}"
    _print_outputs(outputs, title)
    return result, outputs


@app.command()
def transcribe(
    input_path: Path = typer.Argument(..., exists=True, help="Audio or video file to transcribe."),
    model_size: str = typer.Option("small", help="Whisper model to load."),
    compute_type: str = typer.Option("int8", help="Compute precision."),
    beam_size: int = typer.Option(5, help="Beam search width."),
    language: Optional[str] = typer.Option(None, help="Force language code (e.g. en)."),
    translate: bool = typer.Option(False, help="Translate transcription to English."),
    device: Optional[str] = typer.Option(None, help="Force device (cpu/cuda)."),
    output_dir: Path = typer.Option(Path("outputs"), help="Where to write transcripts."),
    cache_dir: Path = typer.Option(Path.home() / ".cache" / "transcriber", help="Model cache directory."),
    prompt: Optional[str] = typer.Option(None, help="Custom prompt to prime the decoder."),
    diarize: bool = typer.Option(False, help="Enable speaker diarization (identify different speakers)."),
    num_speakers: Optional[int] = typer.Option(None, help="Exact number of speakers (if known)."),
    min_speakers: Optional[int] = typer.Option(None, help="Minimum number of speakers."),
    max_speakers: Optional[int] = typer.Option(None, help="Maximum number of speakers."),
    hf_token: Optional[str] = typer.Option(None, help="HuggingFace API token for diarization."),
    playback_speed: float = typer.Option(1.0, help="Original playback speed (e.g., 2.0 for 2x speed video)."),
    delete_source: bool = typer.Option(False, help="Delete source video after successful transcription (saves disk space)."),
) -> None:
    """Transcribe a single recording with optional speaker diarization."""
    settings = _settings_from_cli(
        model_size=model_size,
        compute_type=compute_type,
        beam_size=beam_size,
        language=language,
        translate=translate,
        device=device,
        output_dir=output_dir,
        cache_dir=cache_dir,
    )
    settings.playback_speed = playback_speed  # Store playback speed in settings
    transcriber = WhisperTranscriber(settings)
    result, outputs = _apply_transcription(
        input_path, 
        transcriber, 
        settings, 
        prompt=prompt,
        diarize=diarize,
        num_speakers=num_speakers,
        min_speakers=min_speakers,
        max_speakers=max_speakers,
        hf_token=hf_token
    )
    
    # Delete source video if requested (after successful transcription)
    if delete_source and input_path.exists():
        print(f"[yellow]🗑️  Deleting source video to save disk space: {input_path.name}[/yellow]")
        input_path.unlink()
        print("[green]✓ Source video deleted[/green]")


@app.command()
def batch(
    folder: Path = typer.Argument(..., exists=True, file_okay=False, help="Folder of recordings."),
    pattern: str = typer.Option("*.mp4", help="Glob pattern for recordings."),
    model_size: str = typer.Option("small", help="Whisper model to load."),
    compute_type: str = typer.Option("int8", help="Compute precision."),
    beam_size: int = typer.Option(5, help="Beam search width."),
    language: Optional[str] = typer.Option(None, help="Force language code (e.g. en)."),
    translate: bool = typer.Option(False, help="Translate transcription to English."),
    device: Optional[str] = typer.Option(None, help="Force device (cpu/cuda)."),
    output_dir: Path = typer.Option(Path("outputs"), help="Where to write transcripts."),
    cache_dir: Path = typer.Option(Path.home() / ".cache" / "transcriber", help="Model cache directory."),
    prompt: Optional[str] = typer.Option(None, help="Custom prompt to prime the decoder."),
    delete_source: bool = typer.Option(False, help="Delete source videos after successful transcription."),
) -> None:
    """Transcribe every recording in a folder."""
    settings = _settings_from_cli(
        model_size=model_size,
        compute_type=compute_type,
        beam_size=beam_size,
        language=language,
        translate=translate,
        device=device,
        output_dir=output_dir,
        cache_dir=cache_dir,
    )
    transcriber = WhisperTranscriber(settings)
    for path in sorted(folder.rglob(pattern)):
        try:
            print(f"[bold yellow]Processing[/bold yellow] {path.name}")
            result, outputs = _apply_transcription(path, transcriber, settings, prompt=prompt)
            
            # Delete source after successful transcription
            if delete_source and path.exists():
                print(f"[yellow]🗑️  Deleting: {path.name}[/yellow]")
                path.unlink()
        except Exception as exc:  # pragma: no cover - CLI boundary
            print(Panel(str(exc), title=f"Failed: {path.name}", style="bold red"))

@app.command()
def record(
    output_dir: Path = typer.Option(Path("recordings"), help="Where to store raw recordings."),
    filename: Optional[str] = typer.Option(None, help="Optional fixed filename (default timestamped)."),
    duration: Optional[int] = typer.Option(None, help="Auto-stop after N seconds."),
    framerate: int = typer.Option(30, help="Screen capture frame rate."),
    audio_device: str = typer.Option(
        "auto",
        help="Audio device (auto=EPOS headphones if detected, else Stereo Mix)"
    ),
    region: Optional[str] = typer.Option(None, help="Capture region 'offset_x,offset_y,width,height'."),
    video_source: str = typer.Option("desktop", help="gdigrab video source (usually 'desktop')."),
    video_codec: str = typer.Option("libx264", help="Video codec."),
    audio_codec: str = typer.Option("aac", help="Audio codec when audio_device set."),
    preset: str = typer.Option("ultrafast", help="ffmpeg preset for video encoder."),
    ffmpeg_path: Optional[str] = typer.Option(None, help="Optional path to ffmpeg executable or its parent folder."),
    show_indicator: bool = typer.Option(True, help="Show visual recording indicator (colored border)."),
    model_size: str = typer.Option("small", help="Whisper model to load."),
    compute_type: str = typer.Option("int8", help="Compute precision."),
    beam_size: int = typer.Option(5, help="Beam search width."),
    language: Optional[str] = typer.Option(None, help="Force language code (e.g. en)."),
    translate: bool = typer.Option(False, help="Translate transcription to English."),
    device: Optional[str] = typer.Option(None, help="Force device (cpu/cuda)."),
    output_dir_transcript: Path = typer.Option(Path("outputs"), help="Where to write transcripts."),
    cache_dir: Path = typer.Option(Path.home() / ".cache" / "transcriber", help="Model cache directory."),
    prompt: Optional[str] = typer.Option(None, help="Custom prompt to prime the decoder."),
    auto_transcribe: bool = typer.Option(True, help="Automatically transcribe after recording stops."),
    diarize: bool = typer.Option(False, help="Enable speaker diarization (identify different speakers)."),
    num_speakers: Optional[int] = typer.Option(None, help="Exact number of speakers (if known)."),
    min_speakers: Optional[int] = typer.Option(None, help="Minimum number of speakers."),
    max_speakers: Optional[int] = typer.Option(None, help="Maximum number of speakers."),
    hf_token: Optional[str] = typer.Option(None, help="HuggingFace API token for diarization."),
) -> None:
    """Record screen with auto-detected audio (EPOS headphones or Stereo Mix), then transcribe."""
    
    # Auto-detect audio device if set to "auto"
    if audio_device == "auto":
        from transcriber.recorder import detect_best_audio_device

        audio_devices = detect_best_audio_device(ffmpeg_path)
        devices_text = " + ".join(audio_devices)
        print(f"[cyan]🎧 Auto-detected audio device(s): {devices_text}[/cyan]")
    else:
        audio_devices = [audio_device]

    settings = _settings_from_cli(
        model_size=model_size,
        compute_type=compute_type,
        beam_size=beam_size,
        language=language,
        translate=translate,
        device=device,
        output_dir=output_dir_transcript,
        cache_dir=cache_dir,
    )
    transcriber = WhisperTranscriber(settings)

    output_dir.mkdir(parents=True, exist_ok=True)
    name = filename or timestamped_filename("meeting")
    output_path = output_dir / name
    if output_path.suffix == "":
        output_path = output_path.with_suffix(".mkv")

    # Start visual indicator if requested
    indicator_process = None
    if show_indicator:
        indicator_process = _start_recording_indicator()

    try:
        process = start_recording(
            output_path=output_path,
            framerate=framerate,
            region=region,
            audio_device=audio_devices,
            video_source=video_source,
            video_codec=video_codec,
            audio_codec=audio_codec,
            preset=preset,
            ffmpeg_path=ffmpeg_path,
        )
    except ScreenRecordingError as exc:
        if indicator_process:
            _stop_recording_indicator(indicator_process)
        raise typer.BadParameter(str(exc)) from exc

    # Display audio source info
    if audio_devices:
        if len(audio_devices) > 1:
            audio_status = f"🔊 MIXED AUDIO ({' + '.join(audio_devices)})"
        else:
            selected_device = audio_devices[0]
            if "EPOS PC 8" in selected_device or "Microphone (EPOS PC 8 USB)" in selected_device:
                audio_status = "🎧 EPOS HEADPHONES (Microphone)"
            elif "Stereo Mix" in selected_device:
                audio_status = "🔊 STEREO MIX (System Audio + Microphone)"
            else:
                audio_status = f"🎤 {selected_device}"
    else:
        audio_status = "⚠️ NO AUDIO"
    
    print(
        Panel(
            f"Recording to [bold]{output_path}[/bold]\n{audio_status}\nPress Ctrl+C to stop",
            title="🔴 Recording",
            style="bold green",
        )
    )

    try:
        if duration and duration > 0:
            time.sleep(duration)
        else:
            while True:
                time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        if indicator_process:
            _stop_recording_indicator(indicator_process)
        try:
            stop_recording(process)
        except ScreenRecordingError as exc:
            raise typer.BadParameter(str(exc)) from exc

    print(Panel(f"Recording saved: {output_path}", title="Recording stopped"))
    
    # OPTIMIZATION: Convert video to audio immediately for faster transcription
    # Keeps both video (backup) and audio (for transcription)
    print("\n[cyan]🔄 Converting video to audio (for faster transcription)...[/cyan]")
    from .audio import extract_audio
    
    audio_path = output_path.with_suffix(".wav")
    try:
        extract_audio(output_path, audio_path)
        video_size = output_path.stat().st_size / (1024 * 1024)  # MB
        audio_size = audio_path.stat().st_size / (1024 * 1024)  # MB
        
        print(f"[green]✓ Audio extracted: {audio_path.name}[/green]")
        print(f"[dim]  Video: {video_size:.1f} MB (kept as backup)[/dim]")
        print(f"[dim]  Audio: {audio_size:.1f} MB (for transcription)[/dim]")
        
        # Keep both files - video as backup, audio for fast transcription
        # Update output_path to point to audio file for transcription
        output_path = audio_path
        
    except Exception as exc:
        print(f"[yellow]⚠️  Could not convert to audio: {exc}[/yellow]")
        print("[dim]  Continuing with video file...[/dim]")

    if auto_transcribe:
        try:
            if diarize:
                print("[bold yellow]Starting transcription with speaker diarization...[/bold yellow]")
                print("[dim]This may take longer due to speaker identification...[/dim]")
            else:
                print("[bold yellow]Starting transcription...[/bold yellow]")
            _apply_transcription(
                output_path, 
                transcriber, 
                settings, 
                prompt=prompt,
                diarize=diarize,
                num_speakers=num_speakers,
                min_speakers=min_speakers,
                max_speakers=max_speakers,
                hf_token=hf_token
            )
        except Exception as exc:  # pragma: no cover - CLI boundary
            raise typer.BadParameter(f"Transcription failed: {exc}") from exc
    else:
        print("[dim]Skipping transcription (use --auto-transcribe to enable)[/dim]")


@app.command()
def devices(
    ffmpeg_path: Optional[str] = typer.Option(None, help="Optional path to ffmpeg executable or its parent folder."),
) -> None:
    """List available DirectShow capture devices via ffmpeg."""

    try:
        output = _gather_devices_output(ffmpeg_path)
    except ScreenRecordingError as exc:
        raise typer.BadParameter(str(exc)) from exc

    if not output.strip():
        output = "ffmpeg did not report any devices."

    print(Panel(output, title="DirectShow devices"))


@app.command()
def watch(
    folder: Path = typer.Argument(..., exists=False, file_okay=False, help="Folder to watch for recordings."),
    pattern: str = typer.Option("*.mp4", help="Glob pattern for recordings."),
    interval: float = typer.Option(5.0, min=0.5, help="Polling interval in seconds."),
    settle_seconds: float = typer.Option(10.0, min=1.0, help="How long a file must stay unchanged before processing."),
    continuous: bool = typer.Option(False, help="Keep updating transcripts while the file is still growing."),
    model_size: str = typer.Option("small", help="Whisper model to load."),
    compute_type: str = typer.Option("int8", help="Compute precision."),
    beam_size: int = typer.Option(5, help="Beam search width."),
    language: Optional[str] = typer.Option(None, help="Force language code (e.g. en)."),
    translate: bool = typer.Option(False, help="Translate transcription to English."),
    device: Optional[str] = typer.Option(None, help="Force device (cpu/cuda)."),
    output_dir: Path = typer.Option(Path("outputs"), help="Where to write transcripts."),
    cache_dir: Path = typer.Option(Path.home() / ".cache" / "transcriber", help="Model cache directory."),
    prompt: Optional[str] = typer.Option(None, help="Custom prompt to prime the decoder."),
) -> None:
    """Continuously watch a folder and transcribe finished recordings."""
    folder = _prepare_watch_folder(folder)

    settings = _settings_from_cli(
        model_size=model_size,
        compute_type=compute_type,
        beam_size=beam_size,
        language=language,
        translate=translate,
        device=device,
        output_dir=output_dir,
        cache_dir=cache_dir,
    )
    transcriber = WhisperTranscriber(settings)
    processed: Set[Path] = set()
    state: Dict[Path, Tuple[int, int]] = {}
    print(Panel(f"Watching {folder} for pattern '{pattern}'", title="Watcher ready"))
    try:
        while True:
            for path in sorted(folder.rglob(pattern)):
                if path.is_dir():
                    continue
                if not continuous and path in processed:
                    continue
                snapshot = state.get(path)
                try:
                    fingerprint = _file_fingerprint(path)
                except FileNotFoundError:
                    state.pop(path, None)
                    processed.discard(path)
                    continue
                if snapshot and snapshot == fingerprint:
                    if not continuous:
                        processed.add(path)
                    continue
                if continuous:
                    time.sleep(max(0.0, settle_seconds))
                else:
                    try:
                        _wait_for_file_stability(path, settle_seconds=settle_seconds, poll_interval=interval)
                    except FileNotFoundError:
                        state.pop(path, None)
                        processed.discard(path)
                        continue
                    except Exception as exc:  # pragma: no cover - watcher resilience
                        print(Panel(str(exc), title=f"Skipped: {path.name}", style="bold yellow"))
                        continue
                try:
                    print(f"[bold yellow]Processing[/bold yellow] {path.name}")
                    result, outputs = _apply_transcription(path, transcriber, settings, prompt=prompt)
                    new_fingerprint = _file_fingerprint(path)
                    state[path] = new_fingerprint
                    if not continuous:
                        processed.add(path)
                except Exception as exc:  # pragma: no cover - CLI boundary
                    print(Panel(str(exc), title=f"Failed: {path.name}", style="bold red"))
            time.sleep(interval)
    except KeyboardInterrupt:  # pragma: no cover - interactive command
        print(Panel("Watcher stopped.", title="Watch", style="bold green"))


@contextmanager
def _prepared_audio(input_path: Path, playback_speed: float = 1.0) -> Generator[Path, None, None]:
    input_path = input_path.resolve()
    if is_audio_file(input_path):
        yield input_path
        return
    with tempfile.TemporaryDirectory() as tmp_dir:
        wav_path = Path(tmp_dir) / f"{input_path.stem}.wav"
        try:
            yield extract_audio(input_path, wav_path, playback_speed=playback_speed)
        except AudioPreparationError as exc:
            raise typer.BadParameter(str(exc)) from exc


def _transcribe_and_save(
    transcriber: WhisperTranscriber,
    settings: Settings,
    input_path: Path,
    prompt: Optional[str],
    diarize: bool = False,
    num_speakers: Optional[int] = None,
    min_speakers: Optional[int] = None,
    max_speakers: Optional[int] = None,
    hf_token: Optional[str] = None
):
    playback_speed = getattr(settings, 'playback_speed', 1.0)
    with _prepared_audio(input_path, playback_speed=playback_speed) as prepared_path:
        result = transcriber.transcribe(
            prepared_path, 
            prompt=prompt,
            diarize=diarize,
            num_speakers=num_speakers,
            min_speakers=min_speakers,
            max_speakers=max_speakers,
            hf_token=hf_token
        )
    base_output = settings.output_dir / input_path.stem
    outputs = tuple(result.save(base_output))
    return result, outputs


def _print_outputs(outputs, title: str) -> None:
    print(Panel.fit("\n".join(str(path) for path in outputs), title=title))


def _wait_for_file_stability(path: Path, settle_seconds: float, poll_interval: float) -> None:
    if not path.exists():
        raise FileNotFoundError(path)
    fingerprint = _file_fingerprint(path)
    stable_since = time.monotonic()
    while True:
        time.sleep(poll_interval)
        if not path.exists():
            raise FileNotFoundError(path)
        current = _file_fingerprint(path)
        if current != fingerprint:
            fingerprint = current
            stable_since = time.monotonic()
            continue
        if time.monotonic() - stable_since >= settle_seconds:
            return


def _file_fingerprint(path: Path) -> tuple[int, int]:
    stats = path.stat()
    return stats.st_size, stats.st_mtime_ns


def _last_segment_end(result: "TranscriptionResult") -> float:
    if not result.segments:
        return 0.0
    return max(segment.end for segment in result.segments)


def _prepare_watch_folder(folder: Path) -> Path:
    folder = folder.expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _gather_devices_output(ffmpeg_path: Optional[str] = None) -> str:
    ffmpeg = find_ffmpeg(ffmpeg_path)
    cmd = [ffmpeg, "-list_devices", "true", "-f", "dshow", "-i", "dummy"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    except OSError as exc:  # pragma: no cover - runtime safeguard
        raise ScreenRecordingError(f"Failed to execute ffmpeg: {exc}") from exc
    stdout = result.stdout or ""
    stderr = result.stderr or ""
    return (stdout + stderr).strip()
