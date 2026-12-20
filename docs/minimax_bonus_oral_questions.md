
# Member 5 – Minimax Bonus: Lab Discussion Preparation

## 1. Why did you use Minimax?

The original route-planning model is single-agent, so Minimax is not naturally needed. For the bonus, I extended it into a two-player adversarial traffic game. MAX chooses roads and MIN chooses traffic severity under a limited disruption budget.

## 2. Who are MAX and MIN?

- MAX is the route planner. It wants to minimize estimated travel time.
- MIN is the traffic adversary. It wants to increase estimated travel time by allocating traffic disruptions.

## 3. Why is utility negative travel time?

The route objective is to minimize cost, but standard Minimax is written as MAX maximizing utility and MIN minimizing utility. Defining `U = -estimated_total_travel_time` converts the minimization objective into a maximization utility for MAX.

## 4. What is in a game state?

The current location, visited route, accumulated traffic-adjusted cost, remaining disruption points, and the traffic decisions already made.

## 5. What are the legal actions?

MAX chooses an adjacent location not already in the current route. MIN chooses a traffic condition affordable under the remaining disruption budget.

## 6. Why have a disruption budget?

Without a budget, MIN could select heavy traffic on every edge, making the adversary unrealistically powerful and the decision less interesting. The budget constrains the number/severity of disruptions.

## 7. Why does moderate traffic cost one point and heavy cost two?

These are explicit simulation assumptions that create different levels of disruption. They are not measured traffic facts. The report labels them as assumptions.

## 8. Why is the search depth limited?

The real graph has 5,000 locations. The number of possible route sequences grows exponentially with depth. A finite horizon makes the adversarial search computationally manageable.

## 9. What happens at the depth limit?

The algorithm completes the route using a shortest normal-traffic suffix from the current location to the goal, avoiding locations already visited. The leaf value includes the adversarial prefix cost plus this normal-traffic suffix cost.

## 10. Is the returned value a guaranteed full-route worst-case cost?

No. It is a depth-limited estimated worst-case cost. The searched prefix includes adversarial traffic; the suffix beyond the horizon assumes normal traffic. This limitation is stated explicitly in the report.

## 11. What is Alpha-Beta pruning?

It is an optimization of Minimax that uses alpha and beta bounds to stop exploring branches that cannot affect the final decision.

## 12. Does Alpha-Beta change the answer?

No. With the same game tree, depth, evaluation function, and action order, Alpha-Beta returns the same Minimax decision and utility. It can expand fewer nodes.

## 13. What do alpha and beta mean?

- Alpha is the best value MAX can guarantee so far.
- Beta is the best value MIN can guarantee so far.
- Prune when `beta <= alpha`.

## 14. What is the time complexity?

If MAX has at most `b` road choices, MIN has at most `t` traffic choices, and the search has `d` road decisions, worst-case Minimax time is `O((b*t)^d)`. Alpha-Beta has the same worst case, but favorable ordering can reduce the explored tree.

## 15. Why is Minimax not compared directly with UCS/A*?

UCS and A* solve the original single-agent shortest-path problem with fixed edge costs. Minimax solves the extended adversarial game with traffic-adjusted costs and a depth-limited evaluation. Their objectives and assumptions differ, so the bonus algorithms are reported separately.

## 16. What did your experiment show?

On the supplied dataset at depth 4 and disruption budget 2, Minimax and Alpha-Beta returned the same route and estimated cost of 48.2313 minutes. Alpha-Beta expanded 268 nodes compared with 445 for Minimax and pruned 42 branches in that run.
