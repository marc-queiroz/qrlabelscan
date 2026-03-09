from qrlabelscan.models import QRDetection
from qrlabelscan.qr_decoder import deduplicate_detections


def test_deduplicate_detections_same_payload_and_overlap() -> None:
    detections = [
        QRDetection(data="ABC", bbox=(10, 10, 40, 40), source="full"),
        QRDetection(data="ABC", bbox=(12, 12, 42, 42), source="tile"),
        QRDetection(data="XYZ", bbox=(80, 80, 120, 120), source="full"),
    ]

    deduped = deduplicate_detections(detections)

    assert len(deduped) == 2
    assert [item.data for item in deduped] == ["ABC", "XYZ"]


def test_deduplicate_detections_same_payload_far_apart_kept() -> None:
    detections = [
        QRDetection(data="ABC", bbox=(10, 10, 40, 40), source="full"),
        QRDetection(data="ABC", bbox=(300, 300, 330, 330), source="tile"),
    ]

    deduped = deduplicate_detections(detections)

    assert len(deduped) == 2
