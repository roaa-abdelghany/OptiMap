import math

def euclidean_heuristic(locations, node, goal):
    location_map = {
        loc["location_id"]: loc for loc in locations
    }

    a = location_map[node]
    b = location_map[goal]

    dx = float(a["x_km"]) - float(b["x_km"])
    dy = float(a["y_km"]) - float(b["y_km"])

    return math.sqrt(dx ** 2 + dy ** 2)


def build_landmark_distances(graph, landmarks):
    distances = {}

    for landmark in landmarks:
        dist = {node: float("inf") for node in graph}
        dist[landmark] = 0.0
        visited = set()

        while True:
            current = min(
                (n for n in graph if n not in visited),
                key=lambda n: dist[n],
                default=None
            )

            if current is None or dist[current] == float("inf"):
                break

            visited.add(current)

            for neighbor, cost in graph[current].items():
                new_cost = dist[current] + float(cost)

                if new_cost < dist[neighbor]:
                    dist[neighbor] = new_cost

        distances[landmark] = dist

    return distances


def landmark_heuristic(node, goal, landmark_distances):
    estimates = []

    for distances in landmark_distances.values():
        d_node = distances[node]
        d_goal = distances[goal]

        if d_node != float("inf") and d_goal != float("inf"):
            estimates.append(abs(d_node - d_goal))

    return max(estimates, default=0.0)
