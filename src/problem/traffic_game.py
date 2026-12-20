"""Adversarial traffic game used by the OptiMap Minimax bonus.

Game order per road:
  1. MAX (route planner) chooses an unvisited neighboring location.
  2. MIN (traffic adversary) chooses a traffic level subject to a finite
     disruption-point budget.
  3. The adjusted edge cost is added and MAX chooses the next road.

The search is depth-limited in road moves. At the horizon, a shortest
normal-traffic suffix to the goal completes the route and supplies the
leaf evaluation.
"""
from __future__ import annotations

from dataclasses import dataclass
import heapq
import math
from itertools import count
from typing import Dict, Iterable, Optional, Tuple


@dataclass(frozen=True)
class TrafficAction:
    name: str
    multiplier: float
    disruption_points: int


DEFAULT_TRAFFIC_ACTIONS = (
    TrafficAction("normal", 1.0, 0),
    TrafficAction("moderate", 1.5, 1),
    TrafficAction("heavy", 2.0, 2),
)


@dataclass(frozen=True)
class GameState:
    current_node: str
    route: Tuple[str, ...]
    accumulated_cost: float
    disruptions_remaining: int
    traffic_plan: Tuple[Tuple[str, str, str, float], ...] = ()


class TrafficGame:
    """Rules and transition model for OptiMap's adversarial traffic extension."""

    def __init__(
        self,
        graph: dict,
        start: str,
        goal: str,
        disruption_budget: int = 2,
        traffic_actions: Iterable[TrafficAction] = DEFAULT_TRAFFIC_ACTIONS,
    ):
        if start not in graph:
            raise ValueError(f"Unknown start location: {start}")
        if goal not in graph:
            raise ValueError(f"Unknown goal location: {goal}")
        if not isinstance(disruption_budget, int) or disruption_budget < 0:
            raise ValueError("disruption_budget must be a nonnegative integer")
        if not graph:
            raise ValueError("graph must not be empty")

        self.graph = graph
        self.start = start
        self.goal = goal
        self.disruption_budget = disruption_budget
        self.traffic_actions = tuple(traffic_actions)
        if not self.traffic_actions:
            raise ValueError("At least one traffic action is required")
        for action in self.traffic_actions:
            if action.multiplier < 1 or not math.isfinite(action.multiplier):
                raise ValueError("Traffic multipliers must be finite and >= 1")
            if action.disruption_points < 0:
                raise ValueError("Disruption points must be nonnegative")

        self._suffix_cache = {}
        self._static_suffix_cache = {}

    def initial_state(self) -> GameState:
        return GameState(
            current_node=self.start,
            route=(self.start,),
            accumulated_cost=0.0,
            disruptions_remaining=self.disruption_budget,
        )

    def legal_moves(self, state: GameState):
        """MAX may move to an adjacent location not already in this route."""
        return sorted(
            (
                (neighbor, float(cost))
                for neighbor, cost in self.graph[state.current_node].items()
                if neighbor not in state.route
            ),
            key=lambda item: (item[1], item[0]),
        )

    def legal_traffic_actions(self, disruptions_remaining: int):
        """MIN chooses a traffic level affordable from the remaining budget.

        Heavy costs two disruption points; moderate costs one; normal costs none.
        This prevents the adversary from applying maximum disruption to every
        road without limit.
        """
        available = [
            action for action in self.traffic_actions
            if action.disruption_points <= disruptions_remaining
        ]
        # Explore the most adverse action first; this also helps alpha-beta.
        return sorted(
            available,
            key=lambda a: (-a.multiplier, -a.disruption_points, a.name),
        )

    def apply_traffic(
        self, state: GameState, next_node: str, base_cost: float,
        action: TrafficAction
    ) -> GameState:
        if next_node not in self.graph[state.current_node]:
            raise ValueError(f"No road: {state.current_node} -> {next_node}")
        if action not in self.legal_traffic_actions(state.disruptions_remaining):
            raise ValueError("Traffic action exceeds the remaining disruption budget")

        adjusted_cost = float(base_cost) * action.multiplier
        return GameState(
            current_node=next_node,
            route=state.route + (next_node,),
            accumulated_cost=state.accumulated_cost + adjusted_cost,
            disruptions_remaining=(
                state.disruptions_remaining - action.disruption_points
            ),
            traffic_plan=state.traffic_plan + ((
                state.current_node, next_node, action.name, adjusted_cost
            ),),
        )

    def is_terminal(self, state: GameState) -> bool:
        return state.current_node == self.goal

    def shortest_suffix(self, current: str, visited: Tuple[str, ...]):
        """Shortest normal-traffic path from current to goal avoiding prior nodes.

        The current node is allowed. Cached by (current, sorted blocked nodes).
        """
        blocked = tuple(sorted(set(visited) - {current}))
        key = (current, blocked)
        if key in self._suffix_cache:
            return self._suffix_cache[key]

        if current == self.goal:
            answer = ([current], 0.0)
            self._suffix_cache[key] = answer
            return answer

        serial = count()
        heap = [(0.0, next(serial), current)]
        best = {current: 0.0}
        parent = {current: None}
        blocked_set = set(blocked)

        while heap:
            cost, _, node = heapq.heappop(heap)
            if cost != best.get(node):
                continue
            if node == self.goal:
                path = []
                cursor = node
                while cursor is not None:
                    path.append(cursor)
                    cursor = parent[cursor]
                path.reverse()
                answer = (path, cost)
                self._suffix_cache[key] = answer
                return answer

            for neighbor, weight in self.graph[node].items():
                if neighbor in blocked_set:
                    continue
                candidate = cost + float(weight)
                if candidate < best.get(neighbor, math.inf):
                    best[neighbor] = candidate
                    parent[neighbor] = node
                    heapq.heappush(heap, (candidate, next(serial), neighbor))

        self._suffix_cache[key] = (None, math.inf)
        return self._suffix_cache[key]

    def evaluate_horizon(self, state: GameState):
        """Return utility and a completed route at a depth-limit leaf.

        Utility is negative estimated total travel time. The searched prefix
        includes adversarial traffic; the remaining suffix uses normal traffic.
        """
        suffix, suffix_cost = self.shortest_suffix(
            state.current_node, state.route
        )
        if suffix is None:
            return -math.inf, None, math.inf
        full_path = list(state.route) + suffix[1:]
        projected_cost = state.accumulated_cost + suffix_cost
        return -projected_cost, full_path, projected_cost
