# Knapsack Blitz — Fastest Exact 0/1 Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/maulanaf85-hub/knapsack-blitz-makefun/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/maulanaf85-hub/knapsack-blitz-makefun/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only),
written for the make.fun bounty
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).
It reads a batch of cases from `/input/<id>.in` and writes one optimal value
per case to `/output/<id>.out`.

## How it works

Every case is guaranteed to meet at least one of four bounds, and the solver
picks the cheapest exact method per case:

- **All fit** — if the usable items' total weight is at most `W`, the answer
  is their total value.
- **DP over capacities** — exact-weight DP with slice list-comprehension
  updates; items sharing a weight are grouped, so a weight class with `k`
  items costs `min(k, W // w)` updates instead of one per item.
- **DP over values** — min-weight DP over exact values, with a growing
  update window.
- **Meet in the middle** (`n ≤ 30`) — Pareto frontiers of each half built
  item by item (tiny for random large weights), falling back to
  enumerate-and-sort when the frontier balloons; `bisect` combines halves,
  including pairs that fill `W` exactly.
- A Pareto-frontier fallback covers any case that meets no bound.

Correctness was checked against brute force on thousands of small random
cases and against an independent Pareto-frontier reference on synthetic
copies of all ten hidden tests — zero mismatches. Local grading on the
public examples: **100/100 (4/4)**.
