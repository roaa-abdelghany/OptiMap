"""Run A* with the shared Euclidean and Landmark heuristics."""
import csv
import json
from pathlib import Path

from src.algorithms.astar import search as astar_search
from src.core.config import DATASET_DIR, GOAL, RESULTS_DIR, START
from src.evaluation.astar_testing import run_correctness_tests
from src.problem.graph_builder import load_graph
from src.visualization.visualizer import plot_map


def _load_shared_heuristics(graph, locations, goal):
    """Load the heuristic builders implemented by Member 1.

    Required shared interface in src/algorithms/heuristics.py:
      build_euclidean_heuristic(locations, goal, graph) -> callable(node)
      build_landmark_heuristic(graph, goal) -> callable(node)

    This keeps heuristic implementation in one shared place and avoids
    duplicating Member 1's work.
    """
    try:
        from src.algorithms.heuristics import (
            build_euclidean_heuristic,
            build_landmark_heuristic,
        )
    except ImportError as exc:
        raise ImportError(
            "The shared heuristic module is not available yet. "
            "Ask Member 1 to add src/algorithms/heuristics.py with "
            "build_euclidean_heuristic(locations, goal, graph) and "
            "build_landmark_heuristic(graph, goal)."
        ) from exc

    euclidean = build_euclidean_heuristic(locations, goal, graph)
    landmark = build_landmark_heuristic(graph, goal)

    if not callable(euclidean) or not callable(landmark):
        raise TypeError("Both heuristic builders must return callable functions.")

    return {"Euclidean": euclidean, "Landmark": landmark}


def _write_csv(results, output_path):
    fields = [
        "algorithm", "heuristic_name", "found", "path_cost",
        "nodes_generated", "nodes_expanded", "max_frontier_size",
        "running_time", "path",
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for result in results:
            row = {key: result.get(key) for key in fields}
            row["path"] = " -> ".join(result.get("path", []))
            writer.writerow(row)


def run_astar_experiments(start=START, goal=GOAL, show=False):
    locations, roads, graph = load_graph(DATASET_DIR)

    if start not in graph or goal not in graph:
        raise ValueError("Start or goal location does not exist in the dataset.")

    heuristics = _load_shared_heuristics(graph, locations, goal)
    output_dir = RESULTS_DIR / "astar"
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for name, heuristic in heuristics.items():
        print(f"Running A* with {name} heuristic...")
        result = astar_search(
            graph,
            start,
            goal,
            heuristic=heuristic,
            heuristic_name=name,
        )
        result["start"] = start
        result["goal"] = goal
        results.append(result)

        print(
            f"{result['algorithm']}: found={result['found']}, "
            f"cost={result['path_cost']:.6f}, "
            f"generated={result['nodes_generated']}, "
            f"expanded={result['nodes_expanded']}, "
            f"frontier={result['max_frontier_size']}, "
            f"time={result['running_time']:.6f}s"
        )

        image_path = output_dir / f"astar_{name.lower()}_map.png"
        figure, _ = plot_map(
            locations=locations,
            roads=roads,
            result=result,
            start=start,
            goal=goal,
            save_path=image_path,
            show=show,
            title=f"OptiMap - A* with {name} heuristic",
        )
        import matplotlib.pyplot as plt
        plt.close(figure)

    correctness = run_correctness_tests(
        graph=graph,
        start=start,
        goal=goal,
        heuristics=heuristics,
    )

    _write_csv(results, output_dir / "astar_results.csv")
    with (output_dir / "astar_results.json").open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False, allow_nan=False)

    with (output_dir / "astar_correctness.json").open("w", encoding="utf-8") as file:
        json.dump(correctness, file, indent=2, ensure_ascii=False, allow_nan=False)

    print("\nA* correctness tests: PASSED")
    print("Results saved in:", output_dir)
    return results, correctness
