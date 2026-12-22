"""Game of Life dynamics."""
from __future__ import annotations

from collections import Counter
from typing import Mapping

from .core import M, OFF, ON, Cell, Config, Pattern, add, neg, translate

_M_STAR = tuple(d for d in M if d != (0, 0))


def rule(window: Mapping[Cell, int]) -> int:
    """Local rule mu: A^M -> A. `window` is indexed by offsets in M."""
    s = window[(0, 0)]
    n = sum(window[d] for d in _M_STAR)
    return ON if n == 3 or (s == ON and n == 2) else OFF


def step(x: Config) -> Config:
    """tau(x)."""
    counts = Counter(add(c, d) for c in x.supp for d in _M_STAR)
    return Config(c for c, n in counts.items() if n == 3 or (n == 2 and c in x.supp))


def evolve(x: Config, n: int) -> list[Config]:
    """[x, tau(x), ..., tau^n(x)]."""
    out = [x]
    for _ in range(n):
        out.append(step(out[-1]))
    return out


def step_pattern(p: Pattern) -> Pattern:
    """tau(p): evolved states of the cells whose whole neighbourhood lies in dom(p)."""
    dom = p.domain()
    inner = [c for c in dom if translate(M, c) <= dom]
    return Pattern({c: rule({d: p[add(c, d)] for d in M}) for c in inner})


def window(x, c: Cell) -> Pattern:
    """sigma_{-c} x |_M, the neighbourhood of c re-centred on the origin."""
    return Pattern({d: x[add(c, d)] for d in M})
