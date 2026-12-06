# PPC Algorithms, Runtimes, Solvers & Profiling Reference

## 1. Complexity Budget Quick Reference

Assuming ~`10^8` primitive operations/second in compiled C++/Rust and ~`10^7` in PyPy3 (~`2×10^6` in CPython):

| Input Scale `N` | Target Complexity | Canonical Algorithms |
| :--- | :--- | :--- |
| `N <= 20` | `O(2^N)` or `O(N · 2^N)` | Bitmask DP, backtracking with pruning, exact cover |
| `N <= 40` | `O(2^(N/2))` | Meet-in-the-middle, subset-sum split |
| `N <= 500` | `O(N^3)` | Floyd-Warshall, Gaussian elimination, Hungarian, MCMF |
| `N <= 5,000` | `O(N^2)` | Quadratic DP, bipartite matching, pairwise geometry |
| `N <= 200,000` | `O(N log N)` | Sort/sweep-line, Fenwick/Segment tree, Dijkstra, FFT/NTT, suffix array |
| `N <= 5,000,000` | `O(N)` | Two-pointers, monotonic queue/stack, KMP/Z-algorithm, linear sieve |
| `N <= 10^18` | `O(log N)` or `O(sqrt(N))` | Binary search on answer, matrix exponentiation, Pollard rho |

## 2. Compiled & Accelerated Runtimes

- **C++20 fast build:** `g++ -O3 -march=native -std=c++20 -Wall -Wextra solve.cpp -o solve`
  - Fast I/O: `std::ios::sync_with_stdio(false); std::cin.tie(nullptr);` (flush explicitly in interactive problems via `std::cout.flush()`).
- **Rust release build:** `rustc -O solve.rs -o solve` or `cargo run --release`.
- **Go:** `go build -o solve solve.go` (use `bufio.NewReaderSize` / `bufio.NewWriterSize` for large I/O).
- **PyPy3:** Often 5×–20× faster than CPython for pure-Python loops; avoid mixing heavy C-API extensions inside hot PyPy loops.
- **NumPy / SciPy / Numba / Cython:**
  - Vectorize array operations in `numpy` / `scipy` (FFT, sparse linear algebra, KD-trees, `scipy.optimize.milp`).
  - Annotate numeric loops with `@numba.njit` when CPython is required and NumPy vectorization is awkward.
  - Use `sortedcontainers` (`SortedList`/`SortedDict`) and `bitarray` for clean `O(log N)` ordered sets and SIMD-fast bitsets.
- **Batch parallelism:** `parallel -j "$(nproc)"`, `xargs -P`, or `multiprocessing.Pool` for embarrassingly parallel offline search.

## 3. Declarative Constraint & Optimization Solvers

Prefer modeling constraints declaratively over writing ad-hoc backtracking:

| Solver / Library | Best Fit | Notes |
| :--- | :--- | :--- |
| **OR-Tools (`cp_model`)** | Integer scheduling, routing, grid/logic puzzles, all-different | CP-SAT handles multi-threaded search out of the box |
| **z3-solver** | Bit-vectors, XOR/arithmetic, arrays, string constraints, custom ciphers | Ideal when combining bitwise and arithmetic constraints |
| **PuLP / cvxpy / SCIP** | Linear (LP), mixed-integer (MILP), convex optimization | Express objective + linear inequalities cleanly |
| **MiniZinc (`Gecode`/`Chuffed`)** | High-level constraint modeling portable across backends | Easy to swap solvers without rewriting the model |
| **PySAT (`CaDiCaL`/`kissat`/`CryptoMiniSat`)** | Boolean satisfiability (CNF), XOR-CNF (`CryptoMiniSat`) | Fastest for pure Boolean/combinatorial encodings |
| **clingo / Prolog** | Answer-set programming, relational logic puzzles | Concise rule-based encoding for graph/reachability puzzles |
| **networkx / igraph / graph-tool** | Max-flow, min-cut, isomorphism, shortest paths, SCC, matching | Switch from `networkx` to `igraph`/`graph-tool` or C++ above ~10^5 edges |

## 4. Interactive & Network PPC Discipline

- Use buffered socket wrappers (`pwntools` `remote()` or Python `socket.makefile()`) and inspect exact delimiters (`\n` vs `\r\n`, prompts without trailing newlines).
- Batch independent queries (pipelining) whenever the protocol allows it to beat RTT latency.
- Log transcripts cleanly (without printing per-line debug noise inside tight timing windows).
- Test locally against a mock server reproducing the exact timeout and protocol framing before touching the remote service.

## 5. Profiling & Benchmarking

```bash
# Compare two solver implementations reproducibly
hyperfine --warmup 2 'pypy3 solve_v1.py < sample.in' './solve_cpp < sample.in'

# Sample CPython hotspots without code changes
py-spy top -- python3 solve.py < large.in

# Linux native CPU profiling
perf record -g ./solve_cpp < large.in && perf report
```

## 6. Differential Verification Pattern

```python
import random
for seed in range(200):
    rng = random.Random(seed)
    case = gen_small_case(rng)
    assert solve_fast(case) == solve_bruteforce(case), f"Mismatch on seed={seed}: {case}"
```

Always confirm edge cases: empty/singleton inputs, disconnected graphs, duplicate coordinates, negative weights, integer overflow beyond 64-bit signed limits, and floating-point precision tolerance.
