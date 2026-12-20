
"""Theoretical and experimental comparison utilities for OptiMap Phase II."""

import csv
import json
import math
from pathlib import Path


THEORY = [
    {
        "algorithm": "BFS",
        "complete": "Yes (finite graph)",
        "optimal": "Yes, if all step costs equal",
        "time_complexity": "O(V+E)",
        "space_complexity": "O(V)",
    },
    {
        "algorithm": "DFS",
        "complete": "Yes on finite graph with visited set",
        "optimal": "No",
        "time_complexity": "O(V+E)",
        "space_complexity": "O(V)",
    },
    {
        "algorithm": "UCS",
        "complete": "Yes, with positive step costs",
        "optimal": "Yes, for nonnegative costs",
        "time_complexity": "O((V+E) log V) with heap",
        "space_complexity": "O(V+E)",
    },
    {
        "algorithm": "IDS",
        "complete": "Yes on finite graph",
        "optimal": "Only for equal step costs",
        "time_complexity": "O(b^d) tree-search bound",
        "space_complexity": "O(bd) tree-search bound",
    },
    {
        "algorithm": "Greedy Euclidean",
        "complete": "Yes on finite graph with duplicate-state handling",
        "optimal": "No",
        "time_complexity": "O((V+E) log V), excluding heuristic calculation",
        "space_complexity": "O(V+E)",
    },
    {
        "algorithm": "Greedy Landmark",
        "complete": "Yes on finite graph with duplicate-state handling",
        "optimal": "No",
        "time_complexity": "O((V+E) log V), excluding preprocessing",
        "space_complexity": "O(V+E) plus landmark distances",
    },
]


def write_theoretical_comparison(output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    path = output_dir / "theoretical_comparison.csv"

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(THEORY[0]))
        writer.writeheader()
        writer.writerows(THEORY)

    return path


def build_comparison(results):
    rows = []

    optimal_cost = next(
        (
            r["path_cost"]
            for r in results
            if r["algorithm"] == "UCS" and r["found"]
        ),
        None,
    )

    for result in results:
        cost = result["path_cost"]

        gap = None
        if (
            result["found"]
            and optimal_cost is not None
            and optimal_cost > 0
        ):
            gap = ((cost - optimal_cost) / optimal_cost) * 100

        rows.append({
            "algorithm": result["algorithm"],
            "found": bool(result["found"]),
            "path_cost": cost,
            "cost_gap_vs_ucs_percent": gap,
            "path_edges": max(0, len(result["path"]) - 1),
            "nodes_generated": result["nodes_generated"],
            "nodes_expanded": result["nodes_expanded"],
            "max_frontier_size": result["max_frontier_size"],
            "running_time": result["running_time"],
        })

    return rows


def export_comparison(results, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = build_comparison(results)

    if rows:
        with (output_dir / "comparison.csv").open(
            "w", newline="", encoding="utf-8"
        ) as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    successful = [r for r in rows if r["found"]]

    summary = {
        "experiment_count": len(rows),
        "successful_algorithms": [
            r["algorithm"] for r in successful
        ],
        "lowest_cost_algorithm": (
            min(successful, key=lambda r: r["path_cost"])["algorithm"]
            if successful else None
        ),
        "fastest_algorithm": (
            min(rows, key=lambda r: r["running_time"])["algorithm"]
            if rows else None
        ),
        "fewest_expansions_algorithm": (
            min(rows, key=lambda r: r["nodes_expanded"])["algorithm"]
            if rows else None
        ),
        "results": rows,
        "interpretation_note": (
            "A single start-goal run is an observed case, not a universal "
            "ranking. UCS minimizes weighted travel-time cost. Greedy "
            "search uses heuristic guidance but does not guarantee "
            "an optimal route."
        ),
    }

    with (output_dir / "summary.json").open(
        "w", encoding="utf-8"
    ) as f:
        json.dump(summary, f, indent=2, allow_nan=False)

    return rows, summary


def create_charts(rows, output_dir):
    """Create comparison charts when matplotlib is installed."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return []

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    outputs = []

    metrics = [
        ("running_time", "Running time (seconds)", "running_time.png"),
        ("nodes_expanded", "Nodes expanded", "nodes_expanded.png"),
        ("nodes_generated", "Nodes generated", "nodes_generated.png"),
        ("max_frontier_size", "Maximum frontier size", "max_frontier_size.png"),
        ("path_cost", "Path cost (minutes)", "path_cost.png"),
        (
            "cost_gap_vs_ucs_percent",
            "Cost gap compared with UCS (%)",
            "cost_gap_vs_ucs.png",
        ),
    ]

    for key, label, filename in metrics:
        valid = [
            r for r in rows
            if r["found"]
            and r.get(key) is not None
            and math.isfinite(float(r[key]))
        ]

        if not valid:
            continue

        fig, ax = plt.subplots(figsize=(9, 4.5))
        ax.bar(
            [r["algorithm"] for r in valid],
            [r[key] for r in valid],
        )
        ax.set_ylabel(label)
        ax.set_title(label + " by algorithm")
        ax.tick_params(axis="x", rotation=20)
        ax.grid(axis="y", alpha=0.25)
        fig.tight_layout()

        target = output_dir / filename
        fig.savefig(target, dpi=160)
        plt.close(fig)
        outputs.append(target)

    return outputs


def write_analysis_markdown(results, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = build_comparison(results)

    lines = [
        "# OptiMap Phase II – Search Analysis",
        "",
        "## Theoretical properties",
        "",
        "| Algorithm | Complete | Optimal | Time | Space |",
        "|---|---|---|---|---|",
    ]

    for item in THEORY:
        lines.append(
            f"| {item['algorithm']} | {item['complete']} | "
            f"{item['optimal']} | {item['time_complexity']} | "
            f"{item['space_complexity']} |"
        )

    lines += [
        "",
        "## Experimental results",
        "",
        "| Algorithm | Found | Cost (min) | Gap vs UCS (%) | "
        "Generated | Expanded | Max frontier | Time (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for r in rows:
        cost = f"{r['path_cost']:.4f}" if r["found"] else "N/A"
        gap = (
            f"{r['cost_gap_vs_ucs_percent']:.2f}%"
            if r["cost_gap_vs_ucs_percent"] is not None
            else "N/A"
        )

        lines.append(
            f"| {r['algorithm']} | {r['found']} | {cost} | {gap} | "
            f"{r['nodes_generated']} | {r['nodes_expanded']} | "
            f"{r['max_frontier_size']} | {r['running_time']:.6f} |"
        )

    successful = [r for r in rows if r["found"]]
    ucs = next(
        (r for r in successful if r["algorithm"] == "UCS"),
        None,
    )

    lines += ["", "## Experimental analysis", ""]

    if ucs:
        lines.append(
            f"- UCS produced the lowest-cost reference route at "
            f"{ucs['path_cost']:.4f} minutes."
        )

    for name in ("Greedy Euclidean", "Greedy Landmark"):
        greedy_result = next(
            (r for r in successful if r["algorithm"] == name),
            None,
        )

        if greedy_result is None:
            continue

        lines.append(
            f"- {name} found a route costing "
            f"{greedy_result['path_cost']:.4f} minutes and expanded "
            f"{greedy_result['nodes_expanded']} nodes."
        )

        if greedy_result["cost_gap_vs_ucs_percent"] is not None:
            lines.append(
                f"  Its route cost was "
                f"{greedy_result['cost_gap_vs_ucs_percent']:.2f}% "
                f"above the UCS reference cost."
            )

    lines += [
        "",
        "## Interpretation",
        "",
        "- BFS minimizes the number of edges, not weighted travel time.",
        "- DFS depends on traversal order and does not guarantee an "
        "optimal route.",
        "- UCS is optimal for the positive travel-time costs in this graph.",
        "- IDS targets the shallowest goal and is not optimal for "
        "unequal edge costs.",
        "- Greedy Best-First Search prioritizes heuristic estimates. "
        "It can expand fewer nodes but does not guarantee minimum "
        "travel-time cost.",
        "- The Euclidean heuristic uses geographic-coordinate distance "
        "as guidance, while the landmark heuristic uses precomputed "
        "shortest-path distances to landmarks.",
        "- Landmark preprocessing is performed before the Greedy "
        "Landmark search timer, so its reported search runtime excludes "
        "preprocessing cost.",
        "- Runtime and frontier measurements depend on the selected "
        "start/goal pair, neighbor order, implementation, and machine.",
        "- These results describe one experiment and should not be "
        "generalized to every route.",
        "",
    ]

    target = output_dir / "analysis.md"
    target.write_text("\n".join(lines), encoding="utf-8")

    return target
