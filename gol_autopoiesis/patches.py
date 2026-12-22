"""Patches and patch censuses.

patch of x at c : sigma_{-c} x |_M  (3x3 window re-centred on the origin)
patch census    : multiset of the non-empty patches of x (all-Off windows omitted)
"""
from __future__ import annotations

from collections import Counter
from typing import List, Tuple

from .core import M, Cell, Config, Pattern, dilate
from .gol import window


def patch(x, c: Cell) -> Pattern:
    return window(x, c)


def located_patches(x: Config) -> List[Tuple[Cell, Pattern]]:
    """(centre, patch) for every cell whose window is non-empty.
    Ordered top row first, left to right (display order only)."""
    cells = sorted(dilate(x.support()), key=lambda c: (-c[1], c[0]))
    return [(c, patch(x, c)) for c in cells]


def census(x: Config) -> List[Pattern]:
    """Patch census as a list (one entry per copy)."""
    return [p for _, p in located_patches(x)]


def census_counter(x: Config) -> Counter:
    """Patch census as a Counter over hashable patch keys."""
    return Counter(p.key() for p in census(x))
