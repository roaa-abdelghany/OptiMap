import random

from src.algorithms.route_utils import (
    calculate_route_cost,
    validate_route,
    generate_initial_route,
    generate_neighbor,
)

from src.algorithms.hill_climbing import search as hill_climbing_search
from src.algorithms.simulated_annealing import search as simulated_annealing_search


graph = {
    "A": {"B": 2, "C": 5},
    "B": {"A": 2, "C": 2, "D": 6},
    "C": {"A": 5, "B": 2, "D": 2},
    "D": {"B": 6, "C": 2},
}

start = "A"
goal = "D"

rng = random.Random(42)

route = generate_initial_route(graph, start, goal, rng)

print("Initial route:", route)
print("Route cost:", calculate_route_cost(graph, route))
print("Valid route:", validate_route(graph, route, start, goal))

neighbor = generate_neighbor(graph, route, rng)

print("Neighbor route:", neighbor)

print("\n--- Hill Climbing ---")

hc_result = hill_climbing_search(
    graph,
    start,
    goal,
    seed=42
)

print("Found:", hc_result["found"])
print("Path:", hc_result["path"])
print("Cost:", hc_result["path_cost"])
print("Iterations:", hc_result["iterations"])

print("\n--- Simulated Annealing ---")

sa_result = simulated_annealing_search(
    graph,
    start,
    goal,
    seed=42
)

print("Found:", sa_result["found"])
print("Path:", sa_result["path"])
print("Cost:", sa_result["path_cost"])
print("Iterations:", sa_result["iterations"])

print("\nAll tests completed!")

print("\n--- Testing Neighbor Generation ---")

for seed in range(1, 11):

    rng = random.Random(seed)

    neighbor = generate_neighbor(
        graph,
        ["A", "C", "D"],
        rng
    )

    if neighbor:
        cost = calculate_route_cost(graph, neighbor)

        print(
            f"Seed {seed}: {neighbor} | Cost: {cost}"
        )
    else:
        print(f"Seed {seed}: No neighbor found")


print("\n========== 10 SEED EXPERIMENTS ==========")

for algorithm_name, algorithm in [
    ("Hill Climbing", hill_climbing_search),
    ("Simulated Annealing", simulated_annealing_search)
]:

    print(f"\n{algorithm_name}")

    costs = []

    for seed in range(1, 11):

        result = algorithm(
            graph,
            start,
            goal,
            seed=seed
        )

        costs.append(result["path_cost"])

        print(
            f"Seed {seed}: "
            f"Cost = {result['path_cost']} | "
            f"Path = {result['path']}"
        )

    print("Best cost:", min(costs))
    print("Average cost:", sum(costs) / len(costs))
    print("Worst cost:", max(costs))
