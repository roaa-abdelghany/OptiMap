import math
import random
import time

from src.core.result_schema import make_result
from src.algorithms.route_utils import (
    generate_initial_route,
    validate_route,
    calculate_route_cost,
    generate_neighbor,
)


def _evaluate_route(graph, route, start, goal):
    if not route or not validate_route(graph, route, start, goal):
        return math.inf

    try:
        cost = float(calculate_route_cost(graph, route))
    except (ValueError, KeyError, TypeError):
        return math.inf

    if not math.isfinite(cost) or cost <= 0:
        return math.inf

    return cost


def _remove_cycles(route):
    result = []
    positions = {}

    for node in route:
        if node in positions:
            keep_until = positions[node]
            removed_nodes = result[keep_until + 1:]

            for removed_node in removed_nodes:
                positions.pop(removed_node, None)

            result = result[:keep_until + 1]
        else:
            positions[node] = len(result)
            result.append(node)

    return result


def _crossover(parent_a, parent_b, graph, start, goal, rng):
    common_nodes = set(parent_a[1:-1]).intersection(parent_b[1:-1])

    if not common_nodes:
        return list(parent_a if rng.random() < 0.5 else parent_b)

    meeting_node = rng.choice(sorted(common_nodes))

    index_a = parent_a.index(meeting_node)
    index_b = parent_b.index(meeting_node)

    child = parent_a[:index_a] + parent_b[index_b:]
    child = _remove_cycles(child)

    if validate_route(graph, child, start, goal):
        return child

    return list(parent_a)


def _tournament_selection(population, costs, rng, tournament_size):
    size = min(tournament_size, len(population))
    candidates = rng.sample(range(len(population)), size)

    winner_index = min(candidates, key=lambda index: costs[index])
    return list(population[winner_index])


def search(
    graph,
    start,
    goal,
    population_size=40,
    generations=100,
    crossover_rate=0.8,
    mutation_rate=0.2,
    elitism=2,
    tournament_size=3,
    seed=None,
):
    
    if start not in graph:
        raise ValueError(f"Unknown start location: {start}")

    if goal not in graph:
        raise ValueError(f"Unknown goal location: {goal}")

    if population_size < 2:
        raise ValueError("population_size must be at least 2.")

    if generations < 1:
        raise ValueError("generations must be at least 1.")

    if not 0 <= crossover_rate <= 1:
        raise ValueError("crossover_rate must be between 0 and 1.")

    if not 0 <= mutation_rate <= 1:
        raise ValueError("mutation_rate must be between 0 and 1.")

    if not 0 <= elitism < population_size:
        raise ValueError("elitism must be >= 0 and less than population_size.")

    if tournament_size < 1:
        raise ValueError("tournament_size must be at least 1.")

    rng = random.Random(seed)
    started = time.perf_counter()

    nodes_generated = 0
    nodes_expanded = 0
    max_frontier_size = population_size
    
    population = []
    max_attempts = population_size * 30

    for _ in range(max_attempts):
        if len(population) >= population_size:
            break

        route = generate_initial_route(graph, start, goal, rng)
        nodes_generated += 1

        if validate_route(graph, route, start, goal):
            population.append(list(route))

    if not population:
        raise RuntimeError(
            "Could not create an initial valid population. "
            "Check Member 3's generate_initial_route function."
        )

    while len(population) < population_size:
        population.append(list(population[0]))

    best_route = None
    best_cost = math.inf
    generation_history = []

    for generation in range(generations):
        costs = [
            _evaluate_route(graph, route, start, goal)
            for route in population
        ]

        nodes_expanded += len(population)

        ranked = sorted(
            zip(costs, population),
            key=lambda item: item[0],
        )

        generation_best_cost, generation_best_route = ranked[0]
        generation_best_route = list(generation_best_route)

        if generation_best_cost < best_cost:
            best_cost = generation_best_cost
            best_route = generation_best_route

        valid_costs = [
            cost for cost in costs if math.isfinite(cost)
        ]

        if not valid_costs:
            raise RuntimeError(
                "The population contains no valid routes. "
                "Check Member 3's route utilities."
            )

        generation_history.append({
            "generation": generation,
            "best_cost": float(min(valid_costs)),
            "average_cost": float(
                sum(valid_costs) / len(valid_costs)
            ),
            "worst_cost": float(max(valid_costs)),
        })

        next_population = [
            list(route)
            for _, route in ranked[:elitism]
        ]

        while len(next_population) < population_size:
            parent_a = _tournament_selection(
                population, costs, rng, tournament_size
            )

            parent_b = _tournament_selection(
                population, costs, rng, tournament_size
            )

            if rng.random() < crossover_rate:
                child = _crossover(
                    parent_a,
                    parent_b,
                    graph,
                    start,
                    goal,
                    rng,
                )
            else:
                child = list(parent_a)

            if rng.random() < mutation_rate:
                mutated_route = generate_neighbor(graph, child, rng)
                nodes_generated += 1

                if (
                    mutated_route is not None
                    and validate_route(
                        graph, mutated_route, start, goal
                    )
                ):
                    child = list(mutated_route)

            if not validate_route(graph, child, start, goal):
                child = list(parent_a)

            next_population.append(child)
            nodes_generated += 1

        population = next_population

    elapsed = time.perf_counter() - started

    found = best_route is not None and math.isfinite(best_cost)

    if not found:
        best_route = []
        best_cost = math.inf

    result = make_result(
        algorithm="Genetic Algorithm",
        found=found,
        path=best_route,
        path_cost=best_cost,
        nodes_generated=nodes_generated,
        nodes_expanded=nodes_expanded,
        max_frontier_size=max_frontier_size,
        running_time=elapsed,
    )
    
    result["seed"] = seed
    result["population_size"] = population_size
    result["generations"] = generations
    result["crossover_rate"] = crossover_rate
    result["mutation_rate"] = mutation_rate
    result["elitism"] = elitism
    result["tournament_size"] = tournament_size
    result["generation_history"] = generation_history

    result["best_cost"] = (
        best_cost if found else None
    )
    result["average_final_cost"] = (
        generation_history[-1]["average_cost"]
    )
    result["worst_final_cost"] = (
        generation_history[-1]["worst_cost"]
    )

    return result
