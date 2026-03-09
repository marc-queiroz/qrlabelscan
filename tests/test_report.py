from datetime import datetime
from pathlib import Path

from qrlabelscan.models import ImageScanResult, QRDetection
from qrlabelscan.report import build_output_path, format_report


def test_build_output_path_timestamp_format() -> None:
    out = build_output_path(Path("out"), now=datetime(2026, 3, 8, 11, 22, 33))
    assert out.name == "qrcode-output-20260308-112233.txt"


def test_format_report_with_and_without_detections() -> None:
    results = [
        ImageScanResult(
            image_path=Path("first.jpg"),
            detections=[QRDetection(data="Q1", bbox=(0, 0, 1, 1), source="full")],
        ),
        ImageScanResult(image_path=Path("second.jpg"), detections=[]),
    ]

    text = format_report(results)

    assert "# filename: first.jpg" in text
    assert "# number of qrcodes found: 1" in text
    assert "Q1" in text
    assert "# filename: second.jpg" in text
    assert "# number of qrcodes found: 0" in text
