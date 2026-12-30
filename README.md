# gol-autopoiesis

Code only. Python package `gol_autopoiesis`:

- `core.py`: cells, `Pattern`, `Config` (finite support, Off background), dilation, `buffered`, `components`
- `gol.py`: GoL local rule, `step`, `evolve`, `step_pattern`, `window`
- `dependency.py`: dependency graphs from any choice of facts, labels and parent relation; pieces
- `clusters.py`: clusters and cluster graphs
- `draw.py`: plotting (`plot`, `row`, `cluster_figure`, `cluster_census_figure`, `cluster_graph_figure`)

Colab: paste `colab/setup_cell.py` as the first cell (needs secret `GH_TOKEN`).

Tests: `python -m pytest tests`
