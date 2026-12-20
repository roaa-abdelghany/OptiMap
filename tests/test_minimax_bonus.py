
import math
import unittest

from src.algorithms.minimax import search as minimax_search
from src.algorithms.alpha_beta import search as alpha_beta_search
from src.problem.traffic_game import TrafficGame


class MinimaxBonusTests(unittest.TestCase):
    def setUp(self):
        self.graph = {
            "S": {"A": 2.0, "B": 3.0},
            "A": {"S": 2.0, "C": 2.0, "G": 7.0},
            "B": {"S": 3.0, "C": 1.0, "G": 4.0},
            "C": {"A": 2.0, "B": 1.0, "G": 2.0},
            "G": {"A": 7.0, "B": 4.0, "C": 2.0},
        }

    def test_minimax_and_alpha_beta_agree(self):
        mm = minimax_search(self.graph, "S", "G", max_depth=2, disruption_budget=2)
        ab = alpha_beta_search(self.graph, "S", "G", max_depth=2, disruption_budget=2)
        self.assertEqual(mm["path"], ab["path"])
        self.assertAlmostEqual(mm["utility"], ab["utility"], places=9)
        self.assertAlmostEqual(mm["path_cost"], ab["path_cost"], places=9)
        self.assertLessEqual(ab["nodes_expanded"], mm["nodes_expanded"])

    def test_returned_route_is_valid(self):
        result = minimax_search(self.graph, "S", "G", max_depth=2, disruption_budget=2)
        self.assertTrue(result["found"])
        self.assertEqual(result["path"][0], "S")
        self.assertEqual(result["path"][-1], "G")
        for u, v in zip(result["path"], result["path"][1:]):
            self.assertIn(v, self.graph[u])

    def test_disruption_budget_is_not_exceeded(self):
        game = TrafficGame(self.graph, "S", "G", disruption_budget=2)
        state = game.initial_state()
        state = game.apply_traffic(state, "A", 2.0,
                                   next(a for a in game.legal_traffic_actions(2)
                                        if a.name == "heavy"))
        self.assertEqual(state.disruptions_remaining, 0)
        self.assertEqual([a.name for a in game.legal_traffic_actions(0)], ["normal"])

    def test_start_equals_goal(self):
        result = minimax_search(self.graph, "S", "S", max_depth=2)
        self.assertEqual(result["path"], ["S"])
        self.assertEqual(result["path_cost"], 0.0)

    def test_depth_zero_returns_normal_shortest_suffix(self):
        result = minimax_search(self.graph, "S", "G", max_depth=0)
        self.assertTrue(result["found"])
        self.assertEqual(result["path"][0], "S")
        self.assertEqual(result["path"][-1], "G")
        self.assertEqual(result["traffic_plan"], [])

    def test_alpha_beta_reports_pruning_counter(self):
        result = alpha_beta_search(
            self.graph, "S", "G", max_depth=3,
            disruption_budget=2, capture_tree=True
        )
        self.assertGreaterEqual(result["pruned_branches"], 0)
        self.assertTrue(result["game_tree"])


if __name__ == "__main__":
    unittest.main()
