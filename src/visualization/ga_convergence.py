from pathlib import Path

import matplotlib.pyplot as plt


def plot_convergence(history, save_path=None, show=False):

    if not history:
        raise ValueError("Generation history is empty.")

    generations = [
        item["generation"] for item in history
    ]

    best_costs = [
        item["best_cost"] for item in history
    ]

    average_costs = [
        item["average_cost"] for item in history
    ]

    worst_costs = [
        item["worst_cost"] for item in history
    ]

    figure, axis = plt.subplots(figsize=(10, 6))

    axis.plot(
        generations,
        best_costs,
        label="Best route cost",
    )

    axis.plot(
        generations,
        average_costs,
        label="Average route cost",
    )

    axis.plot(
        generations,
        worst_costs,
        label="Worst route cost",
    )

    axis.set_title("OptiMap - Genetic Algorithm Convergence")
    axis.set_xlabel("Generation")
    axis.set_ylabel("Travel time (minutes)")
    axis.grid(True, alpha=0.3)
    axis.legend()

    figure.tight_layout()

    if save_path is not None:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)

        figure.savefig(
            save_path,
            dpi=300,
            bbox_inches="tight",
        )

    if show:
        plt.show()

    return figure, axis
