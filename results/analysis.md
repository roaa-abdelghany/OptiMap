# OptiMap Phase II – Search Analysis

## Theoretical properties

| Algorithm | Complete | Optimal | Time | Space |
|---|---|---|---|---|
| BFS | Yes (finite graph) | Yes, if all step costs equal | O(V+E) | O(V) |
| DFS | Yes on finite graph with visited set | No | O(V+E) | O(V) |
| UCS | Yes, with positive step costs | Yes, for nonnegative costs | O((V+E) log V) with heap | O(V+E) |
| IDS | Yes on finite graph | Only for equal step costs | O(b^d) tree-search bound | O(bd) tree-search bound |
| Greedy Euclidean | Yes on finite graph with duplicate-state handling | No | O((V+E) log V), excluding heuristic calculation | O(V+E) |
| Greedy Landmark | Yes on finite graph with duplicate-state handling | No | O((V+E) log V), excluding preprocessing | O(V+E) plus landmark distances |

## Experimental results

| Algorithm | Found | Cost (min) | Gap vs UCS (%) | Generated | Expanded | Max frontier | Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| BFS | True | 63.8434 | 33.58% | 5000 | 4999 | 51 | 0.003573 |
| DFS | True | 1052.0864 | 2101.26% | 5000 | 2524 | 2476 | 0.005933 |
| UCS | True | 47.7948 | 0.00% | 6157 | 4999 | 91 | 0.007856 |
| IDS | True | 63.8434 | 33.58% | 7813404 | 7637186 | 147 | 10.558621 |
| Greedy Euclidean | True | 62.0217 | 29.77% | 392 | 148 | 244 | 0.113775 |
| Greedy Landmark | True | 51.2709 | 7.27% | 441 | 148 | 293 | 0.000707 |

## Experimental analysis

- UCS produced the lowest-cost reference route at 47.7948 minutes.
- Greedy Euclidean found a route costing 62.0217 minutes and expanded 148 nodes.
  Its route cost was 29.77% above the UCS reference cost.
- Greedy Landmark found a route costing 51.2709 minutes and expanded 148 nodes.
  Its route cost was 7.27% above the UCS reference cost.

## Interpretation

- BFS minimizes the number of edges, not weighted travel time.
- DFS depends on traversal order and does not guarantee an optimal route.
- UCS is optimal for the positive travel-time costs in this graph.
- IDS targets the shallowest goal and is not optimal for unequal edge costs.
- Greedy Best-First Search prioritizes heuristic estimates. It can expand fewer nodes but does not guarantee minimum travel-time cost.
- The Euclidean heuristic uses geographic-coordinate distance as guidance, while the landmark heuristic uses precomputed shortest-path distances to landmarks.
- Landmark preprocessing is performed before the Greedy Landmark search timer, so its reported search runtime excludes preprocessing cost.
- Runtime and frontier measurements depend on the selected start/goal pair, neighbor order, implementation, and machine.
- These results describe one experiment and should not be generalized to every route.
