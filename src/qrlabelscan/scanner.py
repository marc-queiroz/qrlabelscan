"""High-level scanning orchestration."""

from __future__ import annotations

import logging
from pathlib import Path

import cv2
import numpy as np

from qrlabelscan.image_io import load_image
from qrlabelscan.models import ImageScanResult, QRDetection, ScanConfig
from qrlabelscan.preprocess import build_variants
from qrlabelscan.qr_decoder import QRDecoder, deduplicate_detections
from qrlabelscan.tiling import Tile, generate_tiles

LOGGER = logging.getLogger(__name__)


class QRScanner:
    """Orchestrates image preprocessing, decoding, and aggregation."""

    def __init__(self, config: ScanConfig | None = None) -> None:
        self.config = config or ScanConfig()
        self.decoder = QRDecoder()

    def scan_images(
        self, paths: list[Path], debug_root: Path | None = None
    ) -> list[ImageScanResult]:
        """Scan image files and return per-image results."""
        results: list[ImageScanResult] = []
        for path in paths:
            results.append(self.scan_image(path, debug_root=debug_root))
        return results

    def scan_image(self, path: Path, debug_root: Path | None = None) -> ImageScanResult:
        """Scan one image and return detections and errors."""
        result = ImageScanResult(image_path=path)
        try:
            image = load_image(path)
        except ValueError as exc:
            result.errors.append(str(exc))
            return result

        detections: list[QRDetection] = []

        for variant in build_variants(
            image,
            upscale_factors=self.config.upscale_factors,
            use_adaptive_threshold=self.config.use_adaptive_threshold,
        ):
            factor = _parse_upscale_factor(variant.label)
            variant_detections = self.decoder.decode(
                variant.image,
                source=f"full:{variant.label}",
                offset=(0, 0),
            )
            if factor != 1.0:
                variant_detections = [
                    _scale_detection_bbox(det, 1.0 / factor) for det in variant_detections
                ]
            detections.extend(variant_detections)

        tile_hits: list[tuple[Tile, QRDetection]] = []
        for tile in generate_tiles(image, self.config.tile_size, self.config.tile_overlap):
            tile_detections = self._scan_tile(tile)
            detections.extend(tile_detections)
            for detection in tile_detections:
                tile_hits.append((tile, detection))

        result.detections = deduplicate_detections(detections)

        if self.config.debug and debug_root is not None:
            self._save_debug_artifacts(image, path, result.detections, tile_hits, debug_root)

        return result

    def _scan_tile(self, tile: Tile) -> list[QRDetection]:
        all_detections: list[QRDetection] = []
        for variant in build_variants(
            tile.image,
            upscale_factors=self.config.upscale_factors,
            use_adaptive_threshold=self.config.use_adaptive_threshold,
        ):
            factor = _parse_upscale_factor(variant.label)
            detections = self.decoder.decode(
                variant.image,
                source=f"tile:{variant.label}",
                offset=(tile.x, tile.y),
            )
            if factor != 1.0:
                detections = [
                    _scale_detection_bbox(det, 1.0 / factor, tile.x, tile.y) for det in detections
                ]
            all_detections.extend(detections)
        return all_detections

    def _save_debug_artifacts(
        self,
        image: np.ndarray,
        image_path: Path,
        detections: list[QRDetection],
        tile_hits: list[tuple[Tile, QRDetection]],
        debug_root: Path,
    ) -> None:
        image_dir = debug_root / image_path.stem
        image_dir.mkdir(parents=True, exist_ok=True)

        annotated = image.copy()
        for idx, detection in enumerate(detections):
            x0, y0, x1, y1 = detection.bbox
            cv2.rectangle(annotated, (x0, y0), (x1, y1), (0, 255, 0), 2)
            cv2.putText(
                annotated,
                str(idx),
                (x0, max(10, y0 - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1,
                cv2.LINE_AA,
            )

        annotated_path = image_dir / "annotated-detections.png"
        cv2.imwrite(str(annotated_path), annotated)

        if self.config.save_detected_tiles and tile_hits:
            tiles_dir = image_dir / "tiles-with-detections"
            tiles_dir.mkdir(parents=True, exist_ok=True)
            for idx, (tile, detection) in enumerate(tile_hits):
                tile_path = tiles_dir / f"tile-{idx:04d}-x{tile.x}-y{tile.y}.png"
                cv2.imwrite(str(tile_path), tile.image)
                LOGGER.debug(
                    "Saved tile artifact for detection %s to %s", detection.data, tile_path
                )


def _scale_detection_bbox(
    detection: QRDetection,
    scale: float,
    tile_x: int = 0,
    tile_y: int = 0,
) -> QRDetection:
    x0, y0, x1, y1 = detection.bbox
    scaled = (
        int((x0 - tile_x) * scale) + tile_x,
        int((y0 - tile_y) * scale) + tile_y,
        int((x1 - tile_x) * scale) + tile_x,
        int((y1 - tile_y) * scale) + tile_y,
    )
    return QRDetection(data=detection.data, bbox=scaled, source=detection.source)


def _parse_upscale_factor(label: str) -> float:
    if "upscale" not in label:
        return 1.0
    try:
        value = label.split("-")[-1].removesuffix("x")
        return float(value)
    except (ValueError, IndexError):
        return 1.0
