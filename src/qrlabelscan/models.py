"""Core models shared across services."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

BBox = tuple[int, int, int, int]


@dataclass(frozen=True, slots=True)
class QRDetection:
    """Single QR detection result in full-image coordinates."""

    data: str
    bbox: BBox
    source: str


@dataclass(slots=True)
class ImageScanResult:
    """Aggregated result for one input image."""

    image_path: Path
    detections: list[QRDetection] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class ScanConfig:
    """Runtime scan configuration."""

    tile_size: int = 800
    tile_overlap: int = 200
    upscale_factors: tuple[float, ...] = (1.0, 1.5, 2.0)
    use_adaptive_threshold: bool = True
    debug: bool = False
    save_detected_tiles: bool = False
