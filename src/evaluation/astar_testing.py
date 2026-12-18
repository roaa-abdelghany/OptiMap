"""Correctness and UCS-optimality tests for OptiMap A*."""
import math

from src.algorithms.ucs import search as ucs_search
from src.algorithms.astar import search as astar_search
from src.evaluation.testing import (
    calculate_path_cost,
    validate_result,
)


def _check_heuristic_values(graph, goal, heuristic, name):
    """Check basic runtime requirements; this does not prove admissibility."""
    for node in graph:
        value = float(heuristic(node))
        if not math.isfinite(value) or value < 0:
            raise AssertionError(
                f"{name}: invalid heuristic value h({node})={value}"
            )

    goal_value = float(heuristic(goal))
    if not math.isclose(goal_value, 0.0, rel_tol=1e-9, abs_tol=1e-9):
        raise AssertionError(
            f"{name}: heuristic at goal must be zero, got {goal_value}"
        )


def run_correctness_tests(graph, start, goal, heuristics, tolerance=1e-7):
    """Compare each A* heuristic run against UCS on the same problem.

    `heuristics` must be a mapping:
        {"Euclidean": callable_h, "Landmark": callable_h}

    The comparison establishes optimality for this tested start-goal instance.
    The theoretical guarantee still depends on heuristic admissibility.
    """
    ucs_result = ucs_search(graph, start, goal)
    validate_result(graph, ucs_result, start, goal)

    report = {
        "start": start,
        "goal": goal,
        "ucs_path_cost": ucs_result["path_cost"],
        "heuristics": {},
        "all_passed": True,
    }

    for name, heuristic in heuristics.items():
        _check_heuristic_values(graph, goal, heuristic, name)

        result = astar_search(
            graph,
            start,
            goal,
            heuristic=heuristic,
            heuristic_name=name,
        )
        validate_result(graph, result, start, goal)

        if result["found"] != ucs_result["found"]:
            raise AssertionError(
                f"A* ({name}) and UCS disagree about whether a route exists."
            )

        if result["found"]:
            actual_cost = calculate_path_cost(graph, result["path"])
            if not math.isclose(
                actual_cost,
                result["path_cost"],
                rel_tol=tolerance,
                abs_tol=tolerance,
            ):
                raise AssertionError(
                    f"A* ({name}) reported an incorrect path cost."
                )

            if not math.isclose(
                result["path_cost"],
                ucs_result["path_cost"],
                rel_tol=tolerance,
                abs_tol=tolerance,
            ):
                raise AssertionError(
                    f"A* ({name}) is not optimal on this instance: "
                    f"A*={result['path_cost']}, UCS={ucs_result['path_cost']}"
                )

        report["heuristics"][name] = {
            "passed": True,
            "found": result["found"],
            "astar_path_cost": result["path_cost"],
            "ucs_path_cost": ucs_result["path_cost"],
            "same_optimal_cost_as_ucs": (
                not result["found"]
                or math.isclose(
                    result["path_cost"],
                    ucs_result["path_cost"],
                    rel_tol=tolerance,
                    abs_tol=tolerance,
                )
            ),
            "nodes_generated": result["nodes_generated"],
            "nodes_expanded": result["nodes_expanded"],
            "max_frontier_size": result["max_frontier_size"],
            "running_time": result["running_time"],
        }

    # Small independent edge cases using h(n)=0. With h=0, A* must behave
    # as a cost-optimal uniform-cost search.
    zero_h = lambda _node: 0.0

    weighted_graph = {
        "S": {"A": 1.0, "B": 5.0},
        "A": {"S": 1.0, "G": 10.0},
        "B": {"S": 5.0, "G": 1.0},
        "G": {"A": 10.0, "B": 1.0},
    }
    weighted_result = astar_search(
        weighted_graph, "S", "G", zero_h, "Zero"
    )
    validate_result(weighted_graph, weighted_result, "S", "G")
    if not math.isclose(weighted_result["path_cost"], 6.0):
        raise AssertionError("A* failed the weighted shortest-path edge case.")

    same_result = astar_search(
        weighted_graph, "S", "S", zero_h, "Zero"
    )
    validate_result(weighted_graph, same_result, "S", "S")
    if same_result["path"] != ["S"] or same_result["path_cost"] != 0:
        raise AssertionError("A* failed the start-equals-goal edge case.")

    disconnected_graph = {"S": {"A": 2.0}, "A": {"S": 2.0}, "G": {}}
    disconnected_result = astar_search(
        disconnected_graph, "S", "G", zero_h, "Zero"
    )
    validate_result(disconnected_graph, disconnected_result, "S", "G")
    if disconnected_result["found"]:
        raise AssertionError("A* failed the disconnected-graph edge case.")

    report["edge_case_tests"] = {
        "weighted_route": "passed",
        "start_equals_goal": "passed",
        "unreachable_goal": "passed",
    }
    return report
