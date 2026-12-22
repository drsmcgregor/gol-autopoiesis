from gol_autopoiesis import Config, gol, shapes
from gol_autopoiesis.patches import census_counter


def test_matches_old_notebook_coordinates():
    assert shapes.GLIDER.support() == {(-1, -1), (0, -1), (1, -1), (1, 0), (0, 1)}
    assert shapes.BLOCK.support() == {(0, 0), (0, 1), (1, 0), (1, 1)}
    assert shapes.TUB.support() == {(0, 1), (1, 0), (-1, 0), (0, -1)}
    lwss = {(x, 0) for x in range(4)} | {(0, 1), (0, 2), (1, 3), (4, 1)}
    assert shapes.LWSS.support() == lwss


def test_dynamics():
    assert gol.step(shapes.BLOCK) == shapes.BLOCK
    assert gol.step(shapes.BLINKER_H) == shapes.BLINKER_V
    assert gol.evolve(shapes.GLIDER, 4)[-1] == shapes.GLIDER.shift((1, -1))
    assert gol.evolve(shapes.FIGURE_8, 8)[-1] == shapes.FIGURE_8


def test_census_twins():
    a, b = shapes.CENSUS_TWIN_A, shapes.CENSUS_TWIN_B
    assert a != b and census_counter(a) == census_counter(b)


def test_still_twins():
    a, b = shapes.STILL_TWIN_A, shapes.STILL_TWIN_B
    assert gol.step(a) == a and gol.step(b) == b
    assert a != b and census_counter(a) == census_counter(b)
