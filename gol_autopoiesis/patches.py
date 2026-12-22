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


_READING = [(dx, dy) for dy in (1, 0, -1) for dx in (-1, 0, 1)]  # top row first


def word(p: Pattern) -> str:
    """The patch as a 9-character 0/1 string in reading order (top-left first)."""
    return "".join(str(p[d]) for d in _READING)


def census(x: Config, order: str = "lex") -> List[Pattern]:
    """Patch census as a list (one entry per copy).
    order="lex": sorted by `word`, so equal patches are adjacent;
    order="position": by centre position, top row first."""
    ps = [p for _, p in located_patches(x)]
    if order == "lex":
        ps.sort(key=word)
    elif order != "position":
        raise ValueError(order)
    return ps


def census_counter(x: Config) -> Counter:
    """Patch census as a Counter over hashable patch keys."""
    return Counter(p.key() for p in census(x))
