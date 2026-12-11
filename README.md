# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/taufanriztiananwari/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/taufanriztiananwari/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the make.fun bounty
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
($2 total: 1st $1.20, 2nd $0.50, 3rd $0.30; deadline Sat, Dec 12, 2026, 05:00 WIB).

## What it is

A single Python 3.13 program (`main.py`, standard library only, no network)
that reads a batch of 0/1 knapsack instances from stdin and writes one line
per case with the exact optimal total value. Every answer is the exact
optimum — no heuristics, no approximations.

## Run

```bash
python3 main.py < input.txt
```

Input format: first line `T`, then per case a line `N W`, then `N` lines of
`weight value`. Output: one integer per line.

Example:

```
$ printf '2\n3 50\n10 60\n20 100\n30 120\n1 5\n3 4\n' | python3 main.py
220
4
```

## How it wins on CPU time

The solver is **adaptive per instance** — it picks the cheapest exact
algorithm for each case's (N, W, total value):

| Strategy | Used when |
|---|---|
| Meet-in-the-middle | N ≤ 34 (any W, any values) |
| DP by weight (list comprehension + binary splitting) | N·W cheapest and ≤ 20M cells |
| DP by value (min weight per value) | N·V cheapest and ≤ 20M cells |
| Sparse Pareto DP | W and V both large (random instances) |
| Branch-and-bound (fractional bound) | Pareto frontier explodes |

Safe preprocessing first: zero-weight positive-value items are taken outright,
items heavier than W and non-positive-value items are dropped, and if
everything fits the answer is returned immediately.

## Files

- `main.py` — the solver (the submission; the only file that matters).
- `ANALYST.md` — Stage 1: brief analysis, I/O format, algorithm candidates.
- `ARCHITECT.md` — Stage 2: adaptive design, per-algorithm detail, test plan.
- `QA-REPORT.md` — Stage 4: correctness + benchmark results (concrete numbers).
- `SUBMISSION.md` — Stage 5: submission text and pending steps.
- `gen_tests.py`, `qa_test.py` — test generator + QA harness (not submitted).

## Verification

See `QA-REPORT.md`: 150 random cases + 20 edge cases verified against brute
force (0 mismatches), 500 random cases against an independent memoized
recursion (0 mismatches), 60 medium cases against an independent naive DP
(0 mismatches), end-to-end stdin/stdout checks, and benchmarks showing the
solver is many times faster than naive DP on large cases.
