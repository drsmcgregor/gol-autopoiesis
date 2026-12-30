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


def _census_entries(x, order="lex", duplicates="copies"):
    """[(patch, count)] for drawing. duplicates="copies": one entry per copy
    (count None); "count": one entry per distinct patch with its multiplicity."""
    from .patches import census, word

    ps = census(x, order=order)
    if duplicates == "copies":
        return [(p, None) for p in ps]
    if duplicates != "count":
        raise ValueError(duplicates)
    out, seen = [], {}
    for p in ps:
        k = p.key()
        if k in seen:
            out[seen[k]][1] += 1
        else:
            seen[k] = len(out)
            out.append([p, 1])
    return [(p, n) for p, n in out]


def _tile(fig, rect, p, count=None, count_size=7):
    ax = fig.add_axes(rect)
    plot(ax, p, bounds=(-1, 1, -1, 1), origin=False, mark=[(0, 0)], labels=False,
         mark_style="outline", frame=True)
    ax.grid(which="minor", color="dimgray", linewidth=0.6)
    if count is not None:
        ax.text(0.5, 1.04, f"{count}", transform=ax.transAxes, ha="center", va="bottom",
                fontsize=count_size)
    return ax


def _box(fig, W, H, x0, y0, w, h, lw=1.2):
    from matplotlib.patches import FancyBboxPatch
    fig.patches.append(FancyBboxPatch(
        (x0 / W, y0 / H), w / W, h / H, transform=fig.transFigure,
        boxstyle="round,pad=0,rounding_size=0.015", fill=False, lw=lw, ec="black"))


def _arrow(fig, W, H, a, b, style="-|>", ls="-", lw=1.4, scale=14):
    from matplotlib.patches import FancyArrowPatch
    fig.patches.append(FancyArrowPatch(
        (a[0] / W, a[1] / H), (b[0] / W, b[1] / H), transform=fig.transFigure,
        arrowstyle=style, mutation_scale=scale, lw=lw, color="black", linestyle=ls))


def _common_bounds(xs, pad=1, min_size=5):
    cells = set()
    for x in xs:
        cells |= x.support()
    return _bounds(cells, pad=pad, min_size=min_size)


def census_figure(
    xs,
    ncols: Optional[int] = None,
    tile: float = 0.5,
    gap: float = 0.16,
    cell: float = 0.25,
    bounds: Optional[Bounds] = None,
    order: str = "lex",
    duplicates: str = "copies",
):
    """One or more configurations, each with an arrow to their patch census
    (one tile per copy, centre cell marked) inside a border. Several
    configurations must share a census; all are drawn at the same scale.
    duplicates="count" draws each distinct patch once with its multiplicity
    above it. Tiles are in lexicographic order by default (order="position" for
    spatial order). Returns the (closed) figure."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    from .patches import census, census_counter

    if isinstance(xs, Config):
        xs = [xs]
    xs = list(xs)
    c0 = census_counter(xs[0])
    if any(census_counter(x) != c0 for x in xs[1:]):
        raise ValueError("configurations do not share a patch census")

    entries = _census_entries(xs[0], order=order, duplicates=duplicates)
    n = len(entries)
    if ncols is None:
        ncols = max(1, int(np.ceil(np.sqrt(n * 1.6))))
    nrows = int(np.ceil(n / ncols))
    if duplicates == "count":
        gap = max(gap, 0.22)

    # Config panels: one cell = `cell` inches, common bounds so scales match.
    if bounds is None:
        bs = [_bounds(x.support(), pad=1, min_size=5) for x in xs]
        wmax = max(b[1] - b[0] + 1 for b in bs)
        hmax = max(b[3] - b[2] + 1 for b in bs)
        panel_bounds = []
        for b in bs:  # grow each to the common size, centred
            dw, dh = wmax - (b[1] - b[0] + 1), hmax - (b[3] - b[2] + 1)
            panel_bounds.append((b[0] - dw // 2, b[1] + dw - dw // 2,
                                 b[2] - dh // 2, b[3] + dh - dh // 2))
    else:
        panel_bounds = [bounds] * len(xs)
        wmax, hmax = bounds[1] - bounds[0] + 1, bounds[3] - bounds[2] + 1
    pw, ph = wmax * cell, hmax * cell
    vgap = 0.5

    pad, arrow_w, margin = 0.25, 1.1, 0.1
    box_w = ncols * tile + (ncols - 1) * gap + 2 * pad
    box_h = nrows * tile + (nrows - 1) * gap + 2 * pad
    left_h = len(xs) * ph + (len(xs) - 1) * vgap
    H = max(left_h, box_h) + 2 * margin
    W = pw + arrow_w + box_w + 2 * margin
    fig = plt.figure(figsize=(W, H))

    def rect(left, bottom, w, h):  # inches -> figure fraction
        return [left / W, bottom / H, w / W, h / H]

    bx0, by0 = margin + pw + arrow_w, (H - box_h) / 2
    top = (H + left_h) / 2
    for i, (x, b) in enumerate(zip(xs, panel_bounds)):
        bottom = top - (i + 1) * ph - i * vgap
        ax = fig.add_axes(rect(margin, bottom, pw, ph))
        plot(ax, x, bounds=b, origin=False, labels=False)
        y_mid = bottom + ph / 2
        # arrows aim at the box edge; with several sources they converge
        y_end = H / 2 + (y_mid - H / 2) * 0.35
        fig.patches.append(FancyArrowPatch(
            ((margin + pw + 0.12) / W, y_mid / H), ((bx0 - 0.1) / W, y_end / H),
            transform=fig.transFigure, arrowstyle="-|>", mutation_scale=14, lw=1.4,
            color="black"))

    fig.patches.append(FancyBboxPatch(
        (bx0 / W, by0 / H), box_w / W, box_h / H, transform=fig.transFigure,
        boxstyle="round,pad=0,rounding_size=0.015", fill=False, lw=1.2, ec="black"))

    for i, (p, cnt) in enumerate(entries):
        r, k = divmod(i, ncols)
        left = bx0 + pad + k * (tile + gap)
        bottom = by0 + box_h - pad - tile - r * (tile + gap)
        _tile(fig, rect(left, bottom, tile, tile), p, cnt)

    plt.close(fig)
    return fig


def coarse_graining_figure(
    x: Config,
    steps: int,
    shown: int = 1,
    duplicates: str = "count",
    cell: float = 0.16,
    tile: float = 0.34,
    hgap: float = 0.6,
    vgap: float = 0.65,
    macro_arrows: bool = True,
    macro_style: str = "--",
):
    """Top row: x, tau(x), ..., tau^steps(x) linked by arrows. Bottom row: their
    patch censuses in compact form (first `shown` tiles in lexicographic order,
    then an ellipsis), with an arrow down from each configuration. Census
    boxes are linked by arrows too if `macro_arrows` (line style
    `macro_style`). Returns the (closed) figure."""
    from . import gol

    xs = gol.evolve(x, steps)
    b = _common_bounds(xs)
    pw, ph = (b[1] - b[0] + 1) * cell, (b[3] - b[2] + 1) * cell
    pad, tgap, ell_w = 0.1, 0.1, 0.32
    count_h = 0.16 if duplicates == "count" else 0.0
    box_w = 2 * pad + shown * tile + (shown - 1) * tgap + ell_w
    box_h = 2 * pad + tile + count_h
    col_w = max(pw, box_w)
    margin = 0.1
    n = len(xs)
    W = 2 * margin + n * col_w + (n - 1) * hgap
    H = 2 * margin + ph + vgap + box_h
    fig = plt.figure(figsize=(W, H))

    def rect(left, bottom, w, h):
        return [left / W, bottom / H, w / W, h / H]

    top_y = H - margin - ph
    box_y = margin
    for i, xi in enumerate(xs):
        cx = margin + i * (col_w + hgap) + col_w / 2
        ax = fig.add_axes(rect(cx - pw / 2, top_y, pw, ph))
        plot(ax, xi, bounds=b, origin=False, labels=False)
        for sp in ax.spines.values():
            sp.set_visible(True)
            sp.set_color("dimgray")

        bx = cx - box_w / 2
        _box(fig, W, H, bx, box_y, box_w, box_h, lw=1.0)
        all_entries = _census_entries(xi, duplicates=duplicates)
        entries = all_entries[:shown]
        for k, (p, cnt) in enumerate(entries):
            _tile(fig, rect(bx + pad + k * (tile + tgap), box_y + pad, tile, tile), p, cnt,
                  count_size=6)
        if len(all_entries) > shown:  # ellipsis only when something is hidden
            fig.text((bx + pad + shown * (tile + tgap) + (ell_w - tgap) / 2) / W,
                     (box_y + pad + tile / 2) / H, "\u2026", ha="center", va="center",
                     fontsize=11)

        _arrow(fig, W, H, (cx, top_y - 0.06), (cx, box_y + box_h + 0.06), lw=1.1, scale=10)
        if i + 1 < n:
            nx = cx + col_w + hgap
            _arrow(fig, W, H, (cx + pw / 2 + 0.08, top_y + ph / 2),
                   (nx - pw / 2 - 0.08, top_y + ph / 2), lw=1.1, scale=10)
            if macro_arrows:
                _arrow(fig, W, H, (cx + box_w / 2 + 0.08, box_y + box_h / 2),
                       (nx - box_w / 2 - 0.08, box_y + box_h / 2), lw=1.1, scale=10,
                       ls=macro_style)

    plt.close(fig)
    return fig


def _captions(captions, n, widths, cell, size):
    """Check there are n captions, wrap each to its width (in cells) and return
    (texts, heights in cells). Text with $ or a line break is not wrapped."""
    import textwrap

    if captions is None:
        return [None] * n, [0.0] * n
    if isinstance(captions, str):
        captions = [captions]
    captions = list(captions)
    if len(captions) != n:
        raise ValueError(f"expected {n} caption(s), one per subfigure; got {len(captions)}")
    texts, heights = [], []
    for c, w in zip(captions, widths):
        if c and "$" not in c and "\n" not in c:
            c = "\n".join(textwrap.wrap(c, max(8, int(w * cell * 72 / (0.5 * size)))))
        texts.append(c)
        heights.append((c.count("\n") + 1) * size * 1.35 / 72 / cell + 0.8 if c else 0.0)
    return texts, heights


CLUSTER_BOX_COLOUR = "#EEEEEE"  # background of individual cluster boxes


def cluster_graph_figure(xs: Sequence[Config], cell: float = 0.13, hgap: float = 0.4,
                         vgap: float = 0.25, configs: bool = True, reach: int = 2,
                         links: bool = True, census_boxes: bool = False,
                         captions: Optional[Sequence[Optional[str]]] = None,
                         caption_size: float = 18):
    """Cluster graph of a trajectory, time running left to right. Each node is
    drawn as its cluster's shape in a box. census_boxes=True adds an outer box
    around the clusters at each time step; links=False omits the edges. Neither
    changes the layout, so the figures can be compared. With `configs`, the configurations are drawn
    above their columns, linked by arrows. Census boxes are linked by arrows
    only when links=False. `captions` gives one caption per subfigure (None to
    skip one), top first: configurations, then graph or censuses. Vertical order of nodes follows position in the grid,
    for legibility only. Returns the (closed) figure."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    from .clusters import cluster_graph, shape

    g = cluster_graph(xs, reach=reach)
    cols = [sorted((F for F in g.facts if F.time == t),
                   key=lambda F: -sum(c[1] for c in F.cells) / len(F.cells)) for t in range(len(xs))]
    size = {F: tuple(max(c[i] for c in shape(F)) + 1 for i in (0, 1)) for F in g.facts}
    pad, outer = 0.6, 0.8  # cluster box and census box margins, in cells
    hg, vg = hgap / cell, vgap / cell
    b = _common_bounds(xs)
    cw, ch = b[1] - b[0] + 1, b[3] - b[2] + 1
    colw = [max([size[F][0] + 2 * (pad + outer) for F in col] + ([cw] if configs else []) + [1]) for col in cols]
    colh = [sum(size[F][1] + 2 * pad for F in col) + vg * max(len(col) - 1, 0) for col in cols]
    gh, W = max(colh + [1]) + 2 * outer, sum(colw) + hg * (len(xs) - 1)
    caps, cap_h = _captions(captions, 2 if configs else 1, [W, W], cell, caption_size)
    H = gh + (ch + 2 * vg + cap_h[0] if configs else 0)
    m = 0.5
    fig = plt.figure(figsize=((W + 2 * m) * cell, (H + cap_h[-1] + 2 * m) * cell))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-m, W + m)
    ax.set_ylim(-m - cap_h[-1], H + m)
    ax.axis("off")

    def cells(S, x0, y0):
        for x, y in S:
            ax.add_patch(plt.Rectangle((x0 + x, y0 + y), 1, 1, fc="black", ec="dimgray", lw=0.5))

    def border(x0, y0, w, h, fc="white"):
        ax.add_patch(FancyBboxPatch((x0, y0), w, h, fc=fc, ec="black", lw=1,
                                    boxstyle="round,pad=0,rounding_size=0.5"))

    def arrow(a, b, y):  # one step of a trajectory
        ax.add_patch(FancyArrowPatch((a + 0.3, y), (b - 0.3, y), arrowstyle="-|>", mutation_scale=11,
                                     lw=1.4, color="black", shrinkA=0, shrinkB=0))

    def caption(text, y):
        if text:
            ax.text(W / 2, y - 0.8, text, ha="center", va="top", fontsize=caption_size)

    caption(caps[-1], 0)
    if configs:
        caption(caps[0], H - ch)
    box, left = {}, 0.0
    config_end = census_end = None  # right edges in the previous column
    for t, col in enumerate(cols):
        cx = left + colw[t] / 2
        if configs:
            x0, y0 = cx - cw / 2, H - ch
            ax.add_patch(plt.Rectangle((x0, y0), cw, ch, fc="white", ec="dimgray", lw=0.8))
            cells(((x - b[0], y - b[2]) for x, y in xs[t].support()), x0, y0)
            if t:
                arrow(config_end, x0, y0 + ch / 2)
            config_end = x0 + cw
        top = (gh + colh[t]) / 2
        if census_boxes:
            w = max([size[F][0] + 2 * pad for F in col] + [1]) + 2 * outer
            h = max(colh[t], 1) + 2 * outer
            border(cx - w / 2, (gh - h) / 2, w, h)
            if t and not links:
                arrow(census_end, cx - w / 2, gh / 2)
            census_end = cx + w / 2
        for F in col:
            w, h = size[F][0] + 2 * pad, size[F][1] + 2 * pad
            box[F] = (cx - w / 2, cx + w / 2, top - h / 2)
            border(cx - w / 2, top - h, w, h, CLUSTER_BOX_COLOUR)
            cells(shape(F), cx - w / 2 + pad, top - h + pad)
            top -= h + vg
        left += colw[t] + hg
    for F, G in g.edges if links else ():
        ax.add_patch(FancyArrowPatch((box[F][1] + 0.2, box[F][2]), (box[G][0] - 0.2, box[G][2]),
                                     arrowstyle="-|>", mutation_scale=9, lw=1, color="black",
                                     shrinkA=0, shrinkB=0))
    plt.close(fig)
    return fig


def cluster_census_figure(xs: Sequence[Config], **kw):
    """The cluster census at each step of a trajectory: the shapes present, with
    multiplicity, each in a box, with an outer box around each census and arrows from
    each census to the next, but no links between clusters. Order within a box means nothing.
    Takes the same options as `cluster_graph_figure`. Returns the (closed) figure."""
    return cluster_graph_figure(xs, links=False, **{"census_boxes": True, **kw})


# Okabe-Ito colours (distinguishable with colour-blindness); reused if there are more clusters.
CLUSTER_COLOURS = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000")


def cluster_figure(x: Config, colour: bool = True, cell: float = 0.2,
                   bounds: Optional[Bounds] = None, ncols: Optional[int] = None,
                   captions: Optional[Sequence[Optional[str]]] = None, caption_size: float = 10):
    """A configuration beside its cluster census: each cluster in a
    box, and an outer box around them all. With `colour`,
    each cluster has the same colour on both sides. `captions` gives one caption
    per subfigure (None to skip one), left first. Returns the (closed) figure."""
    from .clusters import clusters, shape

    cs = clusters(x)
    cols = {F: CLUSTER_COLOURS[i % len(CLUSTER_COLOURS)] if colour else "black"
            for i, F in enumerate(cs)}
    b = bounds or _bounds(x.support(), pad=1, min_size=5)
    cw, ch = b[1] - b[0] + 1, b[3] - b[2] + 1
    size = {F: tuple(max(c[i] for c in shape(F)) + 1 for i in (0, 1)) for F in cs}
    ncols = ncols or max(1, int(np.ceil(np.sqrt(len(cs)))))
    pad = 0.6  # cluster box margin, in cells
    gap = 0.8 + 2 * pad
    rows = [cs[i:i + ncols] for i in range(0, len(cs), ncols)]
    colw = [max(size[r[k]][0] for r in rows if k < len(r)) for k in range(min(ncols, len(cs)))]
    rowh = [max(size[F][1] for F in r) for r in rows]
    bw = max(sum(colw) + gap * (len(colw) + 1), 3)
    bh = max(sum(rowh) + gap * (len(rows) + 1), 3)
    between, m = 3, 0.5
    W, H = cw + between + bw, max(ch, bh)
    caps, cap_h = _captions(captions, 2, [cw + between / 2, bw + between / 2], cell, caption_size)
    below = max(cap_h)
    fig = plt.figure(figsize=((W + 2 * m) * cell, (H + below + 2 * m) * cell))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-m, W + m)
    ax.set_ylim(-m - below, H + m)
    ax.axis("off")

    def draw_cells(S, x0, y0, col):
        for i, j in S:
            ax.add_patch(plt.Rectangle((x0 + i, y0 + j), 1, 1, fc=col, ec="dimgray", lw=0.6))

    y0 = (H - ch) / 2
    draw_cells(((i, j) for i in range(cw) for j in range(ch)), 0, y0, "white")
    for F in cs:
        draw_cells(((i - b[0], j - b[2]) for i, j in F.cells
                    if b[0] <= i <= b[1] and b[2] <= j <= b[3]), 0, y0, cols[F])
    from matplotlib.patches import FancyBboxPatch
    left = cw + between
    for text, x_mid in zip(caps, (cw / 2, left + bw / 2)):
        if text:
            ax.text(x_mid, -0.8, text, ha="center", va="top", fontsize=caption_size)
    ax.add_patch(FancyBboxPatch((left, (H - bh) / 2), bw, bh, fc="white", ec="black", lw=1.2,
                                boxstyle="round,pad=0,rounding_size=0.5"))
    top = (H + bh) / 2 - gap
    for r, h in zip(rows, rowh):
        l = left + gap
        for F, w in zip(r, colw):
            sx, sy = l + (w - size[F][0]) / 2, top - (h + size[F][1]) / 2
            ax.add_patch(FancyBboxPatch((sx - pad, sy - pad), size[F][0] + 2 * pad, size[F][1] + 2 * pad,
                                        fc=CLUSTER_BOX_COLOUR, ec="black", lw=1,
                                        boxstyle="round,pad=0,rounding_size=0.5"))
            draw_cells(shape(F), sx, sy, cols[F])
            l += w + gap
        top -= h + gap
    plt.close(fig)
    return fig
