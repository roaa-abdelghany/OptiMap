import heapq
import time
from itertools import count

from src.core.result_schema import make_result


def search(graph, start, goal):
    if start not in graph:
        raise ValueError(f"Unknown start location: {start}")
    if goal not in graph:
        raise ValueError(f"Unknown goal location: {goal}")

    start_time = time.perf_counter()
    serial = count()
    frontier = [(0.0, next(serial), start)]
    best_cost = {start: 0.0}
    parent = {start: None}
    nodes_generated = 1
    nodes_expanded = 0
    max_frontier_size = 1
    exploration_order = []

    while frontier:
        current_cost, _, current = heapq.heappop(frontier)

        if current_cost != best_cost.get(current):
            continue

        exploration_order.append(current)

        if current == goal:
            path = []
            node = goal
            while node is not None:
                path.append(node)
                node = parent[node]
            path.reverse()

            result = make_result(
                algorithm="UCS",
                found=True,
                path=path,
                path_cost=current_cost,
                nodes_generated=nodes_generated,
                nodes_expanded=nodes_expanded,
                max_frontier_size=max_frontier_size,
                running_time=time.perf_counter() - start_time,
            )
            result["exploration_order"] = exploration_order
            return result

        nodes_expanded += 1

        for neighbor, road_cost in graph.get(current, {}).items():
            new_cost = current_cost + float(road_cost)

            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                parent[neighbor] = current
                heapq.heappush(
                    frontier,
                    (new_cost, next(serial), neighbor),
                )
                nodes_generated += 1

        max_frontier_size = max(max_frontier_size, len(frontier))

    result = make_result(
        algorithm="UCS",
        found=False,
        path=[],
        path_cost=float("inf"),
        nodes_generated=nodes_generated,
        nodes_expanded=nodes_expanded,
        max_frontier_size=max_frontier_size,
        running_time=time.perf_counter() - start_time,
    )
    result["exploration_order"] = exploration_order
    return result
