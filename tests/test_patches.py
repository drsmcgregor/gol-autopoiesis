from gol_autopoiesis import Config, M, dilate
from gol_autopoiesis.patches import census, census_counter

BLOCK = {(0, 0), (0, 1), (1, 0), (1, 1)}
GLIDER = {(-1, -1), (0, -1), (1, -1), (1, 0), (0, 1)}


def test_census_size_is_dilated_support():
    for S in (BLOCK, GLIDER):
        assert len(census(Config(S))) == len(dilate(S))


def test_census_patches_nonempty_and_on_M():
    for p in census(Config(GLIDER)):
        assert p.domain() == M and p.support()


def test_census_translation_invariant():
    x = Config(GLIDER)
    assert census_counter(x) == census_counter(x.shift((7, -3)))


def test_census_figure_rejects_different_censuses():
    import matplotlib
    matplotlib.use("Agg")
    import pytest
    from gol_autopoiesis import draw, shapes
    draw.census_figure([shapes.CENSUS_TWIN_A, shapes.CENSUS_TWIN_B])
    with pytest.raises(ValueError):
        draw.census_figure([shapes.GLIDER, shapes.BLOCK])


def test_lex_order_groups_duplicates():
    from gol_autopoiesis import shapes
    from gol_autopoiesis.patches import word
    ws = [word(p) for p in census(shapes.CENSUS_TWIN_A)]
    assert ws == sorted(ws)
    assert census(shapes.CENSUS_TWIN_A) == census(shapes.CENSUS_TWIN_B)


def test_coarse_graining_figure_runs():
    import matplotlib
    matplotlib.use("Agg")
    from gol_autopoiesis import draw, shapes
    draw.coarse_graining_figure(shapes.GLIDER, 4)
    draw.coarse_graining_figure(shapes.BLINKER_H, 2, shown=2, duplicates="copies")
    draw.census_figure(shapes.GLIDER, duplicates="count")


def test_figures_handle_empty_census():
    import matplotlib
    matplotlib.use("Agg")
    from gol_autopoiesis import draw, shapes
    draw.coarse_graining_figure(shapes.CENSUS_TWIN_B, 5)  # dies out at step 4
    draw.census_figure(Config())
