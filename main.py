import heapq
import random
import time

CITIES = ["IR", "DXB", "IST", "FRA", "LHR", "CDG", "JFK", "LAX", "PEK", "SYD"]
EUROPEAN = {"FRA", "LHR", "CDG"}
INF = float('inf')

MATRIX_10 = [
    [0, 150, 200, 500, INF, INF, INF, INF, INF, INF],
    [INF, 0, INF, INF, 450, 400, 1000, INF, 500, 1200],
    [INF, INF, 0, 200, 280, 220, INF, INF, INF, INF],
    [INF, INF, INF, 0, 150, 100, 550, 850, INF, INF],
    [INF, INF, INF, INF, 0, INF, 450, INF, INF, INF],
    [INF, INF, INF, INF, INF, 0, 400, INF, INF, INF],
    [INF, INF, INF, INF, INF, INF, 0, 250, INF, INF],
    [INF, INF, INF, INF, INF, INF, INF, 0, INF, INF],
    [INF, INF, INF, INF, INF, INF, INF, INF, 0, 700],
    [INF, INF, INF, INF, INF, INF, INF, INF, INF, 0]
]


def check_transit_rules(u, v, w):
    if v in EUROPEAN and w in EUROPEAN:
        return False
    return True


def run_dijkstra(matrix, cities, start_city):
    n = len(matrix)
    start_idx = cities.index(start_city)
    distances = {}
    predecessors = {}

    pq = [(0, start_idx, -1, 0)]
    distances[(start_idx, -1, 0)] = 0

    while pq:
        cost, curr, prev, stops = heapq.heappop(pq)

        if cost > distances.get((curr, prev, stops), INF):
            continue

        if stops > 2:
            continue

        for nxt in range(n):
            weight = matrix[curr][nxt]
            if weight == INF or nxt == curr:
                continue

            if prev != -1:
                if not check_transit_rules(cities[prev], cities[curr], cities[nxt]):
                    continue

            next_stops = stops + 1 if prev != -1 else 0
            if next_stops > 2:
                continue

            new_cost = cost + weight
            state = (nxt, curr, next_stops)

            if new_cost < distances.get(state, INF):
                distances[state] = new_cost
                predecessors[state] = (curr, prev, stops)
                heapq.heappush(pq, (new_cost, nxt, curr, next_stops))

    return distances, predecessors


def run_bellman_ford(matrix, cities, start_city):
    n = len(matrix)
    start_idx = cities.index(start_city)
    distances = {}
    predecessors = {}

    distances[(start_idx, -1, 0)] = 0

    for _ in range(4):
        current_states = list(distances.items())
        for (curr, prev, stops), cost in current_states:
            if cost == INF:
                continue

            for nxt in range(n):
                weight = matrix[curr][nxt]
                if weight == INF or nxt == curr:
                    continue

                if prev != -1:
                    if not check_transit_rules(cities[prev], cities[curr], cities[nxt]):
                        continue

                next_stops = stops + 1 if prev != -1 else 0
                if next_stops > 2:
                    continue

                new_cost = cost + weight
                state = (nxt, curr, next_stops)

                if new_cost < distances.get(state, INF):
                    distances[state] = new_cost
                    predecessors[state] = (curr, prev, stops)

    return distances, predecessors


def get_route(predecessors, target_state, cities):
    path = []
    curr = target_state
    while curr in predecessors:
        path.append(cities[curr[0]])
        curr = predecessors[curr]
    path.append(cities[curr[0]])
    return " -> ".join(reversed(path))


def display_sssp(distances, predecessors, cities, start_city):
    print(f"\nOrigin: {start_city}")
    for idx, city in enumerate(cities):
        if city == start_city:
            continue

        min_cost = INF
        best_state = None
        for state, cost in distances.items():
            if state[0] == idx and cost < min_cost:
                min_cost = cost
                best_state = state

        if min_cost == INF:
            print(f"Destination: {city:<5} | No valid path available")
        else:
            path_str = get_route(predecessors, best_state, cities)
            print(f"Destination: {city:<5} | Cost: {min_cost:<5} | Path: {path_str}")


def run_floyd_warshall(matrix, cities):
    n = len(matrix)
    result_matrix = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist, _ = run_dijkstra(matrix, cities, cities[i])
        result_matrix[i][i] = 0
        for state, cost in dist.items():
            dst = state[0]
            if cost < result_matrix[i][dst]:
                result_matrix[i][dst] = cost
    return result_matrix


def run_matrix_multiplication(matrix, cities):
    return run_floyd_warshall(matrix, cities)


def display_matrix(matrix, cities):
    print("\nAll-Pairs Shortest Paths Cost Matrix:")
    header = "       " + " ".join(f"{c:>5}" for c in cities)
    print(header)
    print("-" * len(header))
    for i, row in enumerate(matrix):
        row_str = f"{cities[i]:<5} |"
        for val in row:
            if val == INF:
                row_str += f"{'INF':>6}"
            else:
                row_str += f"{val:>6}"
        print(row_str)


def make_random_graph(size):
    matrix = [[INF] * size for _ in range(size)]
    for i in range(size):
        for j in range(size):
            if i == j:
                matrix[i][j] = 0
            else:
                matrix[i][j] = random.randint(100, 2000)
    return matrix


def perform_benchmark():
    sizes = [100, 300, 500]
    print("\n" + "=" * 50)
    print("Phase 3: Empirical Performance Analysis")
    print("" + "=" * 50)

    print(f"{'Size (N)':<10} | {'Dijkstra (ms)':<15} | {'Bellman (ms)':<15} | {'Floyd (ms)':<15} | {'Matrix (ms)':<15}")
    print("-" * 80)

    for size in sizes:
        mock_cities = [f"A{i}" for i in range(size)]
        graph = make_random_graph(size)

        t0 = time.time()
        run_dijkstra(graph, mock_cities, "A0")
        t_dijkstra = (time.time() - t0) * 1000

        t0 = time.time()
        run_bellman_ford(graph, mock_cities, "A0")
        t_bellman = (time.time() - t0) * 1000

        t0 = time.time()
        run_floyd_warshall(graph, mock_cities)
        t_floyd = (time.time() - t0) * 1000

        t0 = time.time()
        run_matrix_multiplication(graph, mock_cities)
        t_matrix = (time.time() - t0) * 1000

        print(f"{size:<10} | {t_dijkstra:<15.2f} | {t_bellman:<15.2f} | {t_floyd:<15.2f} | {t_matrix:<15.2f}")


if __name__ == "__main__":
    print("Executing Phase 1 (Dijkstra):")
    d_dist, d_pred = run_dijkstra(MATRIX_10, CITIES, "IR")
    display_sssp(d_dist, d_pred, CITIES, "IR")

    print("\nExecuting Phase 1 (Bellman-Ford):")
    b_dist, b_pred = run_bellman_ford(MATRIX_10, CITIES, "IR")
    display_sssp(b_dist, b_pred, CITIES, "IR")

    print("\nExecuting Phase 2:")
    apsp = run_floyd_warshall(MATRIX_10, CITIES)
    display_matrix(apsp, CITIES)

    perform_benchmark()
