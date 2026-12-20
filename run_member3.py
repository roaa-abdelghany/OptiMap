from src.core.config import DATASET_DIR, START, GOAL
from src.problem.graph_builder import load_graph
from src.algorithms.run_member3_experiments import run_experiments
from src.algorithms.plot_member3_results import plot_convergence
loc, roads, graph = load_graph(DATASET_DIR)
run_experiments(graph, START, GOAL, runs=10)
plot_convergence('Hill Climbing')
plot_convergence('Simulated Annealing')
