from pathlib import Path

import qrcode

from qrlabelscan.models import ScanConfig
from qrlabelscan.scanner import QRScanner


def test_scanner_decodes_generated_qr(tmp_path: Path) -> None:
    image_path = tmp_path / "one-qr.png"

    qr = qrcode.QRCode(version=2, box_size=10, border=2)
    qr.add_data("INTEGRATION-QR-0001")
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(image_path)

    scanner = QRScanner(
        ScanConfig(
            tile_size=300,
            tile_overlap=60,
            upscale_factors=(1.0, 1.5),
            use_adaptive_threshold=True,
            debug=False,
        )
    )
    result = scanner.scan_image(image_path)

    assert not result.errors
    decoded = sorted({d.data for d in result.detections})
    assert decoded == ["INTEGRATION-QR-0001"]
