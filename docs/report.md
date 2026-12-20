# OptiMap – Phase I and Phase II Final Technical Report

> Team: OptiMap team (five members; see `docs/contribution_statement.md`). Start: `N0001`; goal: `N5000`. Results are taken from the generated files in `results/`.

## 1. Problem and dataset

OptiMap models route planning as a positive-weight undirected graph. A state is a location ID; an action traverses an adjacent road; the step cost is `travel_time_min`; the objective for cost-based algorithms is minimum total travel time. The supplied dataset contains 5,000 locations and 9,850 two-way roads (19,700 directed adjacency entries). Validation confirmed all 5,000 locations are reachable and all road costs are positive (observed range 0.2–0.8676 minutes).

Default start: `N0001`; goal: `N5000`.

## 2. Phase I algorithms

BFS and IDS find shallow routes by edge count, not necessarily minimum travel time. DFS is traversal-order dependent and is not optimal. UCS is the cost-optimal baseline for positive road weights.

## 3. Phase II heuristic search

Greedy Best-First and A* are run with two heuristics:

- **Euclidean lower bound:** straight-line coordinate distance multiplied by the minimum observed road travel-time-per-kilometre ratio. By the triangle inequality and the global minimum edge ratio, this is a conservative travel-time lower bound, assuming the supplied coordinates are in a consistent Euclidean kilometre coordinate system.
- **Landmark/ALT lower bound:** maximum absolute difference between shortest-path distances from a landmark to the current node and to the goal. This obeys the triangle inequality in the weighted graph. The configured goal landmark yields an exact distance-to-go estimate for this fixed graph.

A* results are checked against UCS on the configured start-goal instance. This empirical check supports the tested instance; the theoretical guarantee depends on the stated heuristic assumptions. Greedy is not guaranteed to return an optimal route.

## 4. Local-search algorithms

Hill Climbing repeatedly samples valid route-neighbors and accepts an improving neighbor. Simulated Annealing may accept a worse neighbor with probability `exp(-delta/T)` and cools the temperature geometrically. Genetic Algorithm evolves a population of valid routes using tournament selection, crossover, mutation, and elitism.

Hill Climbing and Simulated Annealing were evaluated over 10 seeds (1–10). GA was evaluated over 10 seeds (42–51), population 40, 100 generations, crossover 0.8, mutation 0.2, elitism 2, tournament size 3.

| Algorithm | Best cost (min) | Average cost (min) | Worst cost (min) | Average runtime (s) |
|---|---:|---:|---:|---:|
| Hill Climbing | 48.4349 | 48.9485 | 49.4728 | 0.0652 |
| Simulated Annealing | 48.1786 | 48.4337 | 48.7386 | 2.6611 |
| Genetic Algorithm | 47.8665 | 48.0397 | 48.2178 | 3.9695 |

These are stochastic observed results, not optimality proofs. Use the generated CSV, JSON and convergence plots for the complete run-level evidence.

## 5. Integrated deterministic comparison

The table uses the integrated configured run. Runtime is environment-dependent. BFS/IDS costs are not directly comparable as weighted-optimal results; UCS is the reference for weighted shortest-path cost.

| Algorithm/configuration | Found | Path cost (min) | Nodes generated | Nodes expanded | Max frontier | Runtime (s) |
|---|---:|---:|---:|---:|---:|
| BFS | Yes | 63.8434 | 5,000 | 4,999 | 51 | 0.003925 |
| DFS | Yes | 1,052.0864 | 5,000 | 2,524 | 2,476 | 0.004789 |
| UCS | Yes | 47.7948 | 6,157 | 4,999 | 91 | 0.010833 |
| IDS | Yes | 63.8434 | 7,813,404 | 7,637,186 | 147 | 22.311353 |
| Greedy Euclidean | Yes | 62.0217 | 392 | 148 | 244 | 0.144436 |
| Greedy Landmark | Yes | 51.2709 | 441 | 148 | 293 | 0.001459 |
| A* Euclidean | Yes | 47.7948 | 6,525 | 4,998 | 147 | 0.018889 |
| A* Landmark | Yes | 47.7948 | 384 | 148 | 236 | 0.001462 |

A* correctness tests passed and both A* variants returned the UCS optimal cost on this instance. Landmark A* expanded substantially fewer nodes in this run. Greedy found routes quickly but with higher cost than UCS. The Phase II heuristic-search output file `results/astar/astar_results.csv` contains the full A* measurements, including runtime. The combined summary chart is `results/charts/phase2_all_algorithms_path_cost.png`.

## 6. Minimax bonus (additional; not a replacement for required algorithms)

The bonus models alternating MAX (route planner) and MIN (traffic adversary) decisions. The traffic adversary is constrained by a disruption budget; the search is bounded to the configured depth and uses a normal-traffic shortest-path suffix after the adversarial horizon. Therefore the reported value is a bounded-model estimated worst-case cost, not a real-time traffic forecast or an unrestricted worst-case guarantee.

| Algorithm | Estimated cost (min) | Nodes generated | Nodes expanded | Pruned |
|---|---:|---:|---:|---:|
| Minimax | 48.2313 | 805 | 445 | 0 |
| Alpha-Beta | 48.2313 | 399 | 268 | 42 |

Both methods returned the same decision/value; Alpha-Beta examined fewer nodes by pruning branches.

## 7. Full comparison and metric availability

The assignment describes nine algorithm families: BFS, DFS, UCS, IDS, Greedy Best-First, A*, Hill Climbing, Simulated Annealing, and Genetic Algorithm. Greedy and A* are each evaluated with two heuristic configurations, so the detailed experiment tables contain separate rows for those configurations. The deterministic measurements are in `results/comparison.csv` and `results/astar/astar_results.csv`; stochastic best/average/worst measurements are in their run summaries.

**Memory usage was not instrumented by the submitted implementation.** Therefore no numeric memory values are claimed. The comparison uses maximum frontier size as the available search-space/memory proxy for deterministic algorithms, and explicitly treats it as a proxy rather than measured RAM. For local-search methods, population size and algorithm-specific storage are described in the implementation; peak process memory was not measured. Theoretical completeness and optimality are summarized below.

| Algorithm | Complete? | Optimal? | Memory / space note |
|---|---|---|---|
| BFS | Yes (finite graph) | Minimum edges, not minimum weighted cost | O(V) frontier/visited in graph search |
| DFS | Yes with visited set on this finite graph | No | O(V) visited/stack in graph search |
| UCS | Yes for positive costs | Yes | O(V) frontier/ best-cost storage |
| IDS | Yes for finite branching | Minimum depth; weighted optimal only for equal step costs | O(bd) search stack, with repeated work |
| Greedy Best-First | Yes on finite graph with duplicate control | No | O(V) frontier/visited worst case |
| A* | Yes under standard conditions | Yes with admissible heuristic (and appropriate graph-search handling) | O(V) worst-case frontier/closed storage |
| Hill Climbing | Not guaranteed | No | Depends on current and sampled neighbors |
| Simulated Annealing | Not guaranteed in finite practical schedule | No practical guarantee | Depends on current candidate and schedule |
| Genetic Algorithm | Not guaranteed | No | O(population × route representation) |

## 8. Changes since Phase I

The underlying problem remains the same static, positive-weight, undirected city graph with the same dataset and endpoint IDs. Phase II adds heuristic estimates and local-search/adversarial evaluation; it does not change the standard graph model. The Minimax bonus introduces a separate bounded adversarial traffic model with an explicit disruption budget and depth, as described in Section 6. No claim is made that this bonus changes the base road dataset.

## 9. Limitations and reproducibility

- The graph and road costs are static; real-time traffic, closures, and time-dependent travel are not modeled in the standard route-planning algorithms.
- Greedy, Hill Climbing, Simulated Annealing and GA do not guarantee a globally optimal route.
- Runtime and memory depend on the machine and Python environment. Report memory only if measured consistently; do not invent memory figures.
- Minimax is a bounded adversarial bonus model with explicit depth and disruption-budget assumptions.
- Reproduce the results using the commands in `README.md`. Do not edit CSV/JSON results manually.

## 10. Conclusion

UCS establishes the weighted shortest-path reference for the configured problem. A* with the landmark heuristic achieved the same cost with fewer expansions in the measured run. The stochastic algorithms produced competitive routes across 10 seeds, with GA obtaining the lowest best observed cost in these experiments. Minimax and Alpha-Beta demonstrate an additional adversarial traffic-planning model and the efficiency benefit of pruning.


## 11. Team and deliverables

The five-member roster and assigned primary technical contributions are documented in `docs/contribution_statement.md`. Before submission, the team must record/attach the 3-minute demo video; the video is not generated by the code. The final archive includes the Python source, dataset, README, tests, reports, and generated experiment evidence.
