"""Named shapes, as Configs (On cells on an Off background).

Coordinates: x to the right, y upwards. Use `.support()` for the cell set,
`.shift(c)` to move one. `from_ascii` builds new shapes from text.
"""
from __future__ import annotations

from .core import Cell, Config, M, translate


def from_ascii(art: str, at: Cell = (0, 0), on: str = "#") -> Config:
    """Rows top to bottom; `on` marks On cells, anything else is Off.
    The bottom-left corner of the text block is placed at `at`."""
    rows = [r for r in art.strip("\n").splitlines()]
    rows = [r.strip() for r in rows]
    h = len(rows)
    cells = {(x + at[0], h - 1 - y + at[1])
             for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == on}
    return Config(cells)


# Still lifes
BLOCK = from_ascii("""
##
##
""")

TUB = from_ascii("""
.#.
#.#
.#.
""", at=(-1, -1))

# Oscillators
BLINKER_H = from_ascii("###", at=(-1, 0))
BLINKER_V = from_ascii("""
#
#
#
""", at=(0, -1))

FIGURE_8 = Config(M | translate(M, (3, 3)))

# Spaceships. GLIDER is the phase Beer calls the wedge (BufWedge^R_0 in the
# old notebooks); it moves by (1, -1) every 4 steps.
GLIDER = from_ascii("""
.#.
..#
###
""", at=(-1, -1))

LWSS = from_ascii("""
.#...
#....
#...#
####.
""")

# The unique pair (up to translation, rotation and reflection) of connected
# 6-cell shapes with the same patch census. Provisional names.
CENSUS_TWIN_A = from_ascii("""
...###
.##...
#.....
""")
CENSUS_TWIN_B = from_ascii("""
....##
.###..
#.....
""")

# Two still lifes (18 cells, connected, not related by any symmetry) with the
# same patch census, hence identical census trajectories. Provisional names.
STILL_TWIN_A = from_ascii("""
....##......
...#.#......
#.#..#.##.##
##...##.##.#
""")
STILL_TWIN_B = from_ascii("""
.......##...
......#.#...
#.##.#..#.##
##.##...##.#
""")

# A glider about to collide with a block. The first interaction is at step 4;
# from step 11 on a single block is left of the two. A second block, above, never
# interacts with them: its cluster graph is a separate piece.
GLIDER_AND_BLOCKS = Config(GLIDER.support() | BLOCK.shift((4, 0)).support()
                           | BLOCK.shift((0, 5)).support())

ALL = {
    "BLOCK": BLOCK, "TUB": TUB, "BLINKER_H": BLINKER_H, "BLINKER_V": BLINKER_V,
    "FIGURE_8": FIGURE_8, "GLIDER": GLIDER, "LWSS": LWSS,
    "GLIDER_AND_BLOCKS": GLIDER_AND_BLOCKS,
    "CENSUS_TWIN_A": CENSUS_TWIN_A, "CENSUS_TWIN_B": CENSUS_TWIN_B,
    "STILL_TWIN_A": STILL_TWIN_A, "STILL_TWIN_B": STILL_TWIN_B,
}
