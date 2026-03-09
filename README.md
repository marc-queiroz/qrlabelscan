# qrlabelscan

`qrlabelscan` is a Python CLI tool that scans one or more images, detects and decodes QR codes, and writes results to a timestamped text report.

Phase 1 focuses on reliable QR decoding. The architecture already includes an OCR interface so Phase 2 can add reading the uppercase text printed near each QR code.

## Features
- Input modes:
  - Single image
  - Multiple images
  - Directory input
  - Recursive directory traversal
- Supported formats: `.png`, `.jpg`, `.jpeg`, `.webp`, `.bmp`, `.tif`, `.tiff`
- Multi-stage detection pipeline:
  - Full-image QR detection first
  - Overlapping tile scan for small QRs
  - Preprocessing variants (grayscale, upscale, adaptive threshold)
- Deduplication to reduce repeated detections from multiple passes
- Timestamped report output:
  - `qrcode-output-YYYYMMDD-HHMMSS.txt`
- Debug mode artifacts:
  - Annotated images with detections
  - Optional tile crops that produced detections

## Installation
```bash
python -m venv .venv
source .venv/bin/activate
make install
```

## Usage
```bash
qrlabelscan scan image.jpg
qrlabelscan scan image1.jpg image2.jpg
qrlabelscan scan ./images --recursive
```

Common options:
```bash
qrlabelscan scan ./images --recursive --output-dir ./out --verbose
qrlabelscan scan image.jpg --debug
```

## Output format
Each image contributes one block:

```text
# filename: image.jpg
# number of qrcodes found: 2
QR_VALUE_1
QR_VALUE_2
```

If none are found:

```text
# filename: image.jpg
# number of qrcodes found: 0
```

## Sample output filename
```text
qrcode-output-20260308-103512.txt
```

## Limitations (v0.1)
- Very low-contrast or heavily blurred QR codes may still fail.
- Deduplication is spatial + payload based; repeated identical payloads very close together can be merged.
- OCR for adjacent text is intentionally not implemented yet.

## Development
```bash
make format
make lint
make typecheck
make test
```

## Roadmap
- v0.2:
  - Add OCR provider abstraction implementations for adjacent text extraction
  - Associate decoded QR with nearest text region candidates
  - Configurable OCR confidence thresholds and post-processing for uppercase alphanumeric groups
- v0.3:
  - Export JSON/CSV reports
  - Optional parallel image processing

## License
Apache-2.0. See [LICENSE](LICENSE).
