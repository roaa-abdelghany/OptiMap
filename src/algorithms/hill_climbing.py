import random
import time

from .route_utils import (
    calculate_route_cost,
    validate_route,
    generate_initial_route,
    generate_neighbors
)


def search(
    graph,
    start,
    goal,
    seed=None,
    max_iterations=1000,
    neighbors_per_iteration=10
):
    
    start_time = time.perf_counter()

    rng = random.Random(seed)

    # Step 1: Generate initial valid route.
    current_route = generate_initial_route(
        graph, start, goal, rng
    )

    current_cost = calculate_route_cost(
        graph, current_route
    )

    best_route = current_route[:]
    best_cost = current_cost

    # Performance measurements.
    nodes_generated = 1
    nodes_expanded = 0
    max_frontier_size = 0

    # Convergence history.
    history = [best_cost]

    for iteration in range(max_iterations):

        # Step 2: Generate neighboring solutions.
        neighbors = generate_neighbors(
            graph,
            current_route,
            rng,
            count=neighbors_per_iteration
        )

        nodes_expanded += 1
        nodes_generated += len(neighbors)

        max_frontier_size = max(
            max_frontier_size,
            len(neighbors)
        )

        # No valid alternative neighbor.
        if not neighbors:
            break

        # Step 3: Find the best neighboring route.
        neighbor_costs = [
            (calculate_route_cost(graph, route), route)
            for route in neighbors
        ]

        neighbor_cost, neighbor_route = min(
            neighbor_costs,
            key=lambda item: item[0]
        )

        # Step 4: Accept only an improvement.
        if neighbor_cost < current_cost:

            current_route = neighbor_route
            current_cost = neighbor_cost

            if current_cost < best_cost:
                best_route = current_route[:]
                best_cost = current_cost

        else:
            # No improving neighbor: local optimum reached.
            break

        history.append(best_cost)

    # Step 5: Validate final result.
    if not validate_route(graph, best_route, start, goal):
        raise RuntimeError("Hill Climbing returned an invalid route.")

    running_time = time.perf_counter() - start_time

    return {
        "algorithm": "Hill Climbing",
        "seed": seed,
        "found": True,
        "path": best_route,
        "path_cost": best_cost,
        "nodes_generated": nodes_generated,
        "nodes_expanded": nodes_expanded,
        "max_frontier_size": max_frontier_size,
        "running_time": running_time,
        "iterations": len(history) - 1,
        "convergence": history
    }


def hill_climbing(
    graph,
    start,
    goal,
    seed=None,
    max_iterations=1000,
    neighbors_per_iteration=10
):
    
    return search(
        graph,
        start,
        goal,
        seed,
        max_iterations,
        neighbors_per_iteration
    )
