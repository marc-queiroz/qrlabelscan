"""QR decode service built on OpenCV."""

from __future__ import annotations

from collections.abc import Iterable
from math import hypot

import cv2
import numpy as np

from qrlabelscan.models import BBox, QRDetection


class QRDecoder:
    """Detect and decode QR codes from numpy image arrays."""

    def __init__(self) -> None:
        self.detector = cv2.QRCodeDetector()

    def decode(
        self, image: np.ndarray, *, source: str, offset: tuple[int, int] = (0, 0)
    ) -> list[QRDetection]:
        """Decode zero or more QR codes from the image."""
        detections: list[QRDetection] = []

        success, decoded_info, points, _ = self.detector.detectAndDecodeMulti(image)
        if success and points is not None:
            for value, poly in zip(decoded_info, points, strict=False):
                if value:
                    detections.append(
                        QRDetection(data=value, bbox=_poly_to_bbox(poly, offset), source=source)
                    )

        if detections:
            return detections

        value, poly, _ = self.detector.detectAndDecode(image)
        if value and poly is not None:
            detections.append(
                QRDetection(data=value, bbox=_poly_to_bbox(poly, offset), source=source)
            )

        return detections


def _poly_to_bbox(poly: np.ndarray, offset: tuple[int, int]) -> BBox:
    xs = poly[:, 0]
    ys = poly[:, 1]

    x0 = int(np.floor(xs.min())) + offset[0]
    y0 = int(np.floor(ys.min())) + offset[1]
    x1 = int(np.ceil(xs.max())) + offset[0]
    y1 = int(np.ceil(ys.max())) + offset[1]
    return (x0, y0, x1, y1)


def deduplicate_detections(detections: Iterable[QRDetection]) -> list[QRDetection]:
    """Drop duplicate detections from overlapping passes and tiles."""
    unique: list[QRDetection] = []

    for candidate in detections:
        duplicate = False
        for existing in unique:
            if existing.data != candidate.data:
                continue
            if _boxes_overlap_significantly(existing.bbox, candidate.bbox):
                duplicate = True
                break
        if not duplicate:
            unique.append(candidate)

    return unique


def _boxes_overlap_significantly(a: BBox, b: BBox) -> bool:
    ax0, ay0, ax1, ay1 = a
    bx0, by0, bx1, by1 = b

    inter_x0 = max(ax0, bx0)
    inter_y0 = max(ay0, by0)
    inter_x1 = min(ax1, bx1)
    inter_y1 = min(ay1, by1)

    inter_w = max(0, inter_x1 - inter_x0)
    inter_h = max(0, inter_y1 - inter_y0)
    inter_area = inter_w * inter_h
    if inter_area == 0:
        return _center_distance(a, b) <= 12.0

    a_area = max(1, (ax1 - ax0) * (ay1 - ay0))
    b_area = max(1, (bx1 - bx0) * (by1 - by0))
    iou = inter_area / float(a_area + b_area - inter_area)
    return iou >= 0.4


def _center_distance(a: BBox, b: BBox) -> float:
    ax = (a[0] + a[2]) / 2.0
    ay = (a[1] + a[3]) / 2.0
    bx = (b[0] + b[2]) / 2.0
    by = (b[1] + b[3]) / 2.0
    return float(hypot(ax - bx, ay - by))
