"""Core transcription logic built on top of faster-whisper."""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable, List, Optional, TYPE_CHECKING

from .config import Settings

try:  # pragma: no cover - optional dependency
    from rich.console import Console
    from rich.table import Table
except Exception:  # pragma: no cover - rich is optional
    Console = Table = None

if TYPE_CHECKING:  # pragma: no cover - type hints only
    from faster_whisper import WhisperModel


class _PlainConsole:  # pragma: no cover - exercised only if rich missing
    def log(self, message: str) -> None:
        print(message)

    def print(self, message: str) -> None:
        print(message)


console = Console() if Console else _PlainConsole()


@dataclass
class Segment:
    start: float
    end: float
    text: str
    avg_logprob: Optional[float] = None
    compression_ratio: Optional[float] = None


@dataclass
class TranscriptionResult:
    text: str
    segments: List[Segment]
    language: Optional[str]

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "language": self.language,
            "segments": [asdict(segment) for segment in self.segments],
        }

    def save(self, base_path: Path) -> List[Path]:
        """Persist transcription to .txt, .json, and .srt files."""
        outputs: List[Path] = []
        base = base_path.with_suffix("")
        txt_path = base.with_suffix(".txt")
        json_path = base.with_suffix(".json")
        srt_path = base.with_suffix(".srt")

        txt_path.write_text(self.text, encoding="utf-8")
        outputs.append(txt_path)

        json_path.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
        outputs.append(json_path)

        srt_path.write_text(_render_srt(self.segments), encoding="utf-8")
        outputs.append(srt_path)
        return outputs


class WhisperTranscriber:
    """Thin wrapper that caches Whisper models and formats results."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self._model: Optional["WhisperModel"] = None

    def _select_device(self) -> str:
        if self.settings.device:
            return self.settings.device
        try:  # pragma: no cover - optional dependency
            import torch

            if torch.cuda.is_available():
                return "cuda"
        except ImportError:
            pass
        return "cpu"

    def _ensure_model(self):
        if self._model is None:
            device = self._select_device()
            console.log(f"Loading Whisper model '{self.settings.model_size}' on {device}…")
            try:
                from faster_whisper import WhisperModel
            except ImportError as exc:  # pragma: no cover - runtime safeguard
                raise RuntimeError(
                    "faster-whisper is required. Install dependencies with 'pip install -r requirements.txt'."
                ) from exc

            self._model = WhisperModel(
                self.settings.model_size,
                device=device,
                download_root=str(self.settings.cache_dir),
                compute_type=self.settings.compute_type,
            )
        return self._model

    def transcribe(
        self, 
        audio_path: Path, 
        prompt: Optional[str] = None,
        diarize: bool = False,
        num_speakers: Optional[int] = None,
        min_speakers: Optional[int] = None,
        max_speakers: Optional[int] = None,
        hf_token: Optional[str] = None
    ) -> TranscriptionResult:
        audio_path = audio_path.resolve()
        model = self._ensure_model()

        segments_iter, info = model.transcribe(
            str(audio_path),
            beam_size=self.settings.beam_size,
            language=self.settings.language,
            task="translate" if self.settings.translate else "transcribe",
            vad_filter=self.settings.vad_filter,
            initial_prompt=prompt,
        )

        segments = [_segment_from_whisper(seg) for seg in segments_iter]
        
        # Add speaker diarization if requested
        if diarize:
            segments = self._add_speaker_labels(
                audio_path, segments, num_speakers, min_speakers, max_speakers, hf_token
            )
        
        full_text = "\n".join(segment.text for segment in segments).strip()
        result = TranscriptionResult(text=full_text, segments=segments, language=info.language)
        self._render_summary(audio_path, result)
        return result

    def _add_speaker_labels(
        self,
        audio_path: Path,
        segments: List[Segment],
        num_speakers: Optional[int],
        min_speakers: Optional[int],
        max_speakers: Optional[int],
        hf_token: Optional[str]
    ) -> List[Segment]:
        """Add speaker labels to transcription segments."""
        try:
            from .diarization import (
                diarize_audio,
                assign_speakers_to_transcription,
                is_diarization_available
            )
        except ImportError:
            console.print("\n[red]❌ Speaker diarization not available[/red]")
            console.print("[yellow]Install with: pip install pyannote.audio torch[/yellow]\n")
            return segments
        
        if not is_diarization_available():
            console.print("\n[red]❌ pyannote.audio not installed[/red]")
            console.print("[yellow]Install with: pip install pyannote.audio torch[/yellow]\n")
            return segments
        
        # Perform diarization
        diarization_segments = diarize_audio(
            audio_path,
            num_speakers=num_speakers,
            min_speakers=min_speakers,
            max_speakers=max_speakers,
            hf_token=hf_token
        )
        
        # Convert Segment objects to dicts for processing
        segment_dicts = [
            {
                "start": seg.start,
                "end": seg.end,
                "text": seg.text
            }
            for seg in segments
        ]
        
        # Assign speakers
        enhanced_dicts = assign_speakers_to_transcription(segment_dicts, diarization_segments)
        
        # Convert back to Segment objects with speaker info
        enhanced_segments = []
        for seg_dict in enhanced_dicts:
            seg = Segment(
                start=seg_dict["start"],
                end=seg_dict["end"],
                text=f"[{seg_dict['speaker']}] {seg_dict['text']}"  # Include speaker in text
            )
            enhanced_segments.append(seg)
        
        return enhanced_segments

    def _render_summary(self, audio_path: Path, result: TranscriptionResult) -> None:
        preview = result.text[:120] + ("…" if len(result.text) > 120 else "")
        if Table:
            table = Table(title=f"Transcription summary — {audio_path.name}")
            table.add_column("Language", justify="center")
            table.add_column("Segments", justify="right")
            table.add_column("Preview", justify="left", overflow="fold")
            table.add_row(result.language or "auto", str(len(result.segments)), preview)
            console.print(table)
        else:  # pragma: no cover - only when rich missing
            console.print(
                f"Transcription summary — {audio_path.name}: language={result.language or 'auto'}, segments={len(result.segments)}\n{preview}"
            )


def _segment_from_whisper(segment) -> Segment:
    return Segment(
        start=segment.start,
        end=segment.end,
        text=segment.text.strip(),
        avg_logprob=getattr(segment, "avg_logprob", None),
        compression_ratio=getattr(segment, "compression_ratio", None),
    )


def _render_srt(segments: Iterable[Segment]) -> str:
    entries = []
    for idx, segment in enumerate(segments, start=1):
        entries.append(
            "\n".join(
                [
                    str(idx),
                    f"{_format_timestamp(segment.start)} --> {_format_timestamp(segment.end)}",
                    segment.text,
                    "",
                ]
            )
        )
    return "\n".join(entries).strip()


def _format_timestamp(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:06.3f}".replace(".", ",")
