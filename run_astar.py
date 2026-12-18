"""Standalone runner for Member 2's A* experiments."""
import argparse

from src.core.config import GOAL, START
from src.evaluation.astar_experiments import run_astar_experiments


def main():
    parser = argparse.ArgumentParser(
        description="Run OptiMap A* with Euclidean and Landmark heuristics."
    )
    parser.add_argument("--start", default=START, help="Starting location ID")
    parser.add_argument("--goal", default=GOAL, help="Destination location ID")
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display the route maps while generating them.",
    )
    args = parser.parse_args()

    run_astar_experiments(
        start=args.start,
        goal=args.goal,
        show=args.show,
    )


if __name__ == "__main__":
    main()
