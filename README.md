# OptiMap – Phase I

OptiMap models a city road network as a weighted, undirected graph and compares four uninformed search algorithms: BFS, DFS, Uniform Cost Search (UCS), and Iterative Deepening Search (IDS).

## Dataset

- 5,000 unique locations.
- 9,850 two-way roads.
- 19,700 directed adjacency entries after graph construction.
- Each location has `x_km` and `y_km` coordinates.
- Each road has a positive `travel_time_min` cost.
- JSON files are used by the application; CSV copies are included for inspection.

## Requirements

Python 3.9 or newer is recommended.

```bash
pip install -r requirements.txt
```

## Run the complete Phase I workflow

From the project root:

```bash
python validate_foundation.py
python main.py
```

The application validates the dataset, runs all four algorithms with the configured start and goal, validates every returned solution, saves route maps, exports measurements, and generates comparison charts and analysis files.

The default start and goal are configured in `src/core/config.py`. They can be overridden:

```bash
python main.py --start N0001 --goal N5000
```

To additionally create a GIF animation for one algorithm:

```bash
python main.py --animate BFS
python main.py --animate DFS
python main.py --animate UCS
python main.py --animate IDS
```

## Output files

The `results/` directory is generated when the project runs and contains:

- `algorithm_results.csv`: the six required measurements for each algorithm, plus the algorithm name and path.
- `results.json`: complete machine-readable algorithm results.
- `comparison.csv`: experimental comparison table.
- `summary.json`: concise experiment summary.
- `analysis.md`: theoretical and experimental discussion.
- `theoretical_comparison.csv`: completeness, optimality, time and space properties.
- `dataset_validation.json`: dataset validation counts and cost range.
- `bfs_map.png`, `dfs_map.png`, `ucs_map.png`, `ids_map.png`: final route visualizations.
- `charts/`: comparison charts for runtime, path cost, generated nodes, expanded nodes, and maximum frontier size.
- `<algorithm>_animation.gif`: created only when `--animate` is selected.

## Algorithm and result contract

Each algorithm implements:

```python
search(graph, start, goal)
```

The graph format is:

```python
graph[location_id][neighbor_id] = travel_time_min
```

Every algorithm returns the common fields defined in `src/core/result_schema.py`:

- `algorithm`
- `found`
- `path`
- `path_cost`
- `nodes_generated`
- `nodes_expanded`
- `max_frontier_size`
- `running_time`

BFS, DFS, UCS and IDS also return `exploration_order` for visualization. IDS reports the number of depth iterations in `iterations`.

## Measurement conventions

- Generated: number of states inserted/generated according to each algorithm's duplicate policy. IDS totals generated states over all depth iterations.
- Expanded: number of states whose successors are examined. IDS totals expansions over all depth iterations.
- Maximum frontier: largest number of pending frontier entries in a single search iteration. For IDS, this is the maximum over its iterations.
- Running time: elapsed wall-clock time measured with `time.perf_counter()` inside each algorithm.

These measurements should be interpreted with the algorithm's data structure and duplicate policy in mind.

## Important interpretation

- BFS finds a route with the minimum number of edges in an unweighted interpretation; it does not generally minimize travel time when road costs differ.
- DFS returns a route determined by traversal order and does not guarantee a minimum-cost route.
- UCS is optimal for the positive travel-time edge costs used by this project.
- IDS finds a shallowest route in number of edges; it does not generally minimize weighted travel time.
- A single start-goal experiment is an observed comparison, not a universal ranking of algorithms.

## Project structure

```text
OptiMap/
├── dataset/
│   ├── locations.json
│   ├── roads.json
│   ├── locations.csv
│   └── roads.csv
├── docs/
├── results/
├── src/
│   ├── algorithms/
│   │   ├── bfs.py
│   │   ├── dfs.py
│   │   ├── ucs.py
│   │   └── ids.py
│   ├── core/
│   ├── evaluation/
│   ├── problem/
│   └── visualization/
├── main.py
├── validate_foundation.py
├── requirements.txt
└── README.md
```

Ready-made search implementations are not used. The four search algorithms are implemented in the project source code.
