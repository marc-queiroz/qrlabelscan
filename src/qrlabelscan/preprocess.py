"""Preprocessing strategies for QR detection."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(frozen=True, slots=True)
class PreprocessedImage:
    """A processed image variant and metadata label."""

    image: np.ndarray
    label: str


def build_variants(
    image: np.ndarray,
    *,
    upscale_factors: tuple[float, ...],
    use_adaptive_threshold: bool,
) -> list[PreprocessedImage]:
    """Build variants that improve detection robustness for small QRs."""
    variants: list[PreprocessedImage] = [PreprocessedImage(image=image, label="bgr")]

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    variants.append(PreprocessedImage(image=gray, label="gray"))

    if use_adaptive_threshold:
        adaptive = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            5,
        )
        variants.append(PreprocessedImage(image=adaptive, label="adaptive-threshold"))

    for factor in upscale_factors:
        if factor <= 1.0:
            continue
        resized = cv2.resize(
            gray,
            dsize=None,
            fx=factor,
            fy=factor,
            interpolation=cv2.INTER_CUBIC,
        )
        variants.append(PreprocessedImage(image=resized, label=f"gray-upscale-{factor:.1f}x"))

    return variants
