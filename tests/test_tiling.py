import numpy as np

from qrlabelscan.tiling import generate_tiles


def test_generate_tiles_full_coverage() -> None:
    image = np.zeros((1000, 1000, 3), dtype=np.uint8)
    tiles = generate_tiles(image, tile_size=400, overlap=100)

    assert len(tiles) == 9
    assert (tiles[0].x, tiles[0].y) == (0, 0)
    assert (tiles[-1].x, tiles[-1].y) == (600, 600)


def test_generate_tiles_small_image() -> None:
    image = np.zeros((200, 300, 3), dtype=np.uint8)
    tiles = generate_tiles(image, tile_size=800, overlap=200)

    assert len(tiles) == 1
    assert tiles[0].image.shape == (200, 300, 3)
