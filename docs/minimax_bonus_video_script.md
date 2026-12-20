
# Member 5 – Minimax Bonus Video Segment (about 35–45 seconds)

"OptiMap originally solves a single-agent shortest-path problem, so Minimax is not directly applicable without an adversarial model. For the bonus, I extended the model into an adversarial traffic game.

MAX is the route planner and chooses the next connected road. MIN is a traffic adversary and chooses normal, moderate, or heavy traffic. Moderate traffic consumes one disruption point and heavy traffic consumes two, from a limited budget of two points. The utility is negative estimated travel time, so MAX maximizes utility while MIN minimizes it.

I implemented depth-limited Minimax and Alpha-Beta pruning. At the search horizon, the remaining route is completed using a normal-traffic shortest-path suffix, so the output remains a complete valid route.

On our supplied dataset with depth four and budget two, both algorithms returned the same route and estimated cost of 48.2313 minutes. Alpha-Beta expanded 314 nodes compared with 445 for Minimax and pruned 48 branches. This demonstrates that Alpha-Beta preserves the decision while reducing explored game-tree work in this experiment."
