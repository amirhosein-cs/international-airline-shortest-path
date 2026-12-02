# International Airline Shortest-Path Routing

A pure Python shortest-path routing project that finds low-cost flight routes between 10 international cities while enforcing airline transit constraints.

## Overview

This project implements shortest-path algorithms for an international airline routing problem.

The system uses a fixed set of 10 cities and a hardcoded cost matrix representing available flight connections. It calculates the cheapest valid routes while enforcing two aviation constraints:

- A passenger cannot transit through two European airports consecutively.
- A journey may contain at most 2 stops.

The project demonstrates how additional route constraints can be handled by expanding the graph state beyond a simple city-based representation.

---

## Cities and Flight Network

The project uses the following 10 cities:

```text
IR, DXB, IST, FRA, LHR, CDG, JFK, LAX, PEK, SYD
```

The flight network is represented by a hardcoded `10 × 10` cost matrix.

A value of `INF` represents an unavailable direct connection.

The matrix contains positive flight costs and is used as the input for the routing algorithms.

---

## Constraints Enforced

### 1. No Consecutive European Transit Airports

The following airports are considered European:

```python
EUROPEAN = {"FRA", "LHR", "CDG"}
```

A route is rejected when the passenger would transit through two European airports consecutively.

This rule is implemented by:

```python
check_transit_rules(u, v, w)
```

The function examines the previous airport, current airport, and next airport before allowing a transition.

### 2. Maximum of 2 Stops

A journey may contain at most 2 stops.

States that would require more than 2 stops are pruned during the search.

This restriction is enforced directly by the routing algorithms through the `stops` component of the state.

---

## Expanded State Space

A standard shortest-path algorithm normally represents a state using only the current vertex:

```text
current_city
```

That is not sufficient for this problem because the validity of the next transition depends on the route history.

The algorithms therefore use the following state representation:

```text
(current_city, previous_city, stops_so_far)
```

This allows the algorithm to distinguish between two paths that reach the same city but have different:

- previous airports,
- numbers of stops,
- possible next transitions.

With `V` cities and up to 2 stops, the effective state space can contain up to:

```text
V × V × 3
```

state combinations.

For the 10-city example:

```text
10 × 10 × 3 = 300
```

possible state combinations exist before unreachable or invalid states are removed.

This state-space expansion is the core design feature of the project.

---

## Algorithms Implemented

### Phase 1 — Single-Source Shortest Paths

Phase 1 calculates the cheapest valid routes from:

```text
IR
```

to every other city.

Both algorithms operate on the expanded state representation.

### Dijkstra

The project implements a Dijkstra-style shortest-path search using Python's `heapq` module.

The priority queue stores entries in the form:

```text
(cost, current_city, previous_city, stops)
```

The implementation uses lazy deletion: outdated priority-queue entries are skipped when they are popped.

For a standard graph, Dijkstra with a binary heap has a typical complexity of:

```text
O((V + E) log V)
```

For this project, the effective graph is the expanded state graph, so the practical complexity depends on the number of expanded states and transitions.

### Bellman-Ford

The project also implements Bellman-Ford-style iterative relaxation over the expanded state space.

The implementation performs up to 4 relaxation rounds while respecting the maximum-stop constraint.

For a standard graph, Bellman-Ford has the complexity:

```text
O(V · E)
```

Again, the effective graph in this project is the expanded state graph rather than the original 10-city graph.

---

## Phase 2 — All-Pairs Shortest Paths

Phase 2 produces a cost matrix containing the shortest valid cost between every pair of cities.

The main function is:

```python
run_floyd_warshall(matrix, cities)
```

### Important Implementation Note

Despite its name, `run_floyd_warshall()` does **not currently implement the classical Floyd-Warshall dynamic-programming algorithm**.

Instead, it runs the project's Dijkstra-based shortest-path routine once for every source city:

```text
For each source city:
    Run Dijkstra
    Store the best cost to every destination
```

Therefore, the current implementation should be understood as an **all-pairs shortest-path computation using repeated single-source searches**, rather than a true Floyd-Warshall implementation.

The resulting matrix is displayed by:

```python
display_matrix(matrix, cities)
```

### Matrix Multiplication

The project also contains:

```python
run_matrix_multiplication(matrix, cities)
```

However, this function currently delegates directly to:

```python
run_floyd_warshall(matrix, cities)
```

It does **not** contain an independent matrix-multiplication implementation.

Consequently, the current project should not be interpreted as providing independent implementations of Floyd-Warshall and matrix multiplication.

---

## Complexity and State-Space Considerations

The original flight network contains only 10 cities, but the routing constraints require additional state information.

The effective state is:

```text
(current_city, previous_city, stops_so_far)
```

With `V` original cities and at most 2 stops:

```text
O(V² × 3) = O(V²)
```

possible states can exist.

This expansion is necessary because the algorithm cannot determine whether a transition is valid from the current city alone.

For example, arriving at the same city with different previous airports can produce different valid or invalid next transitions.

The project therefore demonstrates an important graph-algorithm concept: **when edge validity depends on path history, the original graph may need to be transformed into a larger state-space graph.**

---

## Results / Example Output

### Dijkstra

Running the program from `IR` produces the following shortest valid routes:

```text
Origin: IR
Destination: DXB   | Cost: 150   | Path: IR -> DXB
Destination: IST   | Cost: 200   | Path: IR -> IST
Destination: FRA   | Cost: 400   | Path: IR -> IST -> FRA
Destination: LHR   | Cost: 480   | Path: IR -> IST -> LHR
Destination: CDG   | Cost: 420   | Path: IR -> IST -> CDG
Destination: JFK   | Cost: 820   | Path: IR -> IST -> CDG -> JFK
Destination: LAX   | Cost: 1250  | Path: IR -> IST -> FRA -> LAX
Destination: PEK   | Cost: 650   | Path: IR -> DXB -> PEK
Destination: SYD   | Cost: 1350  | Path: IR -> DXB -> SYD
```

### Bellman-Ford

Bellman-Ford produces the same shortest valid routes for the provided 10-city network:

```text
Origin: IR
Destination: DXB   | Cost: 150   | Path: IR -> DXB
Destination: IST   | Cost: 200   | Path: IR -> IST
Destination: FRA   | Cost: 400   | Path: IR -> IST -> FRA
Destination: LHR   | Cost: 480   | Path: IR -> IST -> LHR
Destination: CDG   | Cost: 420   | Path: IR -> IST -> CDG
Destination: JFK   | Cost: 820   | Path: IR -> IST -> CDG -> JFK
Destination: LAX   | Cost: 1250  | Path: IR -> IST -> FRA -> LAX
Destination: PEK   | Cost: 650   | Path: IR -> DXB -> PEK
Destination: SYD   | Cost: 1350  | Path: IR -> DXB -> SYD
```

### All-Pairs Cost Matrix

Phase 2 produces the following shortest-path cost matrix for the provided network:

```text
          IR   DXB   IST   FRA   LHR   CDG   JFK   LAX   PEK   SYD
------------------------------------------------------------------
IR    |     0   150   200   400   480   420   820  1250   650  1350
DXB   |   INF     0   INF   INF   450   400   800  1050   500  1200
IST   |   INF   INF     0   200   280   220   620   870   INF   INF
FRA   |   INF   INF   INF     0   150   100   500   750   INF   INF
LHR   |   INF   INF   INF   INF     0   INF   450   700   INF   INF
CDG   |   INF   INF   INF   INF   INF     0   400   650   INF   INF
JFK   |   INF   INF   INF   INF   INF   INF     0   250   INF   INF
LAX   |   INF   INF   INF   INF   INF   INF   INF     0   INF   INF
PEK   |   INF   INF   INF   INF   INF   INF   INF   INF     0   700
SYD   |   INF   INF   INF   INF   INF   INF   INF   INF   INF     0
```

`INF` indicates that no valid route was found under the implemented constraints.

---

## Benchmark

Phase 3 contains an empirical performance benchmark for graph sizes:

```text
100, 300, 500
```

The benchmark generates dense random positive-weight graphs using:

```python
make_random_graph(size)
```

and measures:

- Dijkstra
- Bellman-Ford
- the project's all-pairs routine
- `run_matrix_multiplication()`

### Current Benchmark Status

The benchmark is included in the source code, but the provided execution did not produce completed timing rows for the tested sizes.

Therefore, no fabricated timing values are included in this README.

The benchmark output format is:

```text
Size (N)   | Dijkstra (ms)   | Bellman (ms)    | Floyd (ms)      | Matrix (ms)
--------------------------------------------------------------------------------
```

Exact results depend on the machine, Python version, system load, and randomly generated graph.

### Benchmark Interpretation

For the standard algorithms, Dijkstra is generally expected to perform better than Bellman-Ford on positive-weight graphs because the heap allows the algorithm to repeatedly select the currently cheapest state instead of performing repeated full relaxation passes.

The project also labels two benchmark columns as `Floyd` and `Matrix`, but these names should be interpreted carefully:

- The current `run_floyd_warshall()` function performs repeated Dijkstra searches rather than classical Floyd-Warshall.
- The current `run_matrix_multiplication()` function directly calls `run_floyd_warshall()`.

Therefore, the current benchmark does **not** provide a genuine experimental comparison between independent Dijkstra, Bellman-Ford, Floyd-Warshall, and matrix-multiplication implementations.

---

## How to Run

### Requirements

- Python 3.x
- No external packages
- Python standard library only

The project uses:

```python
import heapq
import random
import time
```

### Run

From the project directory:

```bash
python main.py
```

The project was tested with Python 3.11.

The JetBrains project configuration may contain a Python 3.11 interpreter reference in `misc.xml`.

---

## Project Structure

```text
.
├── main.py
├── README.md
├── .gitignore
└── Project-Report-Amirhossein-Heydari.pdf
```

### `main.py`

Contains the complete Python implementation, including:

- city and flight-network definitions,
- transit-rule validation,
- expanded-state shortest-path search,
- Dijkstra,
- Bellman-Ford,
- route reconstruction,
- all-pairs cost computation,
- matrix display,
- random graph generation,
- performance benchmarking.

### `Project-Report-Amirhossein-Heydari.pdf`

Contains the project's Persian-language theoretical report, including algorithmic analysis and benchmark discussion.

### `.idea/`

JetBrains/PyCharm project configuration files are intentionally excluded from version control through `.gitignore`.

They are development-environment files and are not required for the program's logic.

---

## Known Limitations

- The city list and flight cost matrix are hardcoded.
- The European airport set is hardcoded.
- The maximum number of stops is hardcoded to 2.
- There is no graph input from a file or command-line interface.
- `run_floyd_warshall()` is named after Floyd-Warshall but currently performs repeated Dijkstra searches.
- `run_matrix_multiplication()` currently delegates to `run_floyd_warshall()` and is not an independent matrix-multiplication implementation.
- The benchmark uses random dense graphs.
- The random graph generator is unseeded.
- Benchmark timing is performed only once per algorithm and graph size.
- The benchmark was not completed for all requested sizes in the provided execution.
- The current benchmark therefore should be treated as an experimental component rather than a rigorous performance study.

---

## License

This project is intended to be released under the MIT License.

A license file should be added if the repository is formally distributed under the MIT License.

---

## Author

**Amirhossein Heydari**

Computer Science Student  
University of Kashan