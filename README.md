# gol-autopoiesis

Code only. Python package `gol_autopoiesis`:

- `core.py`: cells, `Pattern`, `Config` (finite support, Off background), dilation, `buffered`, `components`
- `gol.py`: GoL local rule, `step`, `evolve`, `step_pattern`, `window`
- `draw.py`: plotting (`plot`, `row`)

Colab: paste `colab/setup_cell.py` as the first cell (needs secret `GH_TOKEN`).

Tests: `python -m pytest tests`
