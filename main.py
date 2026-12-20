import argparse
import json

from src.algorithms import bfs, dfs, ids, ucs, greedy
from src.algorithms.heuristics import build_landmark_distances
from src.core.config import DATASET_DIR, GOAL, RESULTS_DIR, START
from src.evaluation.analysis import (
    create_charts,
    export_comparison,
    write_analysis_markdown,
    write_theoretical_comparison,
)
from src.evaluation.metrics import export_results
from src.evaluation.testing import validate_result
from src.problem.graph_builder import load_graph
from src.problem.graph_validator import validate_dataset
from src.visualization.visualizer import plot_map


def run_project(start=START, goal=GOAL, animate=None):
    locations, roads, graph = load_graph(DATASET_DIR)
    validation = validate_dataset(locations, roads, graph)

    if start not in graph or goal not in graph:
        raise ValueError("Start or goal location does not exist in the dataset")

    landmarks = [START, GOAL]
    landmark_distances = build_landmark_distances(graph, landmarks)

    algorithms = {
        "BFS": bfs.search,
        "DFS": dfs.search,
        "UCS": ucs.search,
        "IDS": ids.search,
        "Greedy Euclidean": lambda g, s, t: greedy.greedy_euclidean(
            g, locations, s, t
        ),
        "Greedy Landmark": lambda g, s, t: greedy.greedy_landmark(
            g, s, t, landmark_distances
        ),
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    print("OptiMap - Phase II")
    print(f"Locations: {len(locations)}")
    print(f"Roads: {len(roads)}")
    print(f"Start: {start}")
    print(f"Goal: {goal}")
    print("\nDataset validation: PASSED")

    results = []

    for name, search_function in algorithms.items():
        print(f"Running {name}...")

        result = search_function(graph, start, goal)
        result["algorithm"] = name

        validate_result(graph, result, start, goal)

        result["start"] = start
        result["goal"] = goal
        results.append(result)

        print(
            f"{name}: found={result['found']}, "
            f"cost={result['path_cost']:.4f}, "
            f"generated={result['nodes_generated']}, "
            f"expanded={result['nodes_expanded']}, "
            f"frontier={result['max_frontier_size']}, "
            f"time={result['running_time']:.6f}s"
        )

        plot_map(
            locations=locations,
            roads=roads,
            result=result,
            start=start,
            goal=goal,
            save_path=RESULTS_DIR / f"{name.lower().replace(' ', '_')}_map.png",
            show=False,
        )

        import matplotlib.pyplot as plt
        plt.close("all")

    export_results(results, RESULTS_DIR / "algorithm_results.csv")
    rows, summary = export_comparison(results, RESULTS_DIR)
    create_charts(rows, RESULTS_DIR / "charts")
    write_theoretical_comparison(RESULTS_DIR)
    write_analysis_markdown(results, RESULTS_DIR)

    with (RESULTS_DIR / "results.json").open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False, allow_nan=False)

    with (RESULTS_DIR / "dataset_validation.json").open("w", encoding="utf-8") as file:
        json.dump(validation, file, indent=2, ensure_ascii=False)

    if animate:
        from src.visualization.animation import animate_search

        selected = next(
            result for result in results
            if result["algorithm"] == animate
        )

        trace = selected.get("exploration_order", [])

        if not trace:
            raise RuntimeError(f"{animate} did not return an exploration trace")

        animation, figure, _ = animate_search(
            locations=locations,
            roads=roads,
            search_trace=trace,
            result=selected,
            start=start,
            goal=goal,
            save_path=RESULTS_DIR / f"{animate.lower().replace(' ', '_')}_animation.gif",
            show=False,
            max_frames=500,
        )

        import matplotlib.pyplot as plt
        plt.close(figure)
        del animation

    print("\nResults saved in:", RESULTS_DIR)

    return results, summary


def main():
    parser = argparse.ArgumentParser(
        description="Run OptiMap Phase II search comparison"
    )

    parser.add_argument("--start", default=START, help="Start location ID")
    parser.add_argument("--goal", default=GOAL, help="Goal location ID")
    parser.add_argument(
        "--animate",
        choices=[
            "BFS",
            "DFS",
            "UCS",
            "IDS",
            "Greedy Euclidean",
            "Greedy Landmark",
        ],
        default=None,
        help="Optionally save an animated search GIF",
    )

    args = parser.parse_args()
    run_project(args.start, args.goal, args.animate)


if __name__ == "__main__":
    main()
