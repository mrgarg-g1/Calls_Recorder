"""Audio utilities for preparing Teams recordings for transcription."""
from __future__ import annotations

import subprocess
from pathlib import Path

import soundfile as sf

from .recorder import find_ffmpeg, ScreenRecordingError


class AudioPreparationError(RuntimeError):
    """Raised when audio cannot be prepared."""


def extract_audio(
    source_path: Path,
    output_path: Path,
    samplerate: int = 16000,
    channels: int = 1,
    playback_speed: float = 1.0,
) -> Path:
    """
    Convert any media file to a WAV that's ready for Whisper.
    
    OPTIMIZED for speed: Skips video decoding entirely, only extracts audio.
    This makes processing 2-hour videos much faster!
    
    Args:
        source_path: Input video/audio file
        output_path: Output WAV file path
        samplerate: Target sample rate (default: 16000 Hz for Whisper)
        channels: Number of audio channels (default: 1 for mono)
        playback_speed: Original playback speed (e.g., 2.0 for 2x speed)
                       Audio will be slowed down by 1/playback_speed
    """
    source_path = source_path.resolve()
    output_path = output_path.resolve()
    try:
        ffmpeg = find_ffmpeg()
    except ScreenRecordingError as exc:
        raise AudioPreparationError(str(exc)) from exc
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(source_path),
        "-vn",  # CRITICAL: Skip video entirely for faster processing!
    ]
    
    # Build audio filter chain
    filters = []
    
    # Apply audio speed correction if needed (e.g., 2x → 1x)
    if playback_speed != 1.0:
        # atempo filter: 0.5 = slow down 2x speed to 1x (half speed)
        #                2.0 = speed up 0.5x to 1x (double speed)
        # Formula: atempo = 1.0 / playback_speed
        atempo = 1.0 / playback_speed
        
        # FFmpeg atempo filter has limits: 0.5 to 2.0
        # For values outside this range, chain multiple filters
        if 0.5 <= atempo <= 2.0:
            filters.append(f"atempo={atempo}")
        elif atempo < 0.5:
            # For very slow speeds, chain atempo filters
            # e.g., 4x speed needs atempo=0.25 = atempo=0.5,atempo=0.5
            filters.append(f"atempo=0.5,atempo={atempo/0.5}")
        else:  # atempo > 2.0
            # For very fast speeds, chain atempo filters
            filters.append(f"atempo=2.0,atempo={atempo/2.0}")
    
    # Add dynamic audio normalization
    # loudnorm: EBU R128 loudness normalization to -16 LUFS (standard for speech)
    # This ensures consistent volume regardless of input level
    filters.append("loudnorm=I=-16:TP=-1.5:LRA=11")
    
    # Apply all filters
    if filters:
        cmd.extend(["-af", ",".join(filters)])
    
    cmd.extend([
        "-ac",
        str(channels),
        "-ar",
        str(samplerate),
        "-f",
        "wav",
        str(output_path),
    ])

    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if proc.returncode != 0:
        raise AudioPreparationError(
            f"ffmpeg failed with code {proc.returncode}: {proc.stderr.decode('utf-8', 'ignore')}"
        )
    return output_path


def is_audio_file(path: Path) -> bool:
    """Best-effort check that the file contains audio."""
    try:
        with sf.SoundFile(path):
            return True
    except (RuntimeError, FileNotFoundError):
        return False
