"""Cells, patterns and configurations for binary CAs on Z^2.

Conventions follow the Terminology notebook:
  pattern        finite partial map C -> A (here a dict cell -> state)
  configuration  total map C -> A; here: finitely many On cells on an Off background
  support        cells with non-zero state
  sigma_c        shift; sigma_c(x)(d) = x(c + d)
"""
from __future__ import annotations

from typing import Iterable, Mapping, Tuple

Cell = Tuple[int, int]

OFF, ON = 0, 1

# Memory set of GoL: the Moore neighbourhood of the origin.
M: frozenset[Cell] = frozenset((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))


def add(c: Cell, d: Cell) -> Cell:
    return (c[0] + d[0], c[1] + d[1])


def neg(c: Cell) -> Cell:
    return (-c[0], -c[1])


def translate(cells: Iterable[Cell], c: Cell) -> frozenset[Cell]:
    """{d + c : d in cells}."""
    return frozenset(add(d, c) for d in cells)


def dilate(X: Iterable[Cell], Y: Iterable[Cell] = M) -> frozenset[Cell]:
    """X (+) Y = {x + y : x in X, y in Y}."""
    Y = tuple(Y)
    return frozenset(add(x, y) for x in X for y in Y)


def neighbourhood(c: Cell, m: Iterable[Cell] = M) -> frozenset[Cell]:
    """{c} (+) M."""
    return translate(m, c)


class Pattern(dict):
    """Finite partial assignment cell -> state. Equality is dict equality."""

    def domain(self) -> frozenset[Cell]:
        return frozenset(self.keys())

    def support(self) -> frozenset[Cell]:
        return frozenset(c for c, a in self.items() if a != OFF)

    def restrict(self, cells: Iterable[Cell]) -> "Pattern":
        """p|_S for S a subset of dom(p). Raises KeyError otherwise."""
        return Pattern({c: self[c] for c in cells})

    def shift(self, c: Cell) -> "Pattern":
        """Translate by c (the pattern sigma_{-c} p in shift-operator terms)."""
        return Pattern({add(d, c): a for d, a in self.items()})

    def over(self, other: Mapping[Cell, int]) -> "Pattern":
        """self |> other: self where defined, other elsewhere."""
        return Pattern({**other, **self})

    def contains(self, p: Mapping[Cell, int]) -> bool:
        """p is a restriction of self."""
        return all(c in self and self[c] == a for c, a in p.items())

    def key(self) -> frozenset:
        """Hashable form."""
        return frozenset(self.items())

    @staticmethod
    def const(cells: Iterable[Cell], state: int) -> "Pattern":
        return Pattern({c: state for c in cells})

    @staticmethod
    def on(cells: Iterable[Cell]) -> "Pattern":
        return Pattern.const(cells, ON)

    @staticmethod
    def off(cells: Iterable[Cell]) -> "Pattern":
        return Pattern.const(cells, OFF)

    def __repr__(self) -> str:
        return f"Pattern({dict(sorted(self.items()))})"


class Config:
    """Configuration with finite support on an all-Off background."""

    __slots__ = ("supp",)

    def __init__(self, supp: Iterable[Cell] = ()):
        self.supp = frozenset(supp)

    def support(self) -> frozenset[Cell]:
        return self.supp

    def __getitem__(self, c: Cell) -> int:
        return ON if c in self.supp else OFF

    def restrict(self, cells: Iterable[Cell]) -> Pattern:
        return Pattern({c: self[c] for c in cells})

    def shift(self, c: Cell) -> "Config":
        return Config(translate(self.supp, c))

    def contains(self, p: Mapping[Cell, int]) -> bool:
        return all(self[c] == a for c, a in p.items())

    def overlay(self, p: Mapping[Cell, int]) -> "Config":
        """p |> self."""
        dom = set(p.keys())
        return Config((self.supp - dom) | {c for c, a in p.items() if a != OFF})

    @staticmethod
    def of(p: Mapping[Cell, int]) -> "Config":
        """p |> Off_C."""
        return Config(c for c, a in p.items() if a != OFF)

    def __eq__(self, other) -> bool:
        return isinstance(other, Config) and self.supp == other.supp

    def __hash__(self) -> int:
        return hash(self.supp)

    def __repr__(self) -> str:
        return f"Config({sorted(self.supp)})"


def buffered(cells: Iterable[Cell]) -> Pattern:
    """buf(S) = On_S |> Off_{S (+) M}."""
    S = frozenset(cells)
    return Pattern.on(S).over(Pattern.off(dilate(S)))


def components(cells: Iterable[Cell], m: Iterable[Cell] = M) -> list[frozenset[Cell]]:
    """Connected components of a cell set, adjacency c ~ d iff d - c in m."""
    m = tuple(d for d in m if d != (0, 0))
    left = set(cells)
    out = []
    while left:
        stack = [left.pop()]
        comp = set(stack)
        while stack:
            c = stack.pop()
            for d in m:
                n = add(c, d)
                if n in left:
                    left.remove(n)
                    comp.add(n)
                    stack.append(n)
        out.append(frozenset(comp))
    return out
