import unittest

from src.algorithms.genetic_algorithm import search
from src.algorithms.route_utils import (
    validate_route,
    calculate_route_cost,
)


def create_test_graph():

    graph = {
        "A": {"B": 2, "C": 5},
        "B": {"A": 2, "C": 1, "D": 5},
        "C": {"A": 5, "B": 1, "D": 2, "E": 4},
        "D": {"B": 5, "C": 2, "E": 1},
        "E": {"C": 4, "D": 1},
    }

    return graph


class TestGeneticAlgorithm(unittest.TestCase):

    def setUp(self):
        self.graph = create_test_graph()
        self.start = "A"
        self.goal = "E"

    def test_finds_valid_route(self):
        result = search(
            self.graph,
            self.start,
            self.goal,
            population_size=10,
            generations=10,
            seed=42,
        )

        self.assertTrue(result["found"])

        self.assertTrue(
            validate_route(
                self.graph,
                result["path"],
                self.start,
                self.goal,
            )
        )

    def test_route_cost_is_correct(self):
        result = search(
            self.graph,
            self.start,
            self.goal,
            population_size=10,
            generations=10,
            seed=42,
        )

        actual_cost = calculate_route_cost(
            self.graph,
            result["path"],
        )

        self.assertAlmostEqual(
            result["path_cost"],
            actual_cost,
        )

    def test_result_has_required_fields(self):
        result = search(
            self.graph,
            self.start,
            self.goal,
            population_size=10,
            generations=5,
            seed=10,
        )

        required_fields = {
            "algorithm",
            "found",
            "path",
            "path_cost",
            "nodes_generated",
            "nodes_expanded",
            "max_frontier_size",
            "running_time",
        }

        self.assertTrue(required_fields.issubset(result.keys()))

    def test_generation_history_length(self):
        number_of_generations = 7

        result = search(
            self.graph,
            self.start,
            self.goal,
            population_size=10,
            generations=number_of_generations,
            seed=20,
        )

        self.assertEqual(
            len(result["generation_history"]),
            number_of_generations,
        )

    def test_same_seed_reproduces_route_and_cost(self):
        first = search(
            self.graph,
            self.start,
            self.goal,
            population_size=10,
            generations=10,
            seed=123,
        )

        second = search(
            self.graph,
            self.start,
            self.goal,
            population_size=10,
            generations=10,
            seed=123,
        )

        self.assertEqual(first["path"], second["path"])
        self.assertEqual(first["path_cost"], second["path_cost"])


if __name__ == "__main__":
    unittest.main()
