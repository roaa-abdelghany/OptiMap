import csv
import json
import math
import statistics

from src.algorithms.genetic_algorithm import search
from src.core.config import DATASET_DIR, GOAL, RESULTS_DIR, START
from src.problem.graph_builder import load_graph
from src.visualization.ga_convergence import plot_convergence


def run_ga_experiments(
    start=START,
    goal=GOAL,
    num_runs=10,
    base_seed=42,
    population_size=40,
    generations=100,
    crossover_rate=0.8,
    mutation_rate=0.2,
    elitism=2,
    tournament_size=3,
):

    if num_runs < 10:
        raise ValueError(
            "The project requires at least 10 independent GA runs."
        )

    locations, roads, graph = load_graph(DATASET_DIR)

    if start not in graph or goal not in graph:
        raise ValueError(
            "Start or goal location does not exist in the dataset."
        )

    output_dir = RESULTS_DIR / "genetic_algorithm"
    output_dir.mkdir(parents=True, exist_ok=True)

    all_results = []

    for run_number in range(num_runs):
        seed = base_seed + run_number

        print(
            f"\nGA run {run_number + 1}/{num_runs} "
            f"(seed={seed})"
        )

        result = search(
            graph=graph,
            start=start,
            goal=goal,
            population_size=population_size,
            generations=generations,
            crossover_rate=crossover_rate,
            mutation_rate=mutation_rate,
            elitism=elitism,
            tournament_size=tournament_size,
            seed=seed,
        )

        result["run"] = run_number + 1
        result["start"] = start
        result["goal"] = goal

        all_results.append(result)

        print(
            f"Found: {result['found']} | "
            f"Cost: {result['path_cost']:.4f} | "
            f"Time: {result['running_time']:.4f} seconds"
        )

    successful_results = [
        result for result in all_results
        if result["found"]
    ]

    if not successful_results:
        raise RuntimeError(
            "All GA experiments failed to find a valid route."
        )

    costs = [
        result["path_cost"]
        for result in successful_results
    ]

    times = [
        result["running_time"]
        for result in all_results
    ]

    summary = {
        "algorithm": "Genetic Algorithm",
        "start": start,
        "goal": goal,
        "total_runs": num_runs,
        "successful_runs": len(successful_results),
        "base_seed": base_seed,
        "seeds": [
            base_seed + i for i in range(num_runs)
        ],
        "population_size": population_size,
        "generations": generations,
        "crossover_rate": crossover_rate,
        "mutation_rate": mutation_rate,
        "elitism": elitism,
        "tournament_size": tournament_size,
        "best_path_cost": min(costs),
        "average_path_cost": statistics.mean(costs),
        "worst_path_cost": max(costs),
        "average_running_time": statistics.mean(times),
        "best_running_time": min(times),
        "worst_running_time": max(times),
    }

    with (output_dir / "ga_results.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            all_results,
            file,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )

    with (output_dir / "ga_summary.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            summary,
            file,
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )

    csv_fields = [
        "run",
        "seed",
        "algorithm",
        "found",
        "path_cost",
        "nodes_generated",
        "nodes_expanded",
        "max_frontier_size",
        "running_time",
        "best_cost",
        "average_final_cost",
        "worst_final_cost",
    ]

    with (output_dir / "ga_runs.csv").open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=csv_fields,
        )

        writer.writeheader()

        for result in all_results:
            writer.writerow({
                field: result.get(field)
                for field in csv_fields
            })
            
    best_run = min(
        successful_results,
        key=lambda result: result["path_cost"],
    )

    figure, _ = plot_convergence(
        best_run["generation_history"],
        save_path=output_dir / "ga_convergence.png",
        show=False,
    )

    import matplotlib.pyplot as plt
    plt.close(figure)

    print("\n========== GA EXPERIMENT SUMMARY ==========")

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nResults saved in:", output_dir)

    return all_results, summary


if __name__ == "__main__":
    run_ga_experiments()
