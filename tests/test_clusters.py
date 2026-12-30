from gol_autopoiesis import Config, draw, gol, shapes
from gol_autopoiesis.clusters import cluster_graph, clusters

PAIR = shapes.from_ascii("""
#..#
####
....
####
#..#
""")


def blocks(gap):
    return Config(shapes.BLOCK.support() | shapes.BLOCK.shift((2 + gap, 0)).support())


def test_glider_is_a_chain():
    g = cluster_graph(gol.evolve(shapes.GLIDER, 8))
    assert len(g.facts) == 9 and len(g.edges) == 8 and len(g.pieces()) == 1
    assert all(len(g.children(F)) <= 1 for F in g.facts)
    assert g.labels[g.facts[0]] == g.labels[g.facts[4]]  # position hidden


def test_two_cluster_still_life_is_one_piece():
    assert gol.step(PAIR) == PAIR and len(clusters(PAIR)) == 2
    assert all(gol.step(Config(F.cells)) != Config(F.cells) for F in clusters(PAIR))
    g = cluster_graph(gol.evolve(PAIR, 3))
    assert len(g.pieces()) == 1 and len(g.edges) == 12


def test_blocks_by_gap():
    for gap, n in ((1, 1), (2, 2)):
        xs = gol.evolve(blocks(gap), 3)
        assert xs[0] == xs[-1]
        assert len(cluster_graph(xs).pieces()) == n


def test_empty_and_figure():
    assert cluster_graph([Config()]).facts == ()
    draw.cluster_graph_figure([Config(), Config()])
    draw.cluster_graph_figure(gol.evolve(blocks(1), 2))


def test_glider_block_collision():
    xs = gol.evolve(shapes.GLIDER_AND_BLOCKS, 12)
    assert [len(clusters(x)) for x in xs] == [3, 3, 3, 3, 2, 3, 3, 4, 2, 4, 3, 2, 2]
    assert xs[11] == xs[12]
    end = cluster_graph(xs[11:])
    assert all(v == shapes.BLOCK.support() for v in end.labels.values())
    # the extra block has no effect on the rest, and is a separate piece
    extra = shapes.BLOCK.shift((0, 5)).support()
    rest = gol.evolve(Config(xs[0].support() - extra), 12)
    assert all(x.support() == extra | y.support() and not extra & y.support() for x, y in zip(xs, rest))
    pieces = cluster_graph(xs).pieces()
    assert len(pieces) == 2
    assert any(all(F.cells == extra for F in p.facts) for p in pieces)
    draw.cluster_census_figure(xs)
    draw.cluster_graph_figure(xs, census_boxes=True)
    for y in (xs[0], Config()):
        draw.cluster_figure(y)


def test_captions_one_per_subfigure():
    import pytest
    xs = gol.evolve(shapes.GLIDER_AND_BLOCKS, 3)
    draw.cluster_figure(xs[0], captions=["left", None])
    draw.cluster_census_figure(xs, captions=["$x_t$", "a long caption " * 20])
    draw.cluster_graph_figure(xs, configs=False, captions="only one")
    with pytest.raises(ValueError):
        draw.cluster_graph_figure(xs, captions=["one"])
