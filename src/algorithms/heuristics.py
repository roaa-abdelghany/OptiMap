"""Admissible lower-bound heuristics for the travel-time graph."""
import heapq
import math

def euclidean_heuristic(locations, node, goal):
    by_id = {x["location_id"]: x for x in locations}
    a, b = by_id[node], by_id[goal]
    return math.hypot(float(a["x_km"])-float(b["x_km"]), float(a["y_km"])-float(b["y_km"]))

def _dijkstra(graph, source):
    dist={n: math.inf for n in graph}; dist[source]=0.0
    heap=[(0.0,source)]
    while heap:
        d,u=heapq.heappop(heap)
        if d != dist[u]: continue
        for v,w in graph[u].items():
            nd=d+float(w)
            if nd < dist[v]: dist[v]=nd; heapq.heappush(heap,(nd,v))
    return dist

def build_landmark_distances(graph, landmarks):
    return {lm:_dijkstra(graph,lm) for lm in landmarks}

def landmark_heuristic(node, goal, landmark_distances):
    vals=[]
    for dist in landmark_distances.values():
        a,b=dist.get(node,math.inf),dist.get(goal,math.inf)
        if math.isfinite(a) and math.isfinite(b): vals.append(abs(a-b))
    return max(vals,default=0.0)

def build_euclidean_heuristic(locations, goal, graph=None):
    """Convert straight-line km to a safe travel-time lower bound."""
    by_id={x["location_id"]:x for x in locations}
    # A global lower bound on minutes/km makes the geometric estimate admissible.
    coords={k:(float(v["x_km"]),float(v["y_km"])) for k,v in by_id.items()}
    gx,gy=coords[goal]
    scale=0.0
    if graph:
        ratios=[]
        for u, nbrs in graph.items():
            for v, cost in nbrs.items():
                distance=math.hypot(coords[u][0]-coords[v][0],coords[u][1]-coords[v][1])
                if distance > 0: ratios.append(float(cost)/distance)
        scale=min(ratios) if ratios else 0.0
    return lambda node: math.hypot(coords[node][0]-gx,coords[node][1]-gy) * scale

def build_landmark_heuristic(graph, goal):
    # ALT landmark lower bound, using goal as the landmark.
    distances=build_landmark_distances(graph,[goal])
    return lambda node: landmark_heuristic(node,goal,distances)
