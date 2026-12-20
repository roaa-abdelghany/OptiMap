# OptiMap final run, testing and demo guide

## Clean setup (Windows PowerShell)
1. Extract `OptiMap_Phase_II_Fixed.zip`.
2. Open the extracted `OptiMap` folder in VS Code.
3. Open Terminal in that folder.
4. Create and activate an environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

## Run and test in this order
1. Dataset integrity:
   ```powershell
   python validate_foundation.py
   ```
   Expected: 5,000 locations, 9,850 roads, 19,700 directed arcs, all locations reachable.
2. Automated tests:
   ```powershell
   python -m unittest discover -s tests -v
   ```
   Expected: 15 tests pass.
3. Phase I + Greedy:
   ```powershell
   python main.py
   ```
   Creates route maps, comparison CSV/JSON and charts in `results/`.
4. A* with both heuristics and UCS correctness comparison:
   ```powershell
   python run_astar.py
   ```
   Expected: `A* correctness tests: PASSED`; outputs in `results/astar/`.
5. Hill Climbing + Simulated Annealing, 10 seeds each:
   ```powershell
   python run_member3.py
   ```
   Outputs in `results/member3/`, including run CSVs, convergence JSON and PNGs.
6. Genetic Algorithm, 10 seeds:
   ```powershell
   python -m src.evaluation.ga_experiments
   ```
   Outputs in `results/genetic_algorithm/`.
7. Minimax bonus:
   ```powershell
   python scripts/run_minimax_bonus.py --depth 4 --budget 2 --tree-demo
   ```
   Outputs in `results/minimax_bonus/`.

Run these from the project root, not from inside `src/` or `scripts/`.

## Three-minute demo outline
- 0:00–0:25: introduce OptiMap, dataset size, start and goal.
- 0:25–1:05: show Greedy and A* with both heuristics; show route maps and cost/expanded-node comparison.
- 1:05–1:45: show Hill Climbing, Simulated Annealing and GA convergence plots and 10-run summaries.
- 1:45–2:20: show the nine-algorithm comparison table and explain UCS as weighted-cost baseline.
- 2:20–3:00: show Minimax/Alpha-Beta game tree, same value and pruning result; conclude with limitations.

## Final Moodle archive
Submit one team archive containing:
- `Code/`: this complete project source, dataset, tests, requirements, README and generated result evidence.
- `Report/`: the completed final report and a one-page, filled team contribution statement.
- `Video/`: the 3-minute demo video.

Before submitting, fill every member's actual name/student ID/tasks in `docs/contribution_statement_template.md`, export the report to PDF if your instructor expects PDF, and test the extracted archive on a clean Python environment. The project description does not explicitly require a PowerPoint presentation.
