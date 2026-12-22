from gol_autopoiesis import Config, M, Pattern, buffered, components, dilate
from gol_autopoiesis import gol

GLIDER = {(-1, -1), (0, -1), (1, -1), (1, 0), (0, 1)}  # BufWedge^R_0 support
BLOCK = {(0, 0), (0, 1), (1, 0), (1, 1)}
BLINKER = {(-1, 0), (0, 0), (1, 0)}


def test_glider_period_4_shift():
    x = Config(GLIDER)
    assert gol.evolve(x, 4)[-1] == x.shift((1, -1))


def test_block_still_blinker_period_2():
    assert gol.step(Config(BLOCK)) == Config(BLOCK)
    b = Config(BLINKER)
    assert gol.step(b) != b and gol.step(gol.step(b)) == b


def test_buffered_and_dilation():
    p = buffered(BLOCK)
    assert p.support() == frozenset(BLOCK)
    assert len(p.domain()) == 16
    assert dilate({(0, 0)}) == M


def test_step_pattern_agrees_with_step():
    p = buffered(GLIDER).over(Pattern.off(dilate(dilate(GLIDER))))
    q = gol.step_pattern(p)
    y = gol.step(Config.of(p))
    assert all(y[c] == a for c, a in q.items())


def test_contains_overlay_components():
    x = Config.of(buffered(BLOCK))
    assert x.contains(buffered(BLOCK))
    assert not x.overlay({(2, 2): 1}).contains(buffered(BLOCK))
    assert len(components(BLOCK | {(5, 5)})) == 2
