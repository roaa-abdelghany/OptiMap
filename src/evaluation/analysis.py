"""Theoretical and experimental comparison utilities for Phase I."""
import csv, json, math
from pathlib import Path

THEORY = [
 {"algorithm":"BFS","complete":"Yes (finite graph)","optimal":"Yes, if all step costs equal","time_complexity":"O(V+E) graph implementation","space_complexity":"O(V)"},
 {"algorithm":"DFS","complete":"Yes on finite graph with visited set","optimal":"No","time_complexity":"O(V+E)","space_complexity":"O(V)"},
 {"algorithm":"UCS","complete":"Yes, if step costs have a positive lower bound","optimal":"Yes, for nonnegative costs","time_complexity":"O((V+E) log E) with heap","space_complexity":"O(V+E)"},
 {"algorithm":"IDS","complete":"Yes on finite graph","optimal":"Yes for equal step costs; not weighted cost","time_complexity":"O(b^d) tree-search bound","space_complexity":"O(bd) tree-search bound"},
]

def write_theoretical_comparison(output_dir):
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    path=output_dir/"theoretical_comparison.csv"
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(THEORY[0])); w.writeheader(); w.writerows(THEORY)
    return path

def build_comparison(results):
    rows=[]
    for r in results:
        rows.append({
            "algorithm":r["algorithm"],"found":bool(r["found"]),
            "path_cost":r["path_cost"],"path_edges":max(0,len(r["path"])-1),
            "nodes_generated":r["nodes_generated"],
            "nodes_expanded":r["nodes_expanded"],
            "max_frontier_size":r["max_frontier_size"],
            "running_time":r["running_time"],
        })
    return rows

def export_comparison(results,output_dir):
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    rows=build_comparison(results)
    if rows:
        with (output_dir/"comparison.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    summary={
      "experiment_count":len(rows),
      "successful_algorithms":[r["algorithm"] for r in rows if r["found"]],
      "lowest_cost_algorithm":min((r for r in rows if r["found"]),key=lambda x:x["path_cost"])["algorithm"] if any(r["found"] for r in rows) else None,
      "fastest_algorithm":min(rows,key=lambda x:x["running_time"])["algorithm"] if rows else None,
      "fewest_expansions_algorithm":min(rows,key=lambda x:x["nodes_expanded"])["algorithm"] if rows else None,
      "results":rows,
      "interpretation_note":"A single start-goal run is an observed case, not a universal ranking. BFS/IDS optimize depth only when step costs are equal; UCS optimizes weighted travel time."
    }
    with (output_dir/"summary.json").open("w",encoding="utf-8") as f:
        json.dump(summary,f,indent=2,allow_nan=False)
    return rows,summary

def create_charts(rows,output_dir):
    """Create comparison PNGs when matplotlib is installed; otherwise skip cleanly."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return []
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    outputs=[]
    metrics=[("running_time","Running time (seconds)","running_time.png"),
             ("nodes_expanded","Nodes expanded","nodes_expanded.png"),
             ("nodes_generated","Nodes generated","nodes_generated.png"),
             ("max_frontier_size","Maximum frontier size","max_frontier_size.png"),
             ("path_cost","Path cost (minutes)","path_cost.png")]
    for key,label,filename in metrics:
        valid=[r for r in rows if r["found"] and math.isfinite(float(r[key]))]
        if not valid: continue
        fig,ax=plt.subplots(figsize=(8,4.5))
        ax.bar([r["algorithm"] for r in valid],[r[key] for r in valid])
        ax.set_ylabel(label); ax.set_title(label+" by algorithm")
        ax.grid(axis="y",alpha=.25); fig.tight_layout()
        target=output_dir/filename; fig.savefig(target,dpi=160); plt.close(fig)
        outputs.append(target)
    return outputs

def write_analysis_markdown(results,output_dir):
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    rows=build_comparison(results)
    lines=["# OptiMap Phase I – Search Analysis","",
    "## Theoretical properties","",
    "| Algorithm | Complete | Optimal | Time | Space |",
    "|---|---|---|---|---|"]
    for x in THEORY:
        lines.append(f"| {x['algorithm']} | {x['complete']} | {x['optimal']} | {x['time_complexity']} | {x['space_complexity']} |")
    lines += ["","## Experimental results","",
    "| Algorithm | Found | Cost (min) | Generated | Expanded | Max frontier | Time (s) |",
    "|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        cost=f"{r['path_cost']:.4f}" if r["found"] else "N/A"
        lines.append(f"| {r['algorithm']} | {r['found']} | {cost} | {r['nodes_generated']} | {r['nodes_expanded']} | {r['max_frontier_size']} | {r['running_time']:.6f} |")
    lines += ["","## Interpretation","",
    "- BFS minimizes the number of edges in an unweighted interpretation; it does not generally minimize travel time when road costs differ.",
    "- DFS returns a route according to traversal order and does not guarantee minimum depth or minimum travel time.",
    "- UCS is the appropriate optimal uninformed method for minimizing the positive travel-time edge costs.",
    "- IDS repeats depth-limited searches and targets the shallowest goal; it is not optimal for unequal travel-time costs.",
    "- Runtime and frontier measurements depend on the selected start/goal pair, neighbor order, implementation, and machine. Do not generalize from one run.",
    ""]
    target=output_dir/"analysis.md"; target.write_text("\n".join(lines),encoding="utf-8")
    return target
