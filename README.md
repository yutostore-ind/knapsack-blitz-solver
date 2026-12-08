# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/yutostore-ind/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/yutostore-ind/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver for the [Make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313): one file, `main.py`, Python 3.13, standard library only, no network. It reads a batch of cases from `/input/<id>.in` and writes one maximum total value per case to `/output/<id>.out`.

## How it works

Every case meets at least one of four bounds, each with a fast exact method, so the solver picks the cheapest method per case:

- **All items fit** — the usable items' total weight is at most `W`, so the answer is their total value. This settles the 15,000-item cases instantly.
- **DP over capacities** — when `n * W` is small. A plain reverse loop
  (benchmarked faster than the map/slice form, whose per-item slice copies
  dominate).
- **DP over values** — when `n * total value` is small (e.g. values 1–4 with
  huge weights). Same loop shape with a `10**30` integer infinity.
- **Meet in the middle** — when `n <= 34` and both DPs are expensive: enumerate both halves, prune dominated pairs, binary-search the best complement.

Items that can never help are dropped first (weight above `W`, value 0). No single-item dominance pruning: for 0/1 knapsack it is unsound — an optimal solution can need a "dominated" item alongside its dominator (e.g. items (2,10), (3,5), (3,4), `W=5`: the optimum 15 needs the dominated (3,5) together with (2,10)). As a safety net for inputs outside the bounty's guarantees, an exact Pareto-frontier DP runs instead of allocating a huge table.

## Results on the public examples

| Example | Cases | Time (local) |
|---------|-------|--------------|
| ex1-brief | 1 | ~40 ms |
| ex2-brief | 2 | ~40 ms |
| ex3-edges | 9 | ~40 ms |
| p1-practice | 20 (N 80–120, W 500–800) | ~120 ms |

Correctness was also verified against independent brute-force / frontier references on stress batches mirroring every hidden-test shape: 1,500 small random cases, 15,000-item all-fit cases, N=20,000 with W=4,000 and W=60, 40 mixed cases, N=26/28/30 meet-in-the-middle cases, N=150 with W=8,000, N=500 value-kind cases, and edge cases (N=0, W=0, exact fits, zero values, W=10^18).
