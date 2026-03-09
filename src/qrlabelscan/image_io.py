"""Image discovery and loading."""

from __future__ import annotations

import logging
from pathlib import Path

import cv2
import numpy as np

LOGGER = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


class ImageDiscoveryError(ValueError):
    """Raised for invalid input discovery arguments."""


def discover_images(inputs: list[Path], recursive: bool) -> list[Path]:
    """Resolve files and directories into a sorted list of image paths."""
    discovered: list[Path] = []

    for item in inputs:
        if not item.exists():
            raise ImageDiscoveryError(f"Input does not exist: {item}")

        if item.is_file():
            if item.suffix.lower() in SUPPORTED_EXTENSIONS:
                discovered.append(item)
            else:
                raise ImageDiscoveryError(f"Unsupported file extension: {item}")
            continue

        if item.is_dir():
            pattern = "**/*" if recursive else "*"
            for candidate in sorted(item.glob(pattern)):
                if candidate.is_file() and candidate.suffix.lower() in SUPPORTED_EXTENSIONS:
                    discovered.append(candidate)
            continue

        raise ImageDiscoveryError(f"Unsupported input type: {item}")

    deduped = sorted({path.resolve() for path in discovered})
    return deduped


def load_image(path: Path) -> np.ndarray:
    """Load an image in BGR format."""
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        msg = f"Could not read image: {path}"
        LOGGER.error(msg)
        raise ValueError(msg)
    return image
