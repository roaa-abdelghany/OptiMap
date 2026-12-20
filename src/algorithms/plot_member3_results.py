
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


RESULTS_DIR = Path("results/member3")


def plot_convergence(algorithm_name):

    filename = (
        algorithm_name.lower().replace(" ", "_")
        + "_convergence.json"
    )

    path = RESULTS_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    histories = list(data.values())

    # Pad shorter runs using their last best cost.
    max_length = max(len(history) for history in histories)

    padded = []

    for history in histories:

        if not history:
            continue

        padded_history = history + [
            history[-1]
        ] * (max_length - len(history))

        padded.append(padded_history)

    if not padded:
        raise ValueError("No convergence data available.")

    average_history = np.mean(padded, axis=0)

    plt.figure(figsize=(10, 6))

    for index, history in enumerate(padded):
        plt.plot(
            history,
            alpha=0.25,
            label="Individual runs" if index == 0 else None
        )

    plt.plot(
        average_history,
        linewidth=2.5,
        label="Average best-so-far cost"
    )

    plt.xlabel("Iteration")
    plt.ylabel("Best Travel Time (minutes)")

    plt.title(
        f"{algorithm_name} Convergence"
    )

    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    output = RESULTS_DIR / (
        algorithm_name.lower().replace(" ", "_")
        + "_convergence.png"
    )

    plt.savefig(output, dpi=300)
    plt.close()

    print(f"Saved: {output}")


if __name__ == "__main__":

    plot_convergence("Hill Climbing")
    plot_convergence("Simulated Annealing")
