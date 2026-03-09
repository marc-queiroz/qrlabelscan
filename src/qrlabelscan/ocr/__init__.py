"""OCR extension interfaces."""

from qrlabelscan.ocr.base import NullOCRProvider, OCRCandidate, OCRProvider

__all__ = ["OCRProvider", "OCRCandidate", "NullOCRProvider"]
