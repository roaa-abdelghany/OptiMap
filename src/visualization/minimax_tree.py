"""Matplotlib visualization for a captured Minimax/Alpha-Beta game tree."""
from pathlib import Path
from collections import defaultdict

import matplotlib.pyplot as plt


PLAYER_COLORS = {
    "MAX": "#2E9D57",
    "MIN": "#D98C10",
    "PRUNED": "#9AA0A6",
}


def plot_game_tree(result, save_path=None, show=False, title=None, max_nodes=120):
    nodes = result.get("game_tree")
    if not nodes:
        raise ValueError("Result has no captured game_tree; run search(capture_tree=True)")
    nodes = nodes[:max_nodes]
    by_id = {node["id"]: node for node in nodes}
    children = defaultdict(list)
    roots = []
    for node in nodes:
        parent = node["parent"]
        if parent is None:
            roots.append(node["id"])
        elif parent in by_id:
            children[parent].append(node["id"])

    positions = {}
    leaf_counter = [0]

    def layout(node_id):
        kids = children[node_id]
        if not kids:
            x = leaf_counter[0]
            leaf_counter[0] += 1
        else:
            child_x = [layout(child) for child in kids]
            x = sum(child_x) / len(child_x)
        depth = by_id[node_id]["depth"]
        positions[node_id] = (x, -depth)
        return x

    for root in roots:
        layout(root)

    fig_width = min(22, max(9, leaf_counter[0] * 0.65))
    fig, ax = plt.subplots(figsize=(fig_width, 7))

    for parent, child_ids in children.items():
        x1, y1 = positions[parent]
        for child in child_ids:
            x2, y2 = positions[child]
            ax.plot([x1, x2], [y1, y2], color="#AAB2BD", linewidth=0.8, zorder=1)

    for node_id, node in by_id.items():
        x, y = positions[node_id]
        color = PLAYER_COLORS.get(node["player"], "#777777")
        ax.scatter([x], [y], s=180, c=color, edgecolors="white",
                   linewidths=0.8, zorder=2)
        label = node["label"].replace("\\n", "\n")
        if node.get("status") == "pruned":
            label = "PRUNED"
        if node.get("utility") is not None:
            label += f"\nU={node['utility']:.2f}"
        ax.annotate(label, (x, y), xytext=(0, 12), textcoords="offset points",
                    ha="center", va="bottom", fontsize=6)

    ax.set_title(title or f"{result.get('algorithm', 'Minimax')} Game Tree")
    ax.set_xlabel("Decision branches")
    ax.set_ylabel("Search depth")
    ax.set_yticks(sorted({p[1] for p in positions.values()}))
    ax.grid(axis="y", alpha=0.2)
    ax.axis("off")
    fig.tight_layout()

    if save_path:
        output = Path(save_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output, dpi=180, bbox_inches="tight")
    if show:
        plt.show()
    return fig, ax
