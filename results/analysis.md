# OptiMap Phase I – Search Analysis

## Theoretical properties

| Algorithm | Complete | Optimal | Time | Space |
|---|---|---|---|---|
| BFS | Yes (finite graph) | Yes, if all step costs equal | O(V+E) graph implementation | O(V) |
| DFS | Yes on finite graph with visited set | No | O(V+E) | O(V) |
| UCS | Yes, if step costs have a positive lower bound | Yes, for nonnegative costs | O((V+E) log E) with heap | O(V+E) |
| IDS | Yes on finite graph | Yes for equal step costs; not weighted cost | O(b^d) tree-search bound | O(bd) tree-search bound |

## Experimental results

| Algorithm | Found | Cost (min) | Generated | Expanded | Max frontier | Time (s) |
|---|---:|---:|---:|---:|---:|---:|
| BFS | True | 63.8434 | 5000 | 4999 | 51 | 0.002660 |
| DFS | True | 1052.0864 | 5000 | 2524 | 2476 | 0.015418 |
| UCS | True | 47.7948 | 6157 | 4999 | 91 | 0.007271 |
| IDS | True | 63.8434 | 7813404 | 7637186 | 147 | 8.419043 |

## Interpretation

- BFS minimizes the number of edges in an unweighted interpretation; it does not generally minimize travel time when road costs differ.
- DFS returns a route according to traversal order and does not guarantee minimum depth or minimum travel time.
- UCS is the appropriate optimal uninformed method for minimizing the positive travel-time edge costs.
- IDS repeats depth-limited searches and targets the shallowest goal; it is not optimal for unequal travel-time costs.
- Runtime and frontier measurements depend on the selected start/goal pair, neighbor order, implementation, and machine. Do not generalize from one run.
