"""
Speaker Diarization - Identify and separate different speakers
Uses pyannote.audio for state-of-the-art speaker detection
"""
import os
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from rich.console import Console

console = Console()


def is_diarization_available() -> bool:
    """Check if pyannote.audio is installed."""
    try:
        import torch
        from pyannote.audio import Pipeline
        return True
    except ImportError:
        return False


def get_hf_token() -> Optional[str]:
    """Get HuggingFace token from environment or user input."""
    # Check environment variable first
    token = os.getenv("HF_TOKEN") or os.getenv("HUGGING_FACE_TOKEN")
    
    if token:
        return token
    
    # Check if token is stored in HF cache
    try:
        from huggingface_hub import HfFolder
        token = HfFolder.get_token()
        if token:
            return token
    except:
        pass
    
    return None


def diarize_audio(
    audio_path: Path,
    num_speakers: Optional[int] = None,
    min_speakers: Optional[int] = None,
    max_speakers: Optional[int] = None,
    hf_token: Optional[str] = None
) -> List[Tuple[float, float, str]]:
    """
    Perform speaker diarization on audio file.
    
    Args:
        audio_path: Path to audio file (wav, mp3, mkv, etc.)
        num_speakers: Exact number of speakers (if known)
        min_speakers: Minimum number of speakers
        max_speakers: Maximum number of speakers
        hf_token: HuggingFace API token
        
    Returns:
        List of (start_time, end_time, speaker_label) tuples
    """
    if not is_diarization_available():
        raise ImportError(
            "Speaker diarization requires pyannote.audio. Install with:\n"
            "pip install pyannote.audio torch"
        )
    
    from pyannote.audio import Pipeline
    import torch
    
    # Get HF token
    if hf_token is None:
        hf_token = get_hf_token()
    
    if not hf_token:
        console.print("\n[yellow]⚠️  HuggingFace token required for speaker diarization[/yellow]")
        console.print("\n[cyan]Please follow these steps:[/cyan]")
        console.print("1. Go to https://huggingface.co/settings/tokens")
        console.print("2. Create a new token (read access is enough)")
        console.print("3. Accept the terms at https://huggingface.co/pyannote/speaker-diarization-3.1")
        console.print("4. Set environment variable: setx HF_TOKEN \"your-token-here\"")
        console.print("\nOr pass token via --hf-token parameter\n")
        raise ValueError("HuggingFace token is required")
    
    console.print(f"\n[cyan]🎤 Running speaker diarization on {audio_path.name}...[/cyan]")
    
    # Load the pretrained pipeline
    try:
        pipeline = Pipeline.from_pretrained(
            "pyannote/speaker-diarization-3.1",
            use_auth_token=hf_token  # Changed back to use_auth_token for pyannote.audio 3.3.2
        )
    except Exception as e:
        if "403" in str(e) or "401" in str(e):
            console.print("\n[red]❌ Authentication failed[/red]")
            console.print("[yellow]Please ensure you've accepted the user agreement at:[/yellow]")
            console.print("https://huggingface.co/pyannote/speaker-diarization-3.1")
            raise
        raise
    
    # Use GPU if available
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pipeline = pipeline.to(device)
    
    if torch.cuda.is_available():
        console.print(f"[green]✓[/green] Using GPU acceleration")
    else:
        console.print(f"[yellow]ℹ[/yellow] Using CPU (slower, consider installing CUDA for faster processing)")
    
    # Run diarization
    diarization_params = {}
    if num_speakers is not None:
        diarization_params["num_speakers"] = num_speakers
    else:
        if min_speakers is not None:
            diarization_params["min_speakers"] = min_speakers
        if max_speakers is not None:
            diarization_params["max_speakers"] = max_speakers
    
    console.print(f"[cyan]Processing... (this may take a few minutes)[/cyan]")
    diarization = pipeline(str(audio_path), **diarization_params)
    
    # Convert to list of segments
    segments = []
    for turn, _, speaker in diarization.itertracks(yield_label=True):
        segments.append((turn.start, turn.end, speaker))
    
    # Count unique speakers
    speakers = set(seg[2] for seg in segments)
    console.print(f"[green]✓[/green] Detected {len(speakers)} speaker(s)")
    
    return segments


def assign_speakers_to_transcription(
    transcription_segments: List[Dict],
    diarization_segments: List[Tuple[float, float, str]]
) -> List[Dict]:
    """
    Assign speaker labels to transcription segments.
    
    Args:
        transcription_segments: Whisper transcription segments
        diarization_segments: Speaker diarization segments
        
    Returns:
        Transcription segments with speaker labels added
    """
    enhanced_segments = []
    
    for trans_seg in transcription_segments:
        start = trans_seg["start"]
        end = trans_seg["end"]
        text = trans_seg["text"]
        
        # Find overlapping speaker
        # Use the speaker who speaks most during this segment
        speaker_times = {}
        
        for dia_start, dia_end, speaker in diarization_segments:
            # Calculate overlap
            overlap_start = max(start, dia_start)
            overlap_end = min(end, dia_end)
            overlap_duration = max(0, overlap_end - overlap_start)
            
            if overlap_duration > 0:
                speaker_times[speaker] = speaker_times.get(speaker, 0) + overlap_duration
        
        # Assign speaker with most overlap
        if speaker_times:
            speaker = max(speaker_times, key=speaker_times.get)
        else:
            speaker = "UNKNOWN"
        
        enhanced_segments.append({
            "start": start,
            "end": end,
            "text": text,
            "speaker": speaker
        })
    
    return enhanced_segments


def format_transcription_with_speakers(segments: List[Dict]) -> str:
    """
    Format transcription with speaker labels.
    
    Args:
        segments: Transcription segments with speaker labels
        
    Returns:
        Formatted text with speaker labels
    """
    output_lines = []
    current_speaker = None
    current_text = []
    
    for seg in segments:
        speaker = seg["speaker"]
        text = seg["text"].strip()
        
        if speaker != current_speaker:
            # New speaker - flush previous
            if current_speaker is not None and current_text:
                output_lines.append(f"\n[{current_speaker}]")
                output_lines.append(" ".join(current_text))
                output_lines.append("")
            
            current_speaker = speaker
            current_text = [text]
        else:
            current_text.append(text)
    
    # Flush last speaker
    if current_speaker is not None and current_text:
        output_lines.append(f"\n[{current_speaker}]")
        output_lines.append(" ".join(current_text))
    
    return "\n".join(output_lines)


def save_diarized_transcription(
    output_path: Path,
    segments: List[Dict],
    format: str = "txt"
):
    """
    Save transcription with speaker labels.
    
    Args:
        output_path: Output file path
        segments: Transcription segments with speaker labels
        format: Output format (txt, srt, json)
    """
    output_path = Path(output_path)
    
    if format == "txt":
        # Human-readable format with speaker labels
        text = format_transcription_with_speakers(segments)
        output_path.with_suffix(".txt").write_text(text, encoding="utf-8")
        
    elif format == "srt":
        # SRT format with speaker labels in text
        srt_lines = []
        for i, seg in enumerate(segments, 1):
            start = _format_srt_time(seg["start"])
            end = _format_srt_time(seg["end"])
            speaker = seg["speaker"]
            text = seg["text"].strip()
            
            srt_lines.append(str(i))
            srt_lines.append(f"{start} --> {end}")
            srt_lines.append(f"[{speaker}] {text}")
            srt_lines.append("")
        
        output_path.with_suffix(".srt").write_text("\n".join(srt_lines), encoding="utf-8")
        
    elif format == "json":
        # JSON format with detailed info
        import json
        output_path.with_suffix(".json").write_text(
            json.dumps(segments, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )


def _format_srt_time(seconds: float) -> str:
    """Format seconds as SRT timestamp."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
