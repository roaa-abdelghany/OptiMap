"""Run all Phase II algorithms, randomized experiments, and Minimax bonus."""
import json, csv, statistics
from pathlib import Path
from src.core.config import DATASET_DIR, START, GOAL, RESULTS_DIR
from src.problem.graph_builder import load_graph
from src.problem.graph_validator import validate_dataset
from src.algorithms.heuristics import build_euclidean_heuristic, build_landmark_heuristic, build_landmark_distances
from src.algorithms.greedy import search as greedy_search
from src.algorithms.astar import search as astar_search
from src.algorithms.hill_climbing import search as hc_search
from src.algorithms.simulated_annealing import search as sa_search
from src.algorithms.genetic_algorithm import search as ga_search
from src.algorithms.bfs import search as bfs
from src.algorithms.dfs import search as dfs
from src.algorithms.ucs import search as ucs
from src.algorithms.ids import search as ids
from src.evaluation.testing import validate_result

def main():
    loc,roads,g=load_graph(DATASET_DIR); validate_dataset(loc,roads,g)
    h1=build_euclidean_heuristic(loc,GOAL,g); h2=build_landmark_heuristic(g,GOAL)
    rows=[]
    funcs=[('BFS',lambda:bfs(g,START,GOAL)),('DFS',lambda:dfs(g,START,GOAL)),('UCS',lambda:ucs(g,START,GOAL)),('IDS',lambda:ids(g,START,GOAL)),('Greedy Euclidean',lambda:greedy_search(g,START,GOAL,h1)),('Greedy Landmark',lambda:greedy_search(g,START,GOAL,h2)),('A* Euclidean',lambda:astar_search(g,START,GOAL,h1,'Euclidean')),('A* Landmark',lambda:astar_search(g,START,GOAL,h2,'Landmark'))]
    for name,fn in funcs:
        r=fn(); r['algorithm']=name; validate_result(g,r,START,GOAL); rows.append(r); print(name, r['found'],r['path_cost'],r['nodes_expanded'],r['running_time'])
    random_results={}
    for name,fn in [('Hill Climbing',hc_search),('Simulated Annealing',sa_search),('Genetic Algorithm',ga_search)]:
        runs=[]
        for seed in range(10):
            r=fn(g,START,GOAL,seed=seed+1); validate_result(g,r,START,GOAL); runs.append(r)
            print(name,'seed',seed+1,'cost',r['path_cost'],'iterations',r.get('iterations',r.get('generations')))
        costs=[x['path_cost'] for x in runs]
        random_results[name]={'runs':runs,'summary':{'runs':10,'best_cost':min(costs),'average_cost':statistics.mean(costs),'worst_cost':max(costs),'average_runtime':statistics.mean(x['running_time'] for x in runs)}}
    out=RESULTS_DIR/'phase2'; out.mkdir(parents=True,exist_ok=True)
    with (out/'deterministic_results.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['algorithm','found','path_cost','nodes_generated','nodes_expanded','max_frontier_size','running_time']); w.writeheader(); [w.writerow({k:r.get(k) for k in w.fieldnames}) for r in rows]
    with (out/'randomized_summary.json').open('w',encoding='utf-8') as f: json.dump({k:v['summary'] for k,v in random_results.items()},f,indent=2)
    print('Saved Phase II outputs to',out)
if __name__=='__main__': main()
