# OptiMap – Problem Modeling (Phase I)

## Problem definition

OptiMap is a city route-planning problem. Given a road-network map, a starting location, and a destination, the system searches for a connected route. The primary optimization objective for cost-based search is to minimize total travel time.

## State-space representation

- A state is one unique city location/intersection identified by `location_id`.
- The complete state space is the set of all location IDs in `dataset/locations.json`.
- The current dataset contains 5,000 unique states.

## Initial state

The default initial state is `N0001`, configured as `START` in `src/core/config.py`. It can be overridden from the command line.

## Goal state

The default goal state is `N5000`, configured as `GOAL` in `src/core/config.py`. It can be overridden from the command line.

## Actions

From a current location, an action is to move to one of its directly connected neighboring locations. The available actions are the keys in `graph[current_location]`. A move is permitted only when a road connects the two locations.

## Transition model

The transition function maps the current location and a selected adjacent location to that neighboring location. The graph is undirected: each road is represented in both directions.

## Step cost

The cost of moving between two adjacent locations is the road's `travel_time_min` value, measured in minutes. All dataset road costs are positive. The total path cost is the sum of the costs of consecutive road segments.

## Graph representation

- Vertices/nodes: 5,000 locations.
- Undirected edges/roads: 9,850.
- Directed adjacency entries after inserting both directions: 19,700.
- Representation: adjacency dictionary, `graph[u][v] = travel_time_min`.
- Coordinates: each location stores `x_km` and `y_km` for visualization.

## Dataset validation

The included validation checks the expected number of locations and roads, unique location IDs, valid road endpoints, positive costs, correct two-way graph construction, and reachability of all 5,000 locations from the first location.

## Modeling assumptions

1. The road network is static during one search.
2. Each road has a fixed travel-time cost.
3. Every listed road is available and can be traversed in either direction.
4. The vehicle can move only along listed road connections.
5. Traffic changes and time-dependent road conditions are outside this Phase I model.
6. The search objective for UCS is minimum total travel time.
7. BFS and IDS are evaluated by their search-depth behavior; with unequal road costs, they do not generally minimize travel time.
8. DFS is evaluated as a traversal strategy and does not guarantee an optimal route.
