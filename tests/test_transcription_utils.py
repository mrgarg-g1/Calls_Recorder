from transcriber.transcription import Segment, _format_timestamp, _render_srt


def test_format_timestamp_rounding() -> None:
    assert _format_timestamp(65.4321) == "00:01:05,432"


def test_render_srt_outputs_expected_format() -> None:
    segments = [
        Segment(start=0.0, end=1.23, text="Hello"),
        Segment(start=1.23, end=2.5, text="World"),
    ]
    srt = _render_srt(segments)
    assert "1" in srt.splitlines()[0]
    assert "00:00:00,000" in srt
    assert "Hello" in srt
    assert "World" in srt
