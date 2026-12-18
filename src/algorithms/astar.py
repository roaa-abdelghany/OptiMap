"""A* search for the OptiMap weighted road graph.

The heuristic is injected as a callable h(node), so A* can reuse the
Euclidean and Landmark heuristics implemented by the heuristics team member.
"""
import heapq
import math
import time
from itertools import count

from src.core.result_schema import make_result


def _reconstruct_path(parent, goal):
    path = []
    current = goal
    while current is not None:
        path.append(current)
        current = parent[current]
    path.reverse()
    return path


def search(graph, start, goal, heuristic, heuristic_name="Custom"):
    """Run A*.

    Args:
        graph: graph[node][neighbor] = positive travel time in minutes.
        start: starting location ID.
        goal: destination location ID.
        heuristic: callable that accepts a node ID and returns h(node, goal)
                   in minutes. It must be admissible for an optimality guarantee.
        heuristic_name: label stored in the result.

    Returns the common OptiMap result fields plus exploration_order,
    explored_nodes, frontier_nodes, and heuristic_name.
    """
    if start not in graph:
        raise ValueError(f"Unknown start location: {start}")
    if goal not in graph:
        raise ValueError(f"Unknown goal location: {goal}")
    if not callable(heuristic):
        raise TypeError("heuristic must be a callable: heuristic(node)")

    def h(node):
        value = float(heuristic(node))
        if not math.isfinite(value) or value < 0:
            raise ValueError(
                f"Heuristic must return a finite nonnegative value; "
                f"h({node})={value}"
            )
        return value

    goal_h = h(goal)
    if not math.isclose(goal_h, 0.0, rel_tol=1e-9, abs_tol=1e-9):
        raise ValueError(
            f"Heuristic must be zero at the goal; h({goal})={goal_h}"
        )

    started = time.perf_counter()
    serial = count()

    start_h = h(start)
    frontier = [(start_h, start_h, next(serial), 0.0, start)]
    best_g = {start: 0.0}
    parent = {start: None}

    nodes_generated = 1
    nodes_expanded = 0
    max_frontier_size = 1
    exploration_order = []
    explored_set = set()

    while frontier:
        _, _, _, current_g, current = heapq.heappop(frontier)

        # Ignore an older heap entry if a better path to this node was found.
        if current_g != best_g.get(current):
            continue

        exploration_order.append(current)
        explored_set.add(current)

        if current == goal:
            path = _reconstruct_path(parent, goal)
            valid_frontier = {
                entry[4]
                for entry in frontier
                if entry[3] == best_g.get(entry[4])
            }

            result = make_result(
                algorithm=f"A* ({heuristic_name})",
                found=True,
                path=path,
                path_cost=current_g,
                nodes_generated=nodes_generated,
                nodes_expanded=nodes_expanded,
                max_frontier_size=max_frontier_size,
                running_time=time.perf_counter() - started,
            )
            result["heuristic_name"] = heuristic_name
            result["exploration_order"] = exploration_order
            result["explored_nodes"] = list(explored_set)
            result["frontier_nodes"] = sorted(valid_frontier)
            return result

        nodes_expanded += 1

        for neighbor, road_cost in graph.get(current, {}).items():
            step_cost = float(road_cost)
            if not math.isfinite(step_cost) or step_cost <= 0:
                raise ValueError(
                    f"Road cost must be finite and positive: "
                    f"{current} -> {neighbor} = {step_cost}"
                )

            new_g = current_g + step_cost

            # Reopen a node whenever a cheaper path is discovered.
            if new_g < best_g.get(neighbor, math.inf):
                best_g[neighbor] = new_g
                parent[neighbor] = current
                neighbor_h = h(neighbor)
                heapq.heappush(
                    frontier,
                    (
                        new_g + neighbor_h,
                        neighbor_h,
                        next(serial),
                        new_g,
                        neighbor,
                    ),
                )
                nodes_generated += 1

        max_frontier_size = max(max_frontier_size, len(frontier))

    result = make_result(
        algorithm=f"A* ({heuristic_name})",
        found=False,
        path=[],
        path_cost=float("inf"),
        nodes_generated=nodes_generated,
        nodes_expanded=nodes_expanded,
        max_frontier_size=max_frontier_size,
        running_time=time.perf_counter() - started,
    )
    result["heuristic_name"] = heuristic_name
    result["exploration_order"] = exploration_order
    result["explored_nodes"] = list(explored_set)
    result["frontier_nodes"] = []
    return result
