# OptiMap – Phase I Report

> **Submission note:** Add the official course details, team members, instructor/TA, and any required cover-page information before submission. Experimental timings below are from one run in the current execution environment and should be regenerated on the team's final machine.

## 1. Introduction

OptiMap is an AI-based city route-planning system. It models a road network as a weighted undirected graph and compares four uninformed search algorithms: Breadth-First Search (BFS), Depth-First Search (DFS), Uniform Cost Search (UCS), and Iterative Deepening Search (IDS).

## 2. Problem formulation

The complete state-space model is documented in [problem_modeling.md](problem_modeling.md).

| Element | OptiMap definition |
|---|---|
| State | One city location/intersection |
| State space | 5,000 unique locations |
| Initial state | N0001 (default; configurable) |
| Goal state | N5000 (default; configurable) |
| Actions | Move to a directly connected neighboring location |
| Transition | Move to the selected adjacent location |
| Step cost | Road travel time in minutes |
| Objective | Find a route; UCS minimizes total travel time |

## 3. Dataset and graph

The application uses `dataset/locations.json` and `dataset/roads.json`. CSV copies are included for inspection.

| Dataset property | Validated value |
|---|---:|
| Locations / states | 5000 |
| Undirected roads | 9850 |
| Directed adjacency entries | 19700 |
| Reachable locations | 5000 |
| Minimum road cost (minutes) | 0.2000 |
| Maximum road cost (minutes) | 0.8676 |

The graph is stored as an adjacency dictionary where `graph[u][v]` is the travel time from location `u` to adjacent location `v`. Each undirected road is inserted in both directions.

## 4. Uninformed search algorithms

### 4.1 BFS

BFS uses a FIFO queue and visits locations in increasing number of edges from the start. It finds a minimum-edge route on an unweighted interpretation, but does not generally minimize travel time when road costs differ.

### 4.2 DFS

DFS uses a LIFO stack and explores one branch deeply before backtracking. It returns a route according to the neighbor traversal order and does not guarantee a minimum-edge or minimum-cost route.

### 4.3 UCS

UCS uses a priority queue ordered by cumulative travel-time cost. It tracks the best known cost to each location and updates parent links when a cheaper route is found. With positive edge costs, it returns a minimum-total-travel-time route.

### 4.4 IDS

IDS repeatedly runs depth-limited depth-first search with increasing depth limits. The implementation uses depth-aware graph pruning to avoid repeatedly exploring a location at an equal or greater depth within the same iteration. It records total generated and expanded counts across all iterations. It finds a shallowest route in number of edges, not necessarily the minimum travel-time route.

## 5. Experimental setup

- Dataset: the validated 5,000-location, 9,850-road OptiMap graph.
- Start: `N0001`.
- Goal: `N5000`.
- Edge cost: `travel_time_min`.
- All algorithms were run against the same graph and start/goal pair.
- Each returned result was checked for required fields, valid route endpoints, valid road transitions, and consistency between reported and recomputed path cost.

## 6. Experimental results

| Algorithm | Found | Path cost (min) | Path edges | Generated | Expanded | Max frontier | Runtime (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| BFS | True | 63.8434 | 148 | 5000 | 4999 | 51 | 0.002687 |
| DFS | True | 1052.0864 | 2524 | 5000 | 2524 | 2476 | 0.002462 |
| UCS | True | 47.7948 | 148 | 6157 | 4999 | 91 | 0.008835 |
| IDS | True | 63.8434 | 148 | 7813404 | 7637186 | 147 | 8.346250 |

The measurements above are one observed run. Runtime is machine- and load-dependent. IDS counts work across all depth iterations, so its generated and expanded totals are cumulative.

## 7. Discussion

- BFS and IDS returned routes with 148 edges in this experiment. Their path cost was not the minimum weighted travel-time cost.
- DFS returned a substantially longer route in this run. This illustrates that DFS route quality depends on traversal order.
- UCS returned the lowest observed travel-time cost in this run. This is consistent with its optimality guarantee for positive road costs.
- IDS required repeated depth-limited iterations, so its cumulative generated and expanded counts were much larger than the other algorithms in this experiment.
- The observed runtime ranking is specific to this run and should not be treated as a universal ranking.

## 8. Visualization and outputs

The program creates one static map per algorithm. Locations, roads, explored locations, start, goal, and final route are represented with separate visual styles. An animated GIF can optionally be generated for a selected algorithm using its recorded exploration order.

Generated artifacts are saved under `results/`:
- `bfs_map.png`, `dfs_map.png`, `ucs_map.png`, `ids_map.png`
- `algorithm_results.csv`
- `results.json`
- `comparison.csv` and `summary.json`
- `analysis.md` and `theoretical_comparison.csv`
- comparison charts under `results/charts/`

## 9. Theoretical comparison

| Algorithm | Complete (finite graph) | Optimality |
|---|---|---|
| BFS | Yes | Minimum number of edges; minimum cost only if step costs are equal |
| DFS | Yes with visited/discovery tracking on this finite graph | No |
| UCS | Yes when step costs have a positive lower bound | Minimum total path cost |
| IDS | Yes on this finite graph | Shallowest solution; minimum cost only if step costs are equal |

Complexity depends on the graph-search implementation and the conventional tree-search parameters. BFS and DFS with adjacency lists and visited/discovery tracking operate in `O(V + E)` time and `O(V)` auxiliary space, excluding the graph itself. Heap-based UCS has `O((V + E) log E)` time and `O(V + E)` space under the implementation's lazy duplicate-entry approach. Classical IDS tree-search bounds are `O(b^d)` time and `O(bd)` space; graph pruning and the repeated-iteration counters affect observed work on this dataset.

## 10. Conclusion

The experiment demonstrates that the best algorithm depends on the optimization objective. BFS and IDS target shallow solutions, DFS follows traversal order, and UCS is the appropriate uninformed algorithm when the goal is to minimize total travel time. The shared dataset and common start/goal pair provide a consistent basis for comparing their behavior.

## 11. References

Add the course lecture notes, textbook, and any external sources actually used by the team. Do not list sources that were not consulted.
