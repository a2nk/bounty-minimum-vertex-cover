[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/a2nk/bounty-minimum-vertex-cover/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/a2nk/bounty-minimum-vertex-cover/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)

An exact bitmask minimum vertex cover solver for graphs with up to 40 vertices. It splits connected components, solves forests with tree dynamic programming, applies safe isolated-vertex and degree-one reductions, then searches for a maximum clique in the complement with a greedy-coloring bound. Sparse irregular graphs are relabelled by ascending degree when measurements show a benefit. The clique/color arrays are reused down the search tree to reduce allocation overhead. Exactness follows because graph independent sets are precisely cliques in the complement, and the coloring bound prunes only branches that cannot improve the incumbent. The program reads one `.in` batch from `MAKEFUN_INPUT_DIR` (default `/input`) and writes its same-stem `.out` file to `MAKEFUN_OUTPUT_DIR` (default `/output`); when no input file exists, it uses stdin/stdout.

Run public-example, I/O-contract, and brute-force differential checks with `python3 -P -s test_solver.py`. Run reproducible benchmarks with `python3 -P -s test_solver.py --bench`. Times below are best-of-five process CPU milliseconds for 64 graphs, including parsing and excluding interpreter startup.

| Graph family (N=40) | Selected solver (ms / 64) |
|---|---:|
| Random regular, d=3 | 108.35 |
| Random regular, d=5 | 102.19 |
| Random regular, d=7 | 81.55 |
| Random regular, d=9 | 67.14 |
| Random regular, d=13 | 45.35 |
| G(40, 0.15) | 36.63 |
| G(40, 0.3) | 44.24 |
| G(40, 0.5) | 30.86 |
| G(40, 0.8) | 30.32 |
| Bipartite | 22.20 |
| Trees | 8.00 |
| Planted cover | 23.54 |
| Disjoint cliques/cycles | 12.99 |
| Circulant | 19.28 |

| Slow family | Before (ms / 64) | After (ms / 64) |
|---|---:|---:|
| Random regular, d=3 | 115.80 | 108.35 |
| Random regular, d=5 | 107.06 | 102.19 |
| Random regular, d=7 | 103.77 | 81.55 |

Parse-only measurements were 3.65 ms for the practice example and 19.79 ms for the dense 64-graph batch. Tests confirmed all three public examples byte-for-byte, had zero mismatches against brute force on 132 graphs through N=20, and cross-checked N=40 regular, bipartite, planted-cover, and sparse-random samples with an independent exact reference. CPU time remains above the 50 ms target on the hardest cubic and degree-five regular batches. Built by Aanx Code.
