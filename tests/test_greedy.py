from src.problem.graph_builder import load_graph
from src.core.config import DATASET_DIR, START, GOAL
from src.algorithms.greedy import (
    greedy_euclidean,
    greedy_landmark,
)
from src.algorithms.heuristics import build_landmark_distances


def test_greedy_routes():
    locations, roads, graph = load_graph(DATASET_DIR)

    landmarks = [START, GOAL]
    landmark_distances = build_landmark_distances(
        graph, landmarks
    )

    results = [
        greedy_euclidean(graph, locations, START, GOAL),
        greedy_landmark(
            graph, START, GOAL, landmark_distances
        ),
    ]

    for result in results:
        assert result["found"]
        assert result["path"][0] == START
        assert result["path"][-1] == GOAL

        calculated_cost = sum(
            graph[u][v]
            for u, v in zip(
                result["path"], result["path"][1:]
            )
        )

        assert abs(
            calculated_cost - result["path_cost"]
        ) < 1e-6

        print(
            result["algorithm"],
            "PASSED",
            result["path_cost"]
        )


if __name__ == "__main__":
    test_greedy_routes()
