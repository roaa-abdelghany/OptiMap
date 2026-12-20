import heapq
import time
from itertools import count

from src.core.result_schema import make_result
from src.algorithms.heuristics import (
    euclidean_heuristic,
    landmark_heuristic,
)


def search(graph, start, goal, heuristic):
    if start not in graph:
        raise ValueError(f"Unknown start location: {start}")

    if goal not in graph:
        raise ValueError(f"Unknown goal location: {goal}")

    start_time = time.perf_counter()
    serial = count()

    frontier = [(heuristic(start, goal), next(serial), start)]
    parent = {start: None}
    visited = set()

    nodes_generated = 1
    nodes_expanded = 0
    max_frontier_size = 1
    exploration_order = []

    while frontier:
        _, _, current = heapq.heappop(frontier)

        if current in visited:
            continue

        visited.add(current)
        exploration_order.append(current)

        if current == goal:
            path = []
            node = goal

            while node is not None:
                path.append(node)
                node = parent[node]

            path.reverse()

            path_cost = sum(
                float(graph[u][v])
                for u, v in zip(path, path[1:])
            )

            result = make_result(
                algorithm="Greedy Best-First Search",
                found=True,
                path=path,
                path_cost=path_cost,
                nodes_generated=nodes_generated,
                nodes_expanded=nodes_expanded,
                max_frontier_size=max_frontier_size,
                running_time=time.perf_counter() - start_time,
            )

            result["exploration_order"] = exploration_order
            return result

        nodes_expanded += 1

        for neighbor in graph[current]:
            if neighbor not in visited:
                parent.setdefault(neighbor, current)

                heapq.heappush(
                    frontier,
                    (heuristic(neighbor, goal), next(serial), neighbor)
                )

                nodes_generated += 1

        max_frontier_size = max(max_frontier_size, len(frontier))

    result = make_result(
        algorithm="Greedy Best-First Search",
        found=False,
        running_time=time.perf_counter() - start_time,
        nodes_generated=nodes_generated,
        nodes_expanded=nodes_expanded,
        max_frontier_size=max_frontier_size,
    )

    result["exploration_order"] = exploration_order
    return result


def greedy_euclidean(graph, locations, start, goal):
    heuristic = lambda node, target: euclidean_heuristic(
        locations, node, target
    )

    return search(graph, start, goal, heuristic)


def greedy_landmark(graph, start, goal, landmark_distances):
    heuristic = lambda node, target: landmark_heuristic(
        node, target, landmark_distances
    )

    return search(graph, start, goal, heuristic)
