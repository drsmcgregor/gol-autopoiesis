"""Drawing patterns and configurations.

Visual conventions (from the original notebooks):
  black = On, white = Off, mottled grey = unassigned,
  red dot = origin, green square = marked cell.
"""
from __future__ import annotations

import io
from typing import Iterable, Mapping, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np

from .core import OFF, Cell, Config, Pattern

Bounds = Tuple[int, int, int, int]  # xmin, xmax, ymin, ymax (inclusive)

_rng = np.random.default_rng(0)


def _bounds(cells: Iterable[Cell], pad: int = 1, min_size: int = 5) -> Bounds:
    cells = list(cells) or [(0, 0)]
    xs, ys = [c[0] for c in cells], [c[1] for c in cells]
    x0, x1, y0, y1 = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    if x1 - x0 + 1 < min_size:
        extra = min_size - (x1 - x0 + 1)
        x0 -= extra // 2
        x1 += extra - extra // 2
    if y1 - y0 + 1 < min_size:
        extra = min_size - (y1 - y0 + 1)
        y0 -= extra // 2
        y1 += extra - extra // 2
    return (x0, x1, y0, y1)


def plot(
    ax,
    obj,
    bounds: Optional[Bounds] = None,
    origin: bool = True,
    mark: Sequence[Cell] = (),
    title: Optional[str] = None,
    labels: bool = True,
    mark_style: str = "square",
    frame: bool = False,
):
    """Draw a Pattern, Config, or set of cells (cells drawn grey) on `ax`."""
    if isinstance(obj, Config):
        assigned = None  # everything assigned
        on = obj.support()
        base = on
    elif isinstance(obj, Pattern):
        assigned = obj
        on = obj.support()
        base = obj.domain()
    else:  # a set of cells
        assigned = {c: None for c in obj}
        on = frozenset()
        base = frozenset(obj)
    if bounds is None:
        bounds = _bounds(list(base) + ([(0, 0)] if origin else []) + list(mark),
                         pad=1 if assigned is None else 0, min_size=5 if assigned is None else 3)
    x0, x1, y0, y1 = bounds
    w, h = x1 - x0 + 1, y1 - y0 + 1

    res = 12
    tex = 0.85 + 0.06 * _rng.standard_normal((h * res, w * res))
    ax.imshow(np.clip(tex, 0, 1), cmap="gray", vmin=0, vmax=1, origin="lower",
              extent=(x0, x1 + 1, y0, y1 + 1), interpolation="bilinear")

    rgba = np.zeros((h, w, 4))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = (x, y)
            if assigned is None:
                col = (0, 0, 0, 1) if c in on else (1, 1, 1, 1)
            elif c in assigned:
                v = assigned[c]
                col = (0.55, 0.55, 0.55, 1) if v is None else ((0, 0, 0, 1) if v != OFF else (1, 1, 1, 1))
            else:
                continue
            rgba[y - y0, x - x0] = col
    ax.imshow(rgba, origin="lower", extent=(x0, x1 + 1, y0, y1 + 1), interpolation="nearest")

    for c in mark:
        if mark_style == "outline":
            ax.add_patch(plt.Rectangle((c[0] + 0.08, c[1] + 0.08), 0.84, 0.84, fill=False,
                                       ec="#1a9850", lw=2.2, zorder=5))
        else:
            ax.add_patch(plt.Rectangle((c[0] + 0.2, c[1] + 0.2), 0.6, 0.6, color="green", alpha=0.7))
    if origin and x0 <= 0 <= x1 and y0 <= 0 <= y1:
        ax.plot(0.5, 0.5, "o", color="red", markersize=4)

    ax.set_xticks(np.arange(x0, x1 + 2), minor=True)
    ax.set_yticks(np.arange(y0, y1 + 2), minor=True)
    ax.grid(which="minor", color="dimgray", linewidth=1)
    if labels:
        ax.set_xticks(np.arange(x0, x1 + 1) + 0.5)
        ax.set_xticklabels(range(x0, x1 + 1), fontsize=6)
        ax.set_yticks(np.arange(y0, y1 + 1) + 0.5)
        ax.set_yticklabels(range(y0, y1 + 1), fontsize=6)
    else:
        ax.set_xticks([])
        ax.set_yticks([])
    ax.tick_params(which="both", length=0)
    for sp in ax.spines.values():
        sp.set_visible(frame)
        sp.set_color("dimgray")
    ax.set_xlim(x0, x1 + 1)
    ax.set_ylim(y0, y1 + 1)
    ax.set_aspect("equal")
    if title:
        ax.set_title(title, fontsize=8)
    return ax


def row(objs: Sequence, size: float = 1.6, common_bounds: bool = False, titles=None, **kw):
    """Plot objects side by side. Returns the (closed) figure: shown if it is a
    cell's last expression, otherwise use display(fig) or fig.savefig(...)."""
    n = len(objs)
    fig, axs = plt.subplots(1, n, figsize=(size * n, size), squeeze=False)
    bounds = kw.pop("bounds", None)
    if common_bounds and bounds is None:
        cells = []
        for o in objs:
            cells += list(o.support() if isinstance(o, Config) else (o.domain() if isinstance(o, Pattern) else o))
        bounds = _bounds(cells + [(0, 0)])
    for i, (ax, o) in enumerate(zip(axs[0], objs)):
        plot(ax, o, bounds=bounds, title=None if titles is None else titles[i], **kw)
    fig.tight_layout()
    # Closed so notebooks show it once (via the returned object), not twice.
    plt.close(fig)
    return fig


def png(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return buf.getvalue()


def census_figure(
    x: Config,
    ncols: Optional[int] = None,
    tile: float = 0.5,
    gap: float = 0.16,
    config_size: float = 1.8,
    bounds: Optional[Bounds] = None,
):
    """Configuration, an arrow, and its patch census (one tile per copy,
    centre cell marked) inside a border. Returns the (closed) figure."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    from .patches import census

    tiles = census(x)
    n = len(tiles)
    if ncols is None:
        ncols = max(1, int(np.ceil(np.sqrt(n * 1.6))))
    nrows = int(np.ceil(n / ncols))

    pad, arrow_w = 0.25, 0.9
    box_w = ncols * tile + (ncols - 1) * gap + 2 * pad
    box_h = nrows * tile + (nrows - 1) * gap + 2 * pad
    H = max(config_size, box_h) + 0.2
    W = config_size + arrow_w + box_w + 0.2
    fig = plt.figure(figsize=(W, H))

    def rect(left, bottom, w, h):  # inches -> figure fraction
        return [left / W, bottom / H, w / W, h / H]

    cy = (H - config_size) / 2
    axc = fig.add_axes(rect(0.1, cy, config_size, config_size))
    plot(axc, x, bounds=bounds, origin=False, labels=False)

    bx0, by0 = 0.1 + config_size + arrow_w, (H - box_h) / 2
    fig.patches.append(FancyArrowPatch(
        ((0.1 + config_size + 0.12) / W, H / 2 / H), ((bx0 - 0.12) / W, H / 2 / H),
        transform=fig.transFigure, arrowstyle="-|>", mutation_scale=14, lw=1.4, color="black"))
    fig.patches.append(FancyBboxPatch(
        (bx0 / W, by0 / H), box_w / W, box_h / H, transform=fig.transFigure,
        boxstyle="round,pad=0,rounding_size=0.015", fill=False, lw=1.2, ec="black"))

    for i, p in enumerate(tiles):
        r, k = divmod(i, ncols)
        left = bx0 + pad + k * (tile + gap)
        bottom = by0 + box_h - pad - tile - r * (tile + gap)
        ax = fig.add_axes(rect(left, bottom, tile, tile))
        plot(ax, p, bounds=(-1, 1, -1, 1), origin=False, mark=[(0, 0)], labels=False,
             mark_style="outline", frame=True)
        ax.grid(which="minor", color="dimgray", linewidth=0.6)

    plt.close(fig)
    return fig
