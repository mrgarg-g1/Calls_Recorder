"""Configuration helpers for the transcription toolkit."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic import BaseSettings, Field, validator


class Settings(BaseSettings):
    """Application settings with sane defaults for CPU-only laptops."""

    model_size: str = Field(
        "small",
        description="Name of the Whisper model to load (e.g. tiny, base, small, medium).",
    )
    compute_type: str = Field(
        "int8",
        description="Mixed precision type. int8 is CPU friendly; float16 requires a GPU.",
    )
    beam_size: int = Field(5, description="Beam size for decoding.")
    vad_filter: bool = Field(
        False, description="Enable voice activity detection to trim long silences.")
    language: Optional[str] = Field(
        None,
        description="Force language code (e.g. 'en'). If None, language will be detected.",
    )
    translate: bool = Field(
        False,
        description="When True, the transcription is translated to English.",
    )
    device: Optional[str] = Field(
        None,
        description="Force device (cpu, cuda, auto). Auto picks CUDA if available.",
    )
    output_dir: Path = Field(
        Path("outputs"), description="Directory where transcripts will be written."
    )
    cache_dir: Path = Field(
        Path.home() / ".cache" / "transcriber",
        description="Directory where Whisper models will be cached.",
    )
    playback_speed: float = Field(
        1.0,
        description="Playback speed of the video (e.g., 2.0 for 2x speed). Audio will be slowed to 1x.",
    )

    class Config:
        env_prefix = "TRANSCRIBER_"
        env_file = ".env"
        case_sensitive = False

    @validator("model_size")
    def _validate_model(cls, value: str) -> str:
        valid = {"tiny", "base", "small", "medium", "large-v1", "large-v2", "large-v3"}
        if value not in valid:
            raise ValueError(f"Unsupported model '{value}'. Valid options: {sorted(valid)}")
        return value

    @validator("compute_type")
    def _validate_compute(cls, value: str) -> str:
        valid = {"int8", "int8_float16", "float16", "float32"}
        if value not in valid:
            raise ValueError(f"Unsupported compute type '{value}'. Valid options: {sorted(valid)}")
        return value

    @validator("beam_size")
    def _validate_beam(cls, value: int) -> int:
        if value < 1:
            raise ValueError("beam_size must be at least 1")
        return value

    @validator("output_dir", "cache_dir", pre=True)
    def _ensure_path(cls, value) -> Path:
        return Path(value).expanduser().resolve()


def load_settings(overrides: Optional[dict] = None) -> Settings:
    """Load settings with optional overrides from CLI."""
    data = overrides.copy() if overrides else {}
    settings = Settings(**data)
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    settings.cache_dir.mkdir(parents=True, exist_ok=True)
    return settings
