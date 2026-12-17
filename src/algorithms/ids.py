import time

from src.core.result_schema import make_result


def depth_limited_search(graph, start, goal, depth_limit):
    frontier = [(start, 0, (start,))]
    best_depth = {start: 0}
    nodes_generated = 1
    nodes_expanded = 0
    max_frontier_size = 1
    exploration_order = []

    while frontier:
        current, depth, path = frontier.pop()

        if depth != best_depth.get(current):
            continue

        exploration_order.append(current)

        if current == goal:
            return {
                "found": True,
                "path": list(path),
                "nodes_generated": nodes_generated,
                "nodes_expanded": nodes_expanded,
                "max_frontier_size": max_frontier_size,
                "exploration_order": exploration_order,
            }

        if depth >= depth_limit:
            continue

        nodes_expanded += 1

        for neighbor in sorted(graph.get(current, {}), reverse=True):
            new_depth = depth + 1
            if new_depth < best_depth.get(neighbor, float("inf")):
                best_depth[neighbor] = new_depth
                frontier.append((neighbor, new_depth, path + (neighbor,)))
                nodes_generated += 1

        max_frontier_size = max(max_frontier_size, len(frontier))

    return {
        "found": False,
        "path": [],
        "nodes_generated": nodes_generated,
        "nodes_expanded": nodes_expanded,
        "max_frontier_size": max_frontier_size,
        "exploration_order": exploration_order,
    }


def search(graph, start, goal):
    if start not in graph:
        raise ValueError(f"Unknown start location: {start}")
    if goal not in graph:
        raise ValueError(f"Unknown goal location: {goal}")

    start_time = time.perf_counter()

    if start == goal:
        result = make_result(
            algorithm="IDS",
            found=True,
            path=[start],
            path_cost=0.0,
            nodes_generated=1,
            nodes_expanded=0,
            max_frontier_size=1,
            running_time=time.perf_counter() - start_time,
        )
        result["exploration_order"] = [start]
        result["iterations"] = 1
        return result

    total_generated = 0
    total_expanded = 0
    max_frontier_size = 0
    max_depth = max(0, len(graph) - 1)
    final_exploration_order = []

    for depth_limit in range(max_depth + 1):
        result = depth_limited_search(graph, start, goal, depth_limit)
        total_generated += result["nodes_generated"]
        total_expanded += result["nodes_expanded"]
        max_frontier_size = max(max_frontier_size, result["max_frontier_size"])
        final_exploration_order = result["exploration_order"]

        if result["found"]:
            path = result["path"]
            path_cost = sum(
                float(graph[u][v]) for u, v in zip(path, path[1:])
            )
            final_result = make_result(
                algorithm="IDS",
                found=True,
                path=path,
                path_cost=path_cost,
                nodes_generated=total_generated,
                nodes_expanded=total_expanded,
                max_frontier_size=max_frontier_size,
                running_time=time.perf_counter() - start_time,
            )
            final_result["exploration_order"] = final_exploration_order
            final_result["iterations"] = depth_limit + 1
            return final_result

    final_result = make_result(
        algorithm="IDS",
        found=False,
        path=[],
        path_cost=float("inf"),
        nodes_generated=total_generated,
        nodes_expanded=total_expanded,
        max_frontier_size=max_frontier_size,
        running_time=time.perf_counter() - start_time,
    )
    final_result["exploration_order"] = final_exploration_order
    final_result["iterations"] = max_depth + 1
    return final_result
