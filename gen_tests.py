#!/usr/bin/env python3
"""Test-case generator for the knapsack solver (NOT part of the submission).

Generates deterministic (seeded) random instances plus hand-built edge
cases, as (items, W) tuples.  Used by qa_test.py.
"""

import random


def random_case(rng, n, w_max, v_max, w_min=1, v_min=1):
    W = rng.randint(0, max(1, n * w_max // 2))
    items = [(rng.randint(w_min, w_max), rng.randint(v_min, v_max))
             for _ in range(n)]
    return items, W


def edge_cases():
    """Hand-built edge cases: (items, W, description)."""
    return [
        ([], 10, "N=0"),
        ([], 0, "N=0, W=0"),
        ([(5, 10)], 0, "single item, W=0"),
        ([(5, 10)], 5, "single item fits exactly"),
        ([(5, 10)], 4, "single item does not fit"),
        ([(0, 7)], 0, "zero-weight positive value, W=0"),
        ([(0, 7), (0, 3), (5, 10)], 5, "zero-weight items + normal item"),
        ([(0, 0), (5, 10)], 5, "zero-weight zero-value item"),
        ([(3, 0), (5, 10)], 5, "zero-value item"),
        ([(10, 100), (20, 200)], 5, "all items too heavy"),
        ([(1, 1), (2, 2), (3, 3)], 6, "everything fits"),
        ([(1, 1), (2, 2), (3, 3)], 1_000_000, "W huge, everything fits"),
        ([(5, 5), (5, 5), (5, 5)], 10, "duplicate items"),
        ([(2, 3), (3, 4), (4, 5), (5, 6)], 5, "classic small case"),
        ([(10, 60), (20, 100), (30, 120)], 50, "textbook case (answer 220)"),
        ([(1, 10**9), (2, 10**9)], 2, "huge values"),
        ([(10**9, 5), (10**9, 7)], 10**9, "huge weights, W huge"),
        ([(1, 1)] * 50, 25, "50 identical tiny items"),
        ([(100, 1), (1, 100)], 100, "heavy low-value vs light high-value"),
        ([(7, 7), (7, 7), (7, 7), (7, 7)], 14, "weight == value items"),
    ]


def random_cases(seed=12345, count=500):
    """Random small/medium cases suitable for brute-force verification."""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        n = rng.randint(0, 20)
        w_max = rng.choice([5, 10, 20, 50])
        v_max = rng.choice([5, 10, 20, 50, 100])
        cases.append(random_case(rng, n, w_max, v_max))
    return cases


def medium_cases(seed=999, count=60):
    """Medium cases verified against an independent naive DP reference."""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        n = rng.randint(21, 80)
        w_max = rng.choice([10, 50, 100, 200])
        v_max = rng.choice([10, 50, 100, 1000])
        cases.append(random_case(rng, n, w_max, v_max))
    return cases


def bench_cases(seed=7):
    """Larger cases for timing benchmarks (no brute force needed)."""
    rng = random.Random(seed)
    return [
        ("small-dp", *random_case(rng, 100, 100, 100)),
        ("mid-dp", *random_case(rng, 500, 100, 100)),
        ("mitm-34", *random_case(rng, 34, 10**6, 10**6)),
        ("sparse-bigW", *random_case(rng, 200, 10**5, 10**5)),
        ("sparse-hugeW", *random_case(rng, 100, 10**6, 10**6)),
        ("many-smallW", *random_case(rng, 2000, 10, 10)),
        ("value-dp", *random_case(rng, 300, 10**5, 20)),
    ]
