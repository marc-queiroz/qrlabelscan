"""OCR abstractions for future phase adjacent-text extraction."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np

from qrlabelscan.models import QRDetection


@dataclass(frozen=True, slots=True)
class OCRCandidate:
    """Potential OCR result associated with a QR detection."""

    qr_data: str
    text: str
    confidence: float


class OCRProvider(ABC):
    """Extensible OCR provider API for phase 2."""

    @abstractmethod
    def extract_adjacent_text(
        self, image: np.ndarray, qr_detections: list[QRDetection]
    ) -> list[OCRCandidate]:
        """Extract text near each QR code detection."""


class NullOCRProvider(OCRProvider):
    """No-op OCR provider used in phase 1."""

    def extract_adjacent_text(
        self, image: np.ndarray, qr_detections: list[QRDetection]
    ) -> list[OCRCandidate]:
        _ = image
        _ = qr_detections
        return []
