from collections import deque
import random
import math


def calculate_route_cost(graph, route):

    if not route or len(route) < 2:
        raise ValueError("Route must contain at least two nodes.")

    total_cost = 0.0

    for i in range(len(route) - 1):

        current = route[i]
        next_node = route[i + 1]

        if current not in graph:
            raise ValueError(f"Unknown node: {current}")

        if next_node not in graph[current]:
            raise ValueError(
                f"No road exists between {current} and {next_node}"
            )

        cost = float(graph[current][next_node])

        if not math.isfinite(cost) or cost <= 0:
            raise ValueError("Road costs must be positive and finite.")

        total_cost += cost

    return total_cost


def validate_route(graph, route, start, goal):

    if not isinstance(route, (list, tuple)) or len(route) < 2:
        return False

    if route[0] != start or route[-1] != goal:
        return False

    if len(route) != len(set(route)):
        return False

    if any(node not in graph for node in route):
        return False

    for i in range(len(route) - 1):

        if route[i + 1] not in graph[route[i]]:
            return False

    return True



def _randomized_bfs(
    graph,
    start,
    goal,
    rng,
    forbidden=None,
    blocked_edges=None
):

    if start not in graph or goal not in graph:
        return None

    if start == goal:
        return [start]

    forbidden = set(forbidden or [])
    blocked_edges = set(blocked_edges or [])

    forbidden.discard(start)
    forbidden.discard(goal)

    queue = deque([start])
    parent = {start: None}

    while queue:

        current = queue.popleft()

        neighbors = list(graph[current].keys())
        rng.shuffle(neighbors)

        for neighbor in neighbors:

            if neighbor in parent:
                continue

            if neighbor in forbidden:
                continue

            edge = frozenset((current, neighbor))

            if edge in blocked_edges:
                continue

            parent[neighbor] = current

            if neighbor == goal:

                path = []
                node = goal

                while node is not None:

                    path.append(node)
                    node = parent[node]

                return path[::-1]

            queue.append(neighbor)

    return None


def generate_initial_route(graph, start, goal, rng=None):

    if rng is None:
        rng = random.Random()

    route = _randomized_bfs(
        graph,
        start,
        goal,
        rng
    )

    if route is None:

        raise ValueError(
            f"No valid route found between {start} and {goal}"
        )

    return route


def generate_neighbor(graph, route, rng=None, max_attempts=30):

    if rng is None:
        rng = random.Random()

    if not isinstance(route, (list, tuple)) or len(route) < 2:
        return None

    # Randomize the order of existing route edges.
    edge_indices = list(range(len(route) - 1))
    rng.shuffle(edge_indices)

    for i in edge_indices[:max_attempts]:

        left_node = route[i]
        right_node = route[i + 1]

        # Prevent revisiting nodes outside this section.
        forbidden = set(route[:i])
        forbidden.update(route[i + 2:])

        # Block the original road.
        blocked_edges = {
            frozenset((left_node, right_node))
        }

        # Find an alternative path.
        alternative = _randomized_bfs(
            graph,
            left_node,
            right_node,
            rng,
            forbidden=forbidden,
            blocked_edges=blocked_edges
        )

        if alternative is None or len(alternative) < 3:
            continue

        # Replace the original road with the alternative path.
        candidate = (
            list(route[:i])
            + alternative
            + list(route[i + 2:])
        )

        if candidate == list(route):
            continue

        if validate_route(
            graph,
            candidate,
            route[0],
            route[-1]
        ):

            return candidate

    return None


def generate_neighbors(graph, route, rng=None, count=10):

    if rng is None:
        rng = random.Random()

    neighbors = []
    seen = set()

    for _ in range(count):

        candidate = generate_neighbor(
            graph,
            route,
            rng
        )

        if candidate is None:
            continue

        key = tuple(candidate)

        if key not in seen:

            seen.add(key)
            neighbors.append(candidate)

    return neighbors
