import math, heapq
from itertools import count
from src.core.result_schema import REQUIRED_RESULT_KEYS

def calculate_path_cost(graph,path):
    total=0.0
    for u,v in zip(path,path[1:]):
        if u not in graph or v not in graph[u]:
            raise AssertionError(f"Invalid road: {u} -> {v}")
        total+=float(graph[u][v])
    return total

def validate_path(graph,path,start,goal):
    if not path: raise AssertionError("Successful result has an empty path.")
    if path[0]!=start: raise AssertionError(f"Wrong path start: {path[0]}")
    if path[-1]!=goal: raise AssertionError(f"Wrong path goal: {path[-1]}")
    for n in path:
        if n not in graph: raise AssertionError(f"Unknown location: {n}")
    for u,v in zip(path,path[1:]):
        if v not in graph[u]: raise AssertionError(f"Nonexistent road: {u}->{v}")
    return True

def validate_result(graph,result,start,goal,tol=1e-7):
    missing=set(REQUIRED_RESULT_KEYS)-set(result)
    if missing: raise AssertionError(f"Missing result fields: {sorted(missing)}")
    for key in ("nodes_generated","nodes_expanded","max_frontier_size"):
        x=result[key]
        if not isinstance(x,int) or isinstance(x,bool) or x<0:
            raise AssertionError(f"{key} must be a nonnegative integer")
    elapsed=float(result["running_time"])
    if not math.isfinite(elapsed) or elapsed<0:
        raise AssertionError("running_time must be finite and nonnegative")
    if result["found"]:
        validate_path(graph,result["path"],start,goal)
        actual=calculate_path_cost(graph,result["path"])
        if not math.isclose(actual,float(result["path_cost"]),rel_tol=tol,abs_tol=tol):
            raise AssertionError(f"Path cost mismatch: reported={result['path_cost']}, actual={actual}")
        if result["nodes_generated"]<1: raise AssertionError("Successful search generated no start state")
    else:
        if result["path"]: raise AssertionError("Failed result must have empty path")
        if not math.isinf(float(result["path_cost"])):
            raise AssertionError("Failed result must have infinite path_cost")
    return True

def reference_shortest_path_cost(graph,start,goal):
    """Independent test oracle for checking UCS's minimum weighted cost."""
    serial=count(); heap=[(0.0,next(serial),start)]; best={start:0.0}
    while heap:
        cost,_,node=heapq.heappop(heap)
        if cost!=best.get(node): continue
        if node==goal: return cost
        for nxt,w in graph[node].items():
            candidate=cost+float(w)
            if candidate<best.get(nxt,math.inf):
                best[nxt]=candidate; heapq.heappush(heap,(candidate,next(serial),nxt))
    return math.inf

def run_edge_case_tests(search_functions):
    graph={"S":{"A":1.0,"B":5.0},"A":{"S":1.0,"G":10.0},
           "B":{"S":5.0,"G":1.0},"G":{"A":10.0,"B":1.0}}
    report={}
    for name,fn in search_functions.items():
        r=fn(graph,"S","G"); validate_result(graph,r,"S","G")
        report[name]={"found":r["found"],"path_cost":r["path_cost"],
                      "path_length_edges":len(r["path"])-1}
    if not math.isclose(search_functions["UCS"](graph,"S","G")["path_cost"],6.0):
        raise AssertionError("UCS failed weighted optimality test.")
    for name,fn in search_functions.items():
        r=fn(graph,"S","S"); validate_result(graph,r,"S","S")
        if r["path"]!=["S"] or r["path_cost"]!=0: raise AssertionError(f"{name}: start=goal failed")
    disconnected={"S":{"A":1.0},"A":{"S":1.0},"G":{}}
    for name,fn in search_functions.items():
        r=fn(disconnected,"S","G"); validate_result(disconnected,r,"S","G")
        if r["found"]: raise AssertionError(f"{name}: disconnected test failed")
    return report
