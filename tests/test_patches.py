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
