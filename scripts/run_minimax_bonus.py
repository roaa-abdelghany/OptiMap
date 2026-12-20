"""Run the OptiMap Minimax bonus on the project's real dataset."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.core.config import DATASET_DIR, START, GOAL, RESULTS_DIR
from src.problem.graph_builder import load_graph
from src.algorithms.minimax import search as minimax_search
from src.algorithms.alpha_beta import search as alpha_beta_search
from src.visualization.minimax_tree import plot_game_tree
from src.visualization.visualizer import plot_map


def main():
    parser = argparse.ArgumentParser(description="Run OptiMap Minimax bonus")
    parser.add_argument("--start", default=START)
    parser.add_argument("--goal", default=GOAL)
    parser.add_argument("--depth", type=int, default=4)
    parser.add_argument("--budget", type=int, default=2)
    parser.add_argument("--tree-demo", action="store_true",
                        help="Also save a small illustrative game tree")
    args = parser.parse_args()

    locations, roads, graph = load_graph(DATASET_DIR)
    output_dir = RESULTS_DIR / "minimax_bonus"
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for fn in (minimax_search, alpha_beta_search):
        result = fn(
            graph, args.start, args.goal,
            max_depth=args.depth,
            disruption_budget=args.budget,
        )
        result["start"] = args.start
        result["goal"] = args.goal
        results.append(result)
        print(
            f"{result['algorithm']}: found={result['found']}, "
            f"estimated_worst_case_cost={result['path_cost']:.4f} min, "
            f"generated={result['nodes_generated']}, "
            f"expanded={result['nodes_expanded']}, "
            f"pruned={result['pruned_branches']}, "
            f"time={result['running_time']:.6f}s"
        )

    if results[0]["found"] != results[1]["found"]:
        raise AssertionError("Minimax and Alpha-Beta disagree on solution existence")
    if results[0]["path"] != results[1]["path"]:
        raise AssertionError("Minimax and Alpha-Beta selected different paths")
    if abs(results[0]["utility"] - results[1]["utility"]) > 1e-9:
        raise AssertionError("Minimax and Alpha-Beta returned different utilities")

    json_path = output_dir / "minimax_results.json"
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, allow_nan=False)

    csv_path = output_dir / "minimax_comparison.csv"
    columns = [
        "algorithm", "found", "path_cost", "nominal_path_cost", "utility",
        "nodes_generated", "nodes_expanded", "pruned_branches",
        "max_frontier_size", "max_recursion_depth", "running_time",
        "depth_limit", "disruption_budget", "disruptions_remaining",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for result in results:
            writer.writerow({key: result.get(key) for key in columns})

    route_result = dict(results[1])
    route_result["algorithm"] = "Alpha-Beta selected route"
    fig, _ = plot_map(
        locations=locations,
        roads=roads,
        result=route_result,
        start=args.start,
        goal=args.goal,
        save_path=output_dir / "minimax_route_map.png",
        show=False,
        title="OptiMap - Adversarial Traffic Route",
    )
    import matplotlib.pyplot as plt
    plt.close(fig)

    if args.tree_demo:
        demo_graph = {
            "S": {"A": 2.0, "B": 3.0},
            "A": {"S": 2.0, "C": 2.0, "G": 7.0},
            "B": {"S": 3.0, "C": 1.0, "G": 4.0},
            "C": {"A": 2.0, "B": 1.0, "G": 2.0},
            "G": {"A": 7.0, "B": 4.0, "C": 2.0},
        }
        tree_result = alpha_beta_search(
            demo_graph, "S", "G", max_depth=2,
            disruption_budget=2, capture_tree=True,
        )
        fig, _ = plot_game_tree(
            tree_result,
            save_path=output_dir / "alpha_beta_game_tree.png",
            show=False,
        )
        import matplotlib.pyplot as plt
        plt.close(fig)

    print(f"Saved: {json_path}")
    print(f"Saved: {csv_path}")
    print(f"Saved: {output_dir / 'minimax_route_map.png'}")
    if args.tree_demo:
        print(f"Saved: {output_dir / 'alpha_beta_game_tree.png'}")


if __name__ == "__main__":
    main()
