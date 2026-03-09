"""Generate a small deterministic QR example image for local testing."""

from pathlib import Path

import qrcode


def main() -> None:
    output_dir = Path("examples/generated")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "example-single-qr.png"

    qr = qrcode.QRCode(version=1, box_size=8, border=2)
    qr.add_data("EXAMPLE-QR-12345")
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    image.save(output_file)

    print(f"Generated: {output_file}")


if __name__ == "__main__":
    main()
