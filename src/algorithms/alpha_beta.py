
"""Alpha-Beta Pruning for OptiMap's adversarial traffic game."""
from __future__ import annotations

import math
import time

from src.problem.traffic_game import TrafficGame


def search(
    graph, start, goal, max_depth=4, disruption_budget=2,
    capture_tree=False
):
    """Run Minimax with alpha-beta pruning; returns the same decision semantics."""
    if not isinstance(max_depth, int) or max_depth < 0:
        raise ValueError("max_depth must be a nonnegative integer")

    game = TrafficGame(graph, start, goal, disruption_budget)
    started = time.perf_counter()
    stats = {
        "nodes_generated": 1,
        "nodes_expanded": 0,
        "max_pending_actions": 0,
        "max_recursion_depth": 0,
        "pruned_branches": 0,
    }
    tree = []
    next_tree_id = 0

    def add_tree_node(parent, player, label, depth, utility=None, status="expanded"):
        nonlocal next_tree_id
        if not capture_tree:
            return None
        node_id = next_tree_id
        next_tree_id += 1
        tree.append({
            "id": node_id, "parent": parent, "player": player,
            "label": label, "depth": depth,
            "utility": utility, "status": status,
        })
        return node_id

    def mark_pruned(parent_id, remaining, depth):
        if not capture_tree or parent_id is None:
            return
        for i in range(remaining):
            add_tree_node(
                parent_id, "PRUNED", "pruned", depth,
                status="pruned"
            )

    def max_node(state, depth_left, level, alpha, beta, parent_tree=None):
        stats["max_recursion_depth"] = max(stats["max_recursion_depth"], level)
        node_id = add_tree_node(
            parent_tree, "MAX",
            f"{state.current_node}\\nMAX", max_depth-depth_left
        )
        if game.is_terminal(state):
            utility = -state.accumulated_cost
            if capture_tree and node_id is not None:
                tree[node_id]["utility"] = utility
            return utility, list(state.route), state.traffic_plan
        if depth_left == 0:
            utility, path, _ = game.evaluate_horizon(state)
            if capture_tree and node_id is not None:
                tree[node_id]["utility"] = utility
            return utility, path, state.traffic_plan

        moves = game.legal_moves(state)
        if not moves:
            if capture_tree and node_id is not None:
                tree[node_id]["utility"] = -math.inf
            return -math.inf, None, state.traffic_plan

        stats["nodes_expanded"] += 1
        best_utility = -math.inf
        best_path = None
        best_plan = state.traffic_plan

        for index, (neighbor, base_cost) in enumerate(moves):
            stats["max_pending_actions"] = max(
                stats["max_pending_actions"], len(moves)-index
            )
            stats["nodes_generated"] += 1
            utility, path, plan = min_node(
                state, neighbor, base_cost, depth_left, level+1,
                alpha, beta, node_id
            )
            if utility > best_utility:
                best_utility, best_path, best_plan = utility, path, plan
            alpha = max(alpha, best_utility)
            if beta <= alpha:
                stats["pruned_branches"] += len(moves)-index-1
                mark_pruned(node_id, len(moves)-index-1, max_depth-depth_left)
                break

        if capture_tree and node_id is not None:
            tree[node_id]["utility"] = best_utility
        return best_utility, best_path, best_plan

    def min_node(state, next_node, base_cost, depth_left, level,
                 alpha, beta, parent_tree=None):
        stats["max_recursion_depth"] = max(stats["max_recursion_depth"], level)
        node_id = add_tree_node(
            parent_tree, "MIN", f"MIN traffic\\n{next_node}",
            max_depth-depth_left
        )
        stats["nodes_expanded"] += 1
        best_utility = math.inf
        best_path = None
        best_plan = state.traffic_plan
        actions = game.legal_traffic_actions(state.disruptions_remaining)

        for index, action in enumerate(actions):
            stats["max_pending_actions"] = max(
                stats["max_pending_actions"], len(actions)-index
            )
            stats["nodes_generated"] += 1
            child_state = game.apply_traffic(state, next_node, base_cost, action)
            utility, path, plan = max_node(
                child_state, depth_left-1, level+1, alpha, beta, node_id
            )
            if utility < best_utility:
                best_utility, best_path, best_plan = utility, path, plan
            beta = min(beta, best_utility)
            if beta <= alpha:
                stats["pruned_branches"] += len(actions)-index-1
                mark_pruned(node_id, len(actions)-index-1, max_depth-depth_left+1)
                break

        if capture_tree and node_id is not None:
            tree[node_id]["utility"] = best_utility
        return best_utility, best_path, best_plan

    utility, path, traffic_plan = max_node(
        game.initial_state(), max_depth, 0, -math.inf, math.inf
    )
    elapsed = time.perf_counter() - started
    found = path is not None
    projected_cost = -utility if found else math.inf
    nominal_path_cost = (
        sum(float(graph[u][v]) for u, v in zip(path, path[1:]))
        if found else math.inf
    )
    used_disruptions = sum(
        {"normal": 0, "moderate": 1, "heavy": 2}.get(item[2], 0)
        for item in traffic_plan
    )
    result = {
        "algorithm": "Alpha-Beta",
        "found": found,
        "path": path or [],
        "path_cost": float(projected_cost),
        "worst_case_estimated_cost": float(projected_cost),
        "nominal_path_cost": float(nominal_path_cost),
        "utility": float(utility),
        "traffic_plan": [
            {
                "from": u, "to": v, "traffic": name,
                "adjusted_edge_cost": float(cost),
            }
            for u, v, name, cost in traffic_plan
        ],
        "disruptions_remaining": disruption_budget - used_disruptions,
        "depth_limit": max_depth,
        "disruption_budget": disruption_budget,
        "nodes_generated": stats["nodes_generated"],
        "nodes_expanded": stats["nodes_expanded"],
        "max_frontier_size": stats["max_pending_actions"],
        "max_pending_actions": stats["max_pending_actions"],
        "max_recursion_depth": stats["max_recursion_depth"],
        "pruned_branches": stats["pruned_branches"],
        "running_time": elapsed,
    }
    if capture_tree:
        result["game_tree"] = tree
    return result
