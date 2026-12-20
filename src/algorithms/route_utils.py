"""Valid route construction and neighborhood operators for local search."""
import heapq, math, random

def calculate_route_cost(graph, route):
    if not route or len(route)<2: raise ValueError("Route must contain at least two nodes.")
    total=0.0
    for u,v in zip(route,route[1:]):
        if u not in graph or v not in graph[u]: raise ValueError(f"No road exists between {u} and {v}")
        w=float(graph[u][v])
        if not math.isfinite(w) or w<=0: raise ValueError("Road costs must be positive and finite.")
        total+=w
    return total

def validate_route(graph,route,start,goal):
    return bool(isinstance(route,(list,tuple)) and len(route)>=2 and route[0]==start and route[-1]==goal and len(route)==len(set(route)) and all(u in graph and v in graph[u] for u,v in zip(route,route[1:])))

def _randomized_shortest_path(graph,start,goal,rng,forbidden=None,noise=0.18):
    forbidden=set(forbidden or ()); forbidden.discard(start); forbidden.discard(goal)
    dist={start:0.0}; parent={}; heap=[(0.0,start)]
    while heap:
        d,u=heapq.heappop(heap)
        if d!=dist[u]: continue
        if u==goal:
            path=[goal]
            while path[-1]!=start: path.append(parent[path[-1]])
            return path[::-1]
        for v,w0 in graph[u].items():
            if v in forbidden: continue
            # Small seeded perturbation generates diverse, still valid candidate routes.
            w=float(w0)*(1.0+rng.random()*noise)
            nd=d+w
            if nd<dist.get(v,math.inf): dist[v]=nd; parent[v]=u; heapq.heappush(heap,(nd,v))
    return None

def generate_initial_route(graph,start,goal,rng=None):
    rng=rng or random.Random()
    route=_randomized_shortest_path(graph,start,goal,rng,noise=0.65)
    if route is None: raise ValueError(f"No valid route found between {start} and {goal}")
    return route

def generate_neighbor(graph,route,rng=None,max_attempts=12):
    rng=rng or random.Random()
    if not isinstance(route,(list,tuple)) or len(route)<4: return None
    n=len(route)
    for _ in range(max_attempts):
        i=rng.randrange(0,n-2); j=rng.randrange(i+2,n)
        # Preserve the prefix/suffix and find a different valid connection.
        left,right=route[i],route[j]
        forbidden=set(route[:i]); forbidden.update(route[j+1:])
        forbidden.update(route[i+1:j])
        alt=_randomized_shortest_path(graph,left,right,rng,forbidden,noise=0.25)
        if not alt or len(alt)<2: continue
        candidate=list(route[:i])+alt+list(route[j+1:])
        if candidate!=list(route) and validate_route(graph,candidate,route[0],route[-1]): return candidate
    return None

def generate_neighbors(graph,route,rng=None,count=10):
    rng=rng or random.Random(); found=[]; seen=set()
    for _ in range(max(count*8,count)):
        candidate=generate_neighbor(graph,route,rng)
        if candidate is not None and tuple(candidate) not in seen:
            seen.add(tuple(candidate)); found.append(candidate)
            if len(found)>=count: break
    return found
