# OptiMap – Phase I + Phase II + Minimax Bonus

OptiMap models the supplied 5,000-location, 9,850-road network as a positive-weight undirected graph. Phase I implements BFS, DFS, UCS and IDS. Phase II adds Greedy Best-First Search with two heuristics, A* with two heuristics, Hill Climbing, Simulated Annealing and Genetic Algorithm. Minimax with Alpha-Beta pruning is an additional 3% bonus experiment.

## 1. Setup
Use Python 3.9+ (3.10/3.11 recommended). From this folder:

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Validate dataset and run Phase I + Greedy
```bash
python validate_foundation.py
python main.py
```
This runs BFS, DFS, UCS, IDS, Greedy Euclidean and Greedy Landmark, validates paths and writes route maps and comparison outputs under `results/`.

## 3. Run A* with both heuristics
```bash
python run_astar.py
```
This writes `results/astar/astar_results.csv`, JSON, correctness checks and route maps. The runner compares both A* path costs with UCS. The Euclidean heuristic is deliberately a conservative lower bound in minutes; the landmark heuristic uses ALT distance differences.

## 4. Run Hill Climbing and Simulated Annealing experiments (10 seeds)
```bash
python run_member3.py
```
Outputs: `results/member3/*_runs.csv`, convergence JSON and PNG plots.

## 5. Run Genetic Algorithm experiments (10 seeds)
```bash
python -m src.evaluation.ga_experiments
```
Outputs: `results/genetic_algorithm/ga_runs.csv`, `ga_summary.json`, `ga_results.json`, and `ga_convergence.png`.

## 6. Run Minimax bonus
```bash
python scripts/run_minimax_bonus.py --depth 4 --budget 2 --tree-demo
```
Outputs are saved under `results/minimax_bonus/`. The bonus models alternating MAX route-planner and MIN traffic-adversary decisions with a finite disruption budget. It is a bounded-depth adversarial model, not a prediction of real-time traffic.

## 7. Run automated tests
```bash
python -m unittest discover -s tests -v
PYTHONPATH=. python tests/test_greedy.py
```

## 8. One-command Phase II batch (optional)
```bash
python run_all_phase2.py
```
This runs the four Phase I baselines, Greedy and A* configurations, then 10 seeds each for Hill Climbing, Simulated Annealing and GA. It writes consolidated outputs under `results/phase2/`. Minimax remains a separate bonus command above.

## 9. Run all experiments
Run sections 2–6 in order. The final outputs are stored in `results/`; do not edit result values manually. Keep the generated CSV/JSON and figures from the final clean run.

## Measurement notes and limitations
- Road weights are travel time in minutes; all returned routes must use existing graph edges.
- BFS and IDS optimize depth, not weighted travel time. DFS is not optimal. UCS is the weighted-cost baseline.
- Greedy is not guaranteed optimal. A* optimality depends on heuristic admissibility; the Euclidean lower-bound and landmark estimates are checked against UCS on the configured instance.
- Hill Climbing, Simulated Annealing and GA are stochastic; results should be reported over at least 10 independent seeds with best/mean/worst cost and runtime.
- Minimax uses a bounded search depth and disruption budget; explain these assumptions in the report.

## Main folders
`dataset/` input data; `src/` algorithms and utilities; `tests/` tests; `docs/` report material; `results/` generated evidence.

## Final submission checklist
- `docs/OptiMap_Final_Technical_Report.docx` and `docs/report.md`: updated technical report.
- `docs/contribution_statement.docx` and `.md`: team roles across both phases.
- `results/`: generated CSV/JSON evidence, route maps, convergence plots, and comparison chart.
- `VIDEO_DEMO_TO_RECORD.txt`: required demo-video content checklist.

Before uploading, record the actual 3-minute team demo and place it in this project folder as `demo_video.mp4`. The video is intentionally not fabricated or included. The project archive excludes virtual environments and Git metadata; install dependencies using `pip install -r requirements.txt`.
