
# OptiMap – Minimax Bonus: Adversarial Traffic Route Planning

## 1. Objective and scope

The original OptiMap problem is a single-agent weighted shortest-path problem. Its state is a city location, actions move along adjacent roads, and each road has a fixed travel-time cost. Minimax is not directly required to solve that original formulation because there is no competing agent.

For the bonus extension, OptiMap is modeled as a deterministic, alternating, two-player, zero-sum game. MAX is the route planner and MIN is an adversarial traffic controller. This is a proposed modeling extension; it is not a change to the original Phase I graph or its stored road costs.

## 2. Game formulation

### Players
- **MAX (route planner):** chooses the next adjacent location.
- **MIN (traffic adversary):** chooses a traffic condition for the selected road.

### State
A game state contains:
- `current_node`: current location ID;
- `route`: ordered locations already visited;
- `accumulated_cost`: traffic-adjusted cost of the searched route prefix;
- `disruptions_remaining`: remaining adversarial disruption points;
- `traffic_plan`: traffic action selected for each searched road.

### MAX actions
MAX may select any adjacent location that has not already appeared in the route. Restricting moves to unvisited locations prevents cycles and guarantees a finite route prefix.

### MIN actions and disruption budget
After MAX chooses a road, MIN selects one of the following traffic conditions:

| Traffic condition | Cost multiplier | Disruption points |
|---|---:|---:|
| Normal | 1.0 | 0 |
| Moderate | 1.5 | 1 |
| Heavy | 2.0 | 2 |

The initial disruption budget is 2 points. An action is legal only if its point cost does not exceed the remaining budget. The budget is reduced after the traffic action. Thus, MIN cannot apply heavy traffic to every road without limit.

### Transition and step cost
For an original road cost `c(u,v)` and selected multiplier `m`, the adjusted edge cost is:

`adjusted_cost(u,v) = c(u,v) * m`

The accumulated cost is updated by adding this adjusted edge cost.

### Terminal condition
A state is terminal when the current location equals the destination. Cycles are prevented by the unvisited-neighbor rule. A state with no unvisited neighbor and not at the goal is a dead end.

## 3. Utility and objective

The game is a cost-minimization problem. Utility is defined as:

`U(s) = - estimated_total_travel_time(s)`

MAX maximizes utility, which is equivalent to minimizing estimated travel time. MIN minimizes utility, which is equivalent to maximizing travel time.

## 4. Depth limit and leaf evaluation

The real road graph contains 5,000 locations. Searching every possible simple route to the destination is computationally infeasible. Therefore, the game tree is depth-limited. Depth counts completed road decisions (one MAX road selection followed by one MIN traffic selection).

When the depth limit is reached before the destination, the implementation finds a shortest remaining path to the goal using the original, normal-traffic road costs, while avoiding locations already in the current route. The leaf's estimated total cost is:

`accumulated_adversarial_prefix_cost + normal_traffic_shortest_suffix_cost`

This makes each returned result a complete, connected route. The searched prefix reflects adversarial traffic choices; the suffix is a normal-traffic completion estimate. Consequently, the reported value is a depth-limited estimated worst-case cost, not a guarantee of the full-horizon worst-case cost.

## 5. Minimax

At MAX nodes, the algorithm chooses the child with the largest utility. At MIN nodes, it chooses the child with the smallest utility. The implementation returns the principal variation, selected traffic plan, utility, estimated cost, and search counters.

Pseudocode:

```text
MINIMAX(state, depth):
    if goal(state):
        return -accumulated_cost
    if depth == 0:
        return -estimated_completed_route_cost(state)

    if MAX turn:
        value = -infinity
        for each legal next road:
            value = max(value, MIN_TURN(state, road, depth))
        return value

MIN_TURN(state, road, depth):
    value = +infinity
    for each affordable traffic condition:
        next_state = apply traffic condition
        value = min(value, MINIMAX(next_state, depth - 1))
    return value
```

## 6. Alpha-Beta pruning

Alpha-Beta pruning adds two bounds:
- `alpha`: best utility MAX can guarantee so far;
- `beta`: best utility MIN can guarantee so far.

A branch is pruned when `beta <= alpha`, because further exploration cannot change the final decision. Alpha-Beta returns the same utility and selected decision as Minimax for the same game tree, depth, action ordering, and evaluation function, while potentially expanding fewer nodes.

## 7. Complexity

Let:
- `b` be the maximum number of legal road choices for MAX;
- `t` be the maximum number of legal traffic choices for MIN;
- `d` be the number of road decisions searched.

The worst-case Minimax time complexity is `O((b*t)^d)` and recursion space is `O(d)` excluding captured visualization data. Alpha-Beta has the same worst-case asymptotic complexity, but with favorable move ordering it can examine substantially fewer nodes (classically approaching `O((b*t)^(d/2))` in ideal ordering). Actual performance depends on the graph, budget, depth, and ordering.

## 8. Experimental protocol

Use the same graph, start, goal, depth limit, and disruption budget for Minimax and Alpha-Beta. Record:
- selected route;
- estimated worst-case cost;
- utility;
- generated and expanded game-tree nodes;
- pruned branches;
- maximum pending sibling actions (reported as a DFS branching-width proxy, not as a priority-queue frontier);
- maximum recursion depth;
- running time.

The implementation includes a small deterministic graph test for readable game-tree visualization and can also run against the full OptiMap dataset.

### Sample full-dataset execution

The following is the actual output from one run on the supplied 5,000-location / 9,850-road dataset, using `N0001` to `N5000`, depth 4, and disruption budget 2:

| Measurement | Minimax | Alpha-Beta |
|---|---:|---:|
| Found a complete route | Yes | Yes |
| Estimated adversarial cost (min) | 48.2313 | 48.2313 |
| Nominal cost of returned route (min) | 47.7948 | 47.7948 |
| Route length (locations) | 149 | 149 |
| Nodes generated | 805 | 399 |
| Nodes expanded | 445 | 268 |
| Pruned branches | 0 | 42 |
| One-run execution time (s) | 0.2010 | 0.1973 |

Alpha-Beta preserved the same selected route and utility while generating 406 fewer nodes and expanding 177 fewer nodes in this run. Its wall-clock time was slightly higher in this single run, illustrating that pruning fewer nodes does not guarantee lower measured time for every small search; timing overhead and runtime variability matter.

The selected adversarial prefix applied heavy traffic to `N0102 -> N0202`; other searched edges received normal traffic. The remaining route after the depth-4 horizon was completed using normal-traffic shortest-path costs. The generated JSON and CSV contain the run's full route and traffic plan. Wall-clock timings vary by machine and execution conditions.

## 9. Correctness checks

The tests verify:
1. Minimax and Alpha-Beta return the same selected route and utility on the same game tree.
2. Returned routes use existing graph edges and connect start to goal.
3. The disruption budget cannot be exceeded.
4. Start-equals-goal is handled.
5. A zero-depth search completes the route using the normal-traffic shortest suffix.
6. Alpha-Beta exposes its pruning counter and optional game-tree trace.

## 10. Limitations and assumptions

- Traffic multipliers are hypothetical simulation assumptions, not measured live traffic.
- MIN is an adversary in the model, not a real traffic prediction system.
- The finite disruption budget models limited traffic incidents.
- The depth limit is necessary for tractability on the 5,000-location graph.
- The suffix after the horizon uses normal-traffic shortest-path costs, so the result is an estimated bounded-horizon outcome.
- The Minimax result is not directly comparable to UCS/A* path cost because Minimax evaluates a two-player adversarial scenario with traffic-adjusted costs.

## 11. Conclusion

The bonus extension converts the original single-agent route-planning problem into a finite adversarial decision problem. MAX selects roads, MIN allocates limited traffic disruptions, and negative estimated travel time is used as utility. Minimax computes the optimal decision for the bounded game tree, while Alpha-Beta pruning preserves the decision and can reduce explored nodes. The experiment demonstrates when adversarial search can be applied to route planning under explicitly modeled competing conditions.
