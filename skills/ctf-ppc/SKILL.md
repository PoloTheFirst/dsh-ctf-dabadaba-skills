---
name: ctf-ppc
description: Solves Programming and Algorithmic CTF (PPC) challenges under strict time and memory limits using complexity analysis, PyPy3, C++/Rust/Go, NumPy/Numba, NetworkX, OR-Tools/PuLP/MiniZinc/PySAT, and hyperfine/py-spy profiling. Use for algorithmic, optimization, or interactive scoring tasks.
license: MIT
compatibility: python3 >= 3.10; optional pypy3, g++/clang++, rustc, go, numpy, scipy, numba, Cython, sortedcontainers, bitarray, pandas, networkx, igraph, ortools, pulp, cvxpy, minizinc, python-sat, z3-solver, hyperfine, perf, py-spy.
metadata:
  category: ppc
  version: "1.4.0"
  upstream: "CTF Tooling Atlas (MIT, authored clean-room)"
---

# CTF Programming, Algorithms & Optimization (PPC)

Algorithmic CTF challenges reward choosing the right complexity class, solver model, and I/O strategy before micro-optimizing code. Keep all interactive runs strictly inside authorized CTF instances and rate limits.

## Step 1 — Capability Probe & Problem Bounds

Handout gate: read skills/ctf-triage/references/handout-reachability-gate.md before any tool call.

```bash
for t in python3 pypy3 g++ cargo go hyperfine; do command -v "$t" && "$t" --version | head -n 1; done
```

Before writing a solver, extract from the prompt and sample I/O:
1. Input size (`N`, `M`, bit-width), time/memory limits, modulus, and interactive round budget.
2. Whether the task reduces to a known family: graph/flow, DP/meet-in-the-middle, number theory/NTT, string automaton, linear/convex/CP-SAT optimization, or online interactive search.
3. Exact wire framing (line-buffered text, binary structs, round-trip latency).

## Step 2 — Choose Runtime & Solver Paradigm

| Problem Class | Preferred Stack | Fallback |
| :--- | :--- | :--- |
| Tight loops / heavy pure Python | `PyPy3`, `Cython`, `numba` | C++ (`g++ -O3`) / Rust (`--release`) / Go |
| Numerical / matrix / FFT / signal | `numpy`, `scipy`, `Julia`, `Octave` | `C++` + custom NTT/FFT |
| Graphs, flows, matching, shortest paths | `networkx`, `igraph`, `graph-tool` | Adjacency list + Dijkstra/Dinic in C++/PyPy3 |
| Combinatorial / scheduling / grid puzzles | `OR-Tools` (CP-SAT), `MiniZinc` (`Gecode`/`Chuffed`), `z3-solver` | `PySAT` (`CaDiCaL`/`kissat`) / `clingo` |
| Linear / integer / convex optimization | `PuLP`, `cvxpy`, `SCIP` | `scipy.optimize.milp` / `linprog` |
| Large tabular / bitset / ordered queries | `sortedcontainers`, `bitarray`, `pandas` | Fenwick/Segment tree in C++/PyPy3 |

## Step 3 — Profile, Precompute & Verify

- **Complexity first:** If `N <= 10^5` with a 2 s cap, aim for `O(N log N)` rather than tuning an `O(N^2)` loop.
- **Offline precomputation:** Trade local disk/tables for runtime when input space or modulus is bounded; persist lookup tables deterministically.
- **Profile before rewriting:** Benchmark candidates with `hyperfine`, CPU hotspots with `py-spy` / `perf` / `callgrind`, and RAM peaks with `memory_profiler`.
- **Verification:** Stress-test the optimized solver against a naive brute-force oracle on 100+ randomized small inputs and boundary cases (`N=0`, `N=1`, max values, overflow edges) before running against the remote scorer.

## References

- [references/algorithms-and-optimization.md](references/algorithms-and-optimization.md) — Complexity budgets, runtime/compiler flags, solver modeling patterns (CP-SAT, LP/MIP, SAT, graphs), interactive I/O buffering, and profiling recipes.
