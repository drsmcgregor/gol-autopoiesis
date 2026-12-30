"""Dependency graphs of labelled facts.

A choice of facts, a label function and a parent relation give a graph:
nodes are the facts that hold, edges F -> F' where F is a parent of F'.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, FrozenSet, Hashable, Iterable, List, Tuple


@dataclass(frozen=True)
class DependencyGraph:
    facts: Tuple[Hashable, ...]
    labels: Dict[Hashable, Hashable]
    edges: FrozenSet[Tuple[Hashable, Hashable]]

    def parents(self, f) -> List[Hashable]:
        return [g for g in self.facts if (g, f) in self.edges]

    def children(self, f) -> List[Hashable]:
        return [g for g in self.facts if (f, g) in self.edges]

    def pieces(self) -> List["DependencyGraph"]:
        """Connected components, ignoring edge direction."""
        nbrs = {f: set() for f in self.facts}
        for a, b in self.edges:
            nbrs[a].add(b)
            nbrs[b].add(a)
        seen, out = set(), []
        for f in self.facts:
            if f in seen:
                continue
            comp, stack = {f}, [f]
            while stack:
                for g in nbrs[stack.pop()] - comp:
                    comp.add(g)
                    stack.append(g)
            seen |= comp
            out.append(DependencyGraph(
                tuple(g for g in self.facts if g in comp),
                {g: self.labels[g] for g in self.facts if g in comp},
                frozenset(e for e in self.edges if e[0] in comp)))
        return out


def dependency_graph(facts: Iterable[Hashable], label: Callable,
                     is_parent: Callable[[Hashable, Hashable], bool]) -> DependencyGraph:
    """Graph on `facts` (those that hold in one trajectory)."""
    facts = tuple(facts)
    return DependencyGraph(facts, {f: label(f) for f in facts},
                           frozenset((a, b) for a in facts for b in facts if is_parent(a, b)))
