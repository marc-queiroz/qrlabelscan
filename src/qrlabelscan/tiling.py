"""Overlapping tile generation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True, slots=True)
class Tile:
    """Image tile with origin in the full image."""

    image: np.ndarray
    x: int
    y: int


def _compute_starts(length: int, tile_size: int, overlap: int) -> list[int]:
    if length <= tile_size:
        return [0]

    step = max(1, tile_size - overlap)
    starts = list(range(0, length - tile_size + 1, step))
    last_start = length - tile_size
    if starts[-1] != last_start:
        starts.append(last_start)
    return starts


def generate_tiles(image: np.ndarray, tile_size: int, overlap: int) -> list[Tile]:
    """Create overlapping tiles that fully cover the image."""
    height, width = image.shape[:2]

    x_starts = _compute_starts(width, tile_size, overlap)
    y_starts = _compute_starts(height, tile_size, overlap)

    tiles: list[Tile] = []
    for y in y_starts:
        for x in x_starts:
            tiles.append(Tile(image=image[y : y + tile_size, x : x + tile_size], x=x, y=y))
    return tiles
