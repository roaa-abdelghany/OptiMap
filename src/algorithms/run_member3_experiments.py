import csv
import json
import statistics
from pathlib import Path

from .hill_climbing import search as hill_climbing_search
from .simulated_annealing import search as simulated_annealing_search


RESULTS_DIR = Path("results/member3")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def run_experiments(graph, start, goal, runs=10):

    algorithms = {
        "Hill Climbing": hill_climbing_search,
        "Simulated Annealing": simulated_annealing_search
    }

    all_results = {}
    summaries = []

    for algorithm_name, algorithm in algorithms.items():

        print(f"\nRunning {algorithm_name}...")

        results = []

        for seed in range(1, runs + 1):

            print(f"Run {seed}/{runs}")

            result = algorithm(
                graph=graph,
                start=start,
                goal=goal,
                seed=seed,
                max_iterations=500
            )

            results.append(result)

        all_results[algorithm_name] = results

        # Save experiment results.
        csv_path = RESULTS_DIR / (
            algorithm_name.lower().replace(" ", "_")
            + "_runs.csv"
        )

        with open(csv_path, "w", newline="", encoding="utf-8") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "seed",
                    "found",
                    "path_cost",
                    "nodes_generated",
                    "nodes_expanded",
                    "max_frontier_size",
                    "running_time",
                    "iterations",
                    "path"
                ]
            )

            writer.writeheader()

            for result in results:

                writer.writerow({
                    "seed": result["seed"],
                    "found": result["found"],
                    "path_cost": result["path_cost"],
                    "nodes_generated": result["nodes_generated"],
                    "nodes_expanded": result["nodes_expanded"],
                    "max_frontier_size": result["max_frontier_size"],
                    "running_time": result["running_time"],
                    "iterations": result["iterations"],
                    "path": json.dumps(result["path"])
                })

        # Save convergence histories.
        convergence_path = RESULTS_DIR / (
            algorithm_name.lower().replace(" ", "_")
            + "_convergence.json"
        )

        with open(
            convergence_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                {
                    f"seed_{result['seed']}": result["convergence"]
                    for result in results
                },
                file,
                indent=4
            )

        # Calculate summary statistics.
        costs = [result["path_cost"] for result in results]

        summary = {
            "algorithm": algorithm_name,
            "number_of_runs": len(results),
            "best_cost": min(costs),
            "average_cost": statistics.mean(costs),
            "worst_cost": max(costs),
            "average_runtime": statistics.mean(
                result["running_time"] for result in results
            )
        }

        print("\nSummary:")
        print(json.dumps(summary, indent=4))

        summaries.append(summary)

    with open(RESULTS_DIR / "summary.json", "w", encoding="utf-8") as file:
        json.dump(summaries, file, indent=4)

    print("\nAll experiments completed.")

    return all_results
