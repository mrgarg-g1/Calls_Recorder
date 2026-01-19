from pathlib import Path

import pytest

from transcriber import recorder


@pytest.fixture(autouse=True)
def patch_ffmpeg(monkeypatch):
    monkeypatch.setattr(recorder, "find_ffmpeg", lambda *a, **k: "ffmpeg")


def test_build_command_without_audio(tmp_path: Path) -> None:
    output = tmp_path / "capture.mkv"
    cmd = recorder.build_ffmpeg_command(output_path=output, framerate=25)
    assert cmd[:6] == ["ffmpeg", "-y", "-f", "gdigrab", "-framerate", "25"]
    assert "-an" in cmd
    assert str(output) == cmd[-1]


def test_build_command_with_audio(tmp_path: Path) -> None:
    output = tmp_path / "capture.mkv"
    cmd = recorder.build_ffmpeg_command(
        output_path=output,
        audio_device="Microphone (Test)",
    )
    assert "-f" in cmd
    assert "dshow" in cmd
    assert "audio=Microphone (Test)" in " ".join(cmd)
    assert "-c:a" in cmd


def test_region_validation(tmp_path: Path) -> None:
    output = tmp_path / "capture.mkv"
    with pytest.raises(recorder.ScreenRecordingError):
        recorder.build_ffmpeg_command(output_path=output, region="100,100,1920")


def test_timestamped_filename() -> None:
    name = recorder.timestamped_filename("demo", ".mp4")
    assert name.startswith("demo-")
    assert name.endswith(".mp4")
    assert len(name) > len("demo-.mp4")


def test_resolve_candidate_directory(tmp_path: Path) -> None:
    exe = tmp_path / ("ffmpeg.exe" if recorder.os.name == "nt" else "ffmpeg")
    exe.write_text("")
    resolved = recorder._resolve_ffmpeg_candidate(str(tmp_path))
    assert resolved == str(exe.resolve())


def test_resolve_candidate_file(tmp_path: Path) -> None:
    exe = tmp_path / "custom-ffmpeg.exe"
    exe.write_text("")
    resolved = recorder._resolve_ffmpeg_candidate(str(exe))
    assert resolved == str(exe.resolve())
