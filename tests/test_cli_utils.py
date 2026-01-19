import threading
import time
from pathlib import Path
from types import SimpleNamespace

from transcriber.cli import (
    _file_fingerprint,
    _gather_devices_output,
    _last_segment_end,
    _prepare_watch_folder,
    _wait_for_file_stability,
)
from transcriber.transcription import Segment, TranscriptionResult


def test_file_fingerprint_changes_on_write(tmp_path: Path) -> None:
    path = tmp_path / "sample.txt"
    path.write_text("hello")
    first = _file_fingerprint(path)
    time.sleep(0.01)
    path.write_text("world")
    second = _file_fingerprint(path)
    assert first != second


def test_wait_for_file_stability_handles_updates(tmp_path: Path) -> None:
    path = tmp_path / "recording.wav"
    path.write_bytes(b"a" * 1024)

    def mutate() -> None:
        time.sleep(0.05)
        path.write_bytes(b"b" * 2048)

    thread = threading.Thread(target=mutate)
    thread.start()
    start = time.monotonic()
    _wait_for_file_stability(path, settle_seconds=0.05, poll_interval=0.01)
    elapsed = time.monotonic() - start
    thread.join()
    assert elapsed >= 0.05


def test_wait_for_file_stability_returns_when_stable(tmp_path: Path) -> None:
    path = tmp_path / "stable.wav"
    path.write_bytes(b"c" * 512)
    start = time.monotonic()
    _wait_for_file_stability(path, settle_seconds=0.05, poll_interval=0.01)
    elapsed = time.monotonic() - start
    assert elapsed >= 0.05
    assert elapsed < 0.2


def test_last_segment_end_returns_latest_timestamp() -> None:
    result = TranscriptionResult(
        text="hello",
        language="en",
        segments=[
            Segment(start=0.0, end=1.0, text="Hello"),
            Segment(start=1.0, end=3.5, text="world"),
        ],
    )
    assert _last_segment_end(result) == 3.5


def test_prepare_watch_folder_creates_directory(tmp_path: Path) -> None:
    folder = tmp_path / "new" / "nested"
    resolved = _prepare_watch_folder(folder)
    assert resolved.is_dir()
    assert resolved == folder.resolve()


def test_gather_devices_output(monkeypatch):
    monkeypatch.setattr("transcriber.cli.find_ffmpeg", lambda *a, **k: "ffmpeg")

    def fake_run(cmd, capture_output, text, check):
        assert cmd == ["ffmpeg", "-list_devices", "true", "-f", "dshow", "-i", "dummy"]
        return SimpleNamespace(stdout="stdout", stderr="stderr")

    monkeypatch.setattr("subprocess.run", fake_run)
    output = _gather_devices_output()
    assert output == "stdoutstderr"
