"""Cluster graphs: dependency graphs whose facts are "S is a cluster at t".

cluster : maximal king-connected set of On cells
parent  : one time step earlier, and some pair of cells within `reach`
          (king's-move distance; 2 by default)
"""
from __future__ import annotations

from typing import Callable, FrozenSet, List, NamedTuple, Sequence

from .core import Cell, Config, components, dilate
from .dependency import DependencyGraph, dependency_graph


class Cluster(NamedTuple):
    cells: FrozenSet[Cell]
    time: int


def shape(F: Cluster) -> FrozenSet[Cell]:
    """Cells up to translation: bounding box moved to have corner (0, 0)."""
    x0, y0 = min(c[0] for c in F.cells), min(c[1] for c in F.cells)
    return frozenset((x - x0, y - y0) for x, y in F.cells)


def clusters(x: Config, time: int = 0) -> List[Cluster]:
    """Clusters of x, topmost first, then left to right."""
    return sorted((Cluster(S, time) for S in components(x.support())),
                  key=lambda F: (-max(c[1] for c in F.cells), min(F.cells)))


def is_parent(F: Cluster, G: Cluster, reach: int = 2) -> bool:
    if G.time != F.time + 1:
        return False
    square = [(dx, dy) for dx in range(-reach, reach + 1) for dy in range(-reach, reach + 1)]
    return not dilate(F.cells, square).isdisjoint(G.cells)


def cluster_graph(xs: Sequence[Config], label: Callable = shape, reach: int = 2) -> DependencyGraph:
    """Cluster graph of a trajectory [x_0, x_1, ...], e.g. from gol.evolve.
    The trajectory need not follow the Life rule."""
    return dependency_graph([F for t, x in enumerate(xs) for F in clusters(x, t)],
                            label, lambda F, G: is_parent(F, G, reach))
