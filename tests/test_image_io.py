from pathlib import Path

import pytest

from qrlabelscan.image_io import ImageDiscoveryError, discover_images


def test_discover_images_single_and_directory(tmp_path: Path) -> None:
    img1 = tmp_path / "a.jpg"
    img2 = tmp_path / "b.png"
    txt = tmp_path / "ignore.txt"
    img1.write_bytes(b"x")
    img2.write_bytes(b"x")
    txt.write_text("not image", encoding="utf-8")

    found = discover_images([img1, tmp_path], recursive=False)

    assert img1.resolve() in found
    assert img2.resolve() in found
    assert txt.resolve() not in found


def test_discover_images_recursive(tmp_path: Path) -> None:
    nested = tmp_path / "nested"
    nested.mkdir()
    img = nested / "c.webp"
    img.write_bytes(b"x")

    non_recursive = discover_images([tmp_path], recursive=False)
    recursive = discover_images([tmp_path], recursive=True)

    assert img.resolve() not in non_recursive
    assert img.resolve() in recursive


def test_discover_images_unsupported_file(tmp_path: Path) -> None:
    bad = tmp_path / "x.txt"
    bad.write_text("hello", encoding="utf-8")

    with pytest.raises(ImageDiscoveryError):
        discover_images([bad], recursive=False)
