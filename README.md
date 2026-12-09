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
public examples: **100/100 (4/4)**. A plain textbook DP-capacity baseline
scores only 75/100 (it fails the huge-`W` edge cases).

## Running it

```sh
python3.13 main.py
```

The program takes no arguments and reads no standard input: it reads the
only file in `/input/` (`<id>.in`, or `$MAKEFUN_INPUT_DIR` when set) and
writes `<id>.out` to `/output/` (`$MAKEFUN_OUTPUT_DIR` when set). Input
format: first line `T`, then per case a line `N W` followed by `N` lines of
`weight value`. Output: one optimal total value per line.

## Design notes

- **Exact-weight DP, not at-most DP.** A "weight at most `t`" table cannot
  be cut off at the running total weight — entries past it go stale. Exact
  weights past the running total are genuinely unreachable, so the window
  can grow with the total and the answer is `max(dp)`.
- **One slice update per item.** Each DP step is a single list
  comprehension (`dp[w:hi] = [a if a >= b + v else b + v ...]`), the
  fastest pure-Python form measured here (faster than a two-pass form and
  than `map(max, ...)`).
- **Grouped weight classes.** When many items share a weight (e.g. the
  20,000-item, `W = 60` test), each class contributes prefix sums of its
  largest values, collapsing thousands of updates into a few hundred.
- **MITM without enumerating everything.** Frontiers stay tiny for random
  large weights, so they are built incrementally; only when value tracks
  weight closely (frontier balloons) does the solver fall back to
  enumerating and sorting all subset sums.
- **No dominance pruning.** Dropping an item dominated by another is
  unsound for 0/1 knapsack — both can belong to the optimum together
  (e.g. `(4,40)` and `(6,30)` with `W = 10` give 70, not 40).

## License

MIT — see [LICENSE](LICENSE).
