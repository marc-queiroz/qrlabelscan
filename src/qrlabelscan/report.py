"""Output report rendering and writing."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from qrlabelscan.models import ImageScanResult


def build_output_path(output_dir: Path, now: datetime | None = None) -> Path:
    """Build output report path with fixed naming format."""
    ts = (now or datetime.now()).strftime("%Y%m%d-%H%M%S")
    return output_dir / f"qrcode-output-{ts}.txt"


def format_report(results: list[ImageScanResult]) -> str:
    """Format results into the required block-based plain text format."""
    blocks: list[str] = []
    for result in results:
        lines = [
            f"# filename: {result.image_path.name}",
            f"# number of qrcodes found: {len(result.detections)}",
        ]
        lines.extend(detection.data for detection in result.detections)
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def write_report(results: list[ImageScanResult], output_path: Path) -> Path:
    """Write report to disk and return the path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(format_report(results), encoding="utf-8")
    return output_path
