"""Utilities for capturing screen recordings via ffmpeg."""
from __future__ import annotations

import datetime as dt
import os
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional, Sequence, Union

FFMPEG_BINARIES = ("ffmpeg", "ffmpeg.exe")


class ScreenRecordingError(RuntimeError):
    """Raised when screen recording cannot be started."""


def find_ffmpeg(override: Optional[str] = None) -> str:
    candidates: List[str] = []
    if override:
        candidates.append(str(override))

    env_override = (
        os.environ.get("TRANSCRIBER_FFMPEG")
        or os.environ.get("FFMPEG_PATH")
        or os.environ.get("FFMPEG_HOME")
    )
    if env_override:
        candidates.append(env_override)

    candidates.extend(FFMPEG_BINARIES)

    for candidate in candidates:
        resolved = _resolve_ffmpeg_candidate(candidate)
        if resolved:
            return resolved

    raise ScreenRecordingError(
        "ffmpeg executable not found. Install it, set TRANSCRIBER_FFMPEG/FFMPEG_PATH, or pass --ffmpeg-path."
    )


def timestamped_filename(prefix: str = "recording", suffix: str = ".mkv") -> str:
    now = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{prefix}-{now}{suffix}"


AudioDevice = Union[str, Sequence[str]]


def build_ffmpeg_command(
    output_path: Path,
    framerate: int = 30,
    region: Optional[str] = None,
    audio_device: Optional[AudioDevice] = None,
    video_source: str = "desktop",
    video_codec: str = "libx264",
    audio_codec: str = "aac",
    preset: str = "ultrafast",
    additional_args: Optional[List[str]] = None,
    ffmpeg_path: Optional[str] = None,
) -> List[str]:
    """
    Build FFmpeg command for screen recording.
    
    IMPORTANT: For Teams audio, you MUST use Stereo Mix as audio_device!
    Example: audio_device="Stereo Mix (Realtek(R) Audio)"
    """
    ffmpeg = find_ffmpeg(ffmpeg_path)
    cmd: List[str] = [
        ffmpeg,
        "-y",
        "-f",
        "gdigrab",
        "-framerate",
        str(framerate),
    ]
    if region:
        parts = [part.strip() for part in region.split(",") if part.strip()]
        if len(parts) != 4:
            raise ScreenRecordingError(
                "Region must be formatted as 'offset_x,offset_y,width,height'"
            )
        offset_x, offset_y, width, height = parts
        cmd += ["-offset_x", offset_x, "-offset_y", offset_y, "-video_size", f"{width}x{height}"]
    
    cmd += ["-i", video_source]

    # Capture audio from specified device(s) (e.g., Stereo Mix + headset mic)
    audio_inputs: List[str] = []
    if isinstance(audio_device, (list, tuple)):
        audio_inputs = [device for device in audio_device if device]
    elif isinstance(audio_device, str) and audio_device:
        audio_inputs = [audio_device]

    for device in audio_inputs:
        cmd += [
            "-f",
            "dshow",
            "-i",
            f"audio={device}",
        ]

    cmd += [
        "-c:v",
        video_codec,
        "-preset",
        preset,
        "-pix_fmt",
        "yuv420p",
    ]
    
    # Audio encoding setup
    if not audio_inputs:
        cmd += ["-an"]
    elif len(audio_inputs) == 1:
        cmd += ["-c:a", audio_codec]
    else:
        # Build filter chain: noise reduction + boost + normalize each input BEFORE mixing
        # First input is typically Stereo Mix (system audio), second is microphone
        filter_parts = []
        for index in range(len(audio_inputs)):
            # For Stereo Mix (index 0), apply extra volume boost before normalization
            # This compensates for weak system audio capture
            if index == 0:
                # Stereo Mix: noise reduction → 12dB boost → normalize
                filter_parts.append(f"[{index + 1}:a]highpass=f=200,lowpass=f=3000,afftdn=nf=-25,volume=12dB,loudnorm=I=-16:TP=-1.5:LRA=11[a{index}]")
            else:
                # Microphone: noise reduction → normalize
                filter_parts.append(f"[{index + 1}:a]highpass=f=200,lowpass=f=3000,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11[a{index}]")
        
        # Mix the processed inputs
        normalized_inputs = "".join(f"[a{index}]" for index in range(len(audio_inputs)))
        filter_parts.append(f"{normalized_inputs}amix=inputs={len(audio_inputs)}:normalize=0[aout]")
        
        filter_complex = ";".join(filter_parts)
        cmd += [
            "-filter_complex",
            filter_complex,
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:a",
            audio_codec,
        ]

    if additional_args:
        cmd += additional_args

    cmd.append(str(output_path))
    return cmd


def start_recording(
    output_path: Path,
    framerate: int = 30,
    region: Optional[str] = None,
    audio_device: Optional[AudioDevice] = None,
    video_source: str = "desktop",
    video_codec: str = "libx264",
    audio_codec: str = "aac",
    preset: str = "ultrafast",
    additional_args: Optional[List[str]] = None,
    ffmpeg_path: Optional[str] = None,
) -> subprocess.Popen:
    """
    Start screen recording with FFmpeg.
    
    IMPORTANT: For Teams audio, set audio_device="Stereo Mix (Realtek(R) Audio)"
    """
    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = build_ffmpeg_command(
        output_path=output_path,
        framerate=framerate,
        region=region,
        audio_device=audio_device,
        video_source=video_source,
        video_codec=video_codec,
        audio_codec=audio_codec,
        preset=preset,
        additional_args=additional_args,
        ffmpeg_path=ffmpeg_path,
    )

    try:
        process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=None,
            stderr=None,
        )
    except OSError as exc:
        raise ScreenRecordingError(f"Failed to launch ffmpeg: {exc}") from exc

    return process


def stop_recording(process: subprocess.Popen, timeout: float = 10.0) -> None:
    if process.stdin:
        try:
            process.stdin.write(b"q")
            process.stdin.flush()
        except BrokenPipeError:
            pass
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.terminate()
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()

    # FFmpeg exit codes:
    # 0 = normal exit
    # 255 = interrupted by signal (Ctrl+C) - this is OK
    # Other codes = actual errors
    if process.returncode not in (0, 255, None):
        stderr = ""
        if process.stderr:
            try:
                stderr = process.stderr.read().decode("utf-8", "ignore")
            except Exception:
                stderr = "<unable to decode stderr>"
        raise ScreenRecordingError(
            f"ffmpeg exited with code {process.returncode}. Details: {stderr.strip()}"
        )


def get_audio_devices(ffmpeg_path: Optional[str] = None) -> List[str]:
    """Get list of available audio devices using FFmpeg."""
    try:
        ffmpeg = find_ffmpeg(ffmpeg_path)
        result = subprocess.run(
            [ffmpeg, "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        # FFmpeg prints device list to stderr
        output = result.stderr
        
        devices = []
        for line in output.split('\n'):
            if '"' in line and '(audio)' in line:
                # Extract device name from quotes
                start = line.find('"')
                end = line.find('"', start + 1)
                if start != -1 and end != -1:
                    devices.append(line[start+1:end])
        
        return devices
    except Exception:
        return []


def detect_best_audio_device(ffmpeg_path: Optional[str] = None) -> List[str]:
    """
    Auto-detect the best audio capture sources.

    Preference order:
    1. VB-CABLE Output (best for Teams audio capture) + headset mic
    2. Stereo Mix + headset mic (fallback)
    3. VB-CABLE or Stereo Mix alone
    4. Headset mic alone
    5. Hard-coded fallback

    Returns:
        List of device names to capture (one or two entries).
    """
    devices = get_audio_devices(ffmpeg_path)

    # Check for VB-CABLE (virtual audio cable - best solution)
    vb_cable = next((device for device in devices if "CABLE Output" in device and "VB-Audio" in device), None)
    
    # Check for Stereo Mix (fallback)
    stereo_mix = next((device for device in devices if "Stereo Mix" in device), None)
    
    # Check for headset microphone
    epos_mic = next(
        (
            device
            for device in devices
            if "EPOS PC 8" in device or "Microphone (EPOS PC 8 USB)" in device
        ),
        None,
    )

    # Prioritize VB-CABLE over Stereo Mix
    system_audio = vb_cable or stereo_mix

    if system_audio and epos_mic:
        return [system_audio, epos_mic]

    if system_audio:
        return [system_audio]

    if epos_mic:
        return [epos_mic]

    # Fallback: hardcoded Stereo Mix name
    return ["Stereo Mix (Realtek(R) Audio)"]


def _resolve_ffmpeg_candidate(candidate: str) -> Optional[str]:
    candidate_path = Path(candidate).expanduser()

    if candidate_path.is_dir():
        exe_name = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
        nested = candidate_path / exe_name
        if nested.exists():
            return str(nested.resolve())

    if candidate_path.is_file():
        return str(candidate_path.resolve())

    found = shutil.which(str(candidate_path))
    if found:
        return found

    # On Windows, try appending .exe if missing.
    if os.name == "nt" and candidate_path.suffix == "":
        with_exe = candidate_path.with_suffix(".exe")
        if with_exe.is_file():
            return str(with_exe.resolve())
        found = shutil.which(str(with_exe))
        if found:
            return found

    return None
