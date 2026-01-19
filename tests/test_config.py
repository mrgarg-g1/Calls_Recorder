from pathlib import Path

import pytest

from transcriber.config import Settings, load_settings


def test_load_settings_creates_directories(tmp_path: Path) -> None:
    output_dir = tmp_path / "outputs"
    cache_dir = tmp_path / "cache"
    settings = load_settings(
        {
            "model_size": "tiny",
            "output_dir": output_dir,
            "cache_dir": cache_dir,
        }
    )
    assert settings.output_dir == output_dir.resolve()
    assert settings.cache_dir == cache_dir.resolve()
    assert output_dir.exists()
    assert cache_dir.exists()


def test_invalid_model_raises() -> None:
    with pytest.raises(ValueError):
        Settings(model_size="invalid")
