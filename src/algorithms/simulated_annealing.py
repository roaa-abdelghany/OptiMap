
import random
import time
import math

from .route_utils import (
    calculate_route_cost,
    validate_route,
    generate_initial_route,
    generate_neighbor
)


def search(
    graph,
    start,
    goal,
    seed=None,
    initial_temperature=100.0,
    cooling_rate=0.95,
    minimum_temperature=0.01,
    iterations_per_temperature=20,
    max_iterations=2000
):
    if initial_temperature <= 0:
        raise ValueError("Initial temperature must be positive.")

    if not 0 < cooling_rate < 1:
        raise ValueError("Cooling rate must be between 0 and 1.")

    if minimum_temperature <= 0:
        raise ValueError("Minimum temperature must be positive.")

    if iterations_per_temperature <= 0:
        raise ValueError("Iterations per temperature must be positive.")

    if max_iterations <= 0:
        raise ValueError("Maximum iterations must be positive.")

    start_time = time.perf_counter()
    rng = random.Random(seed)

    # Generate initial solution.
    current_route = generate_initial_route(
        graph, start, goal, rng
    )
    current_cost = calculate_route_cost(graph, current_route)

    # Keep the best solution separately.
    best_route = current_route[:]
    best_cost = current_cost

    temperature = initial_temperature

    nodes_generated = 1
    nodes_expanded = 0
    max_frontier_size = 1

    iteration = 0
    history = [best_cost]

    while (
        temperature > minimum_temperature
        and iteration < max_iterations
    ):
        for _ in range(iterations_per_temperature):

            if iteration >= max_iterations:
                break

            iteration += 1
            nodes_expanded += 1

            # Every fifth iteration, explore from the best route.
            # This helps avoid getting trapped in a limited neighborhood.
            if iteration % 5 == 0:
                source_route = best_route
            else:
                source_route = current_route

            neighbor_route = generate_neighbor(
                graph,
                source_route,
                rng
            )

            if neighbor_route is None:
                history.append(best_cost)
                continue

            nodes_generated += 1

            neighbor_cost = calculate_route_cost(
                graph,
                neighbor_route
            )

            delta = neighbor_cost - current_cost

            # Accept better solutions, or sometimes worse ones.
            if delta < 0:
                accept = True
            else:
                probability = math.exp(-delta / temperature)
                accept = rng.random() < probability

            if accept:
                current_route = neighbor_route
                current_cost = neighbor_cost

            # Update the global best solution.
            if current_cost < best_cost:
                best_route = current_route[:]
                best_cost = current_cost

            history.append(best_cost)

        temperature *= cooling_rate

    if not validate_route(graph, best_route, start, goal):
        raise RuntimeError(
            "Simulated Annealing returned an invalid route."
        )

    running_time = time.perf_counter() - start_time

    return {
        "algorithm": "Simulated Annealing",
        "seed": seed,
        "found": True,
        "path": best_route,
        "path_cost": best_cost,
        "nodes_generated": nodes_generated,
        "nodes_expanded": nodes_expanded,
        "max_frontier_size": max_frontier_size,
        "running_time": running_time,
        "iterations": iteration,
        "convergence": history
    }


def simulated_annealing(
    graph,
    start,
    goal,
    seed=None,
    initial_temperature=100.0,
    cooling_rate=0.95,
    minimum_temperature=0.01,
    iterations_per_temperature=20,
    max_iterations=2000
):
    return search(
        graph,
        start,
        goal,
        seed,
        initial_temperature,
        cooling_rate,
        minimum_temperature,
        iterations_per_temperature,
        max_iterations
    )
