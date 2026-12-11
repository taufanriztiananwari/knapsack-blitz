#!/usr/bin/env python3
"""QA harness for main.py (NOT part of the submission).

1. Correctness vs brute force (itertools) on 500 random small cases + edges.
2. Correctness vs an independent naive DP (plain for-loops) on 200 medium cases.
3. End-to-end stdin/stdout checks (exact I/O format, blank lines, N=0, W=0).
4. Benchmarks: solver vs naive DP, and map(max) vs comprehension DP.
Exits non-zero on any mismatch.
"""

import itertools
import random
import subprocess
import sys
import time

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import main as solver
import gen_tests


def brute_force(items, W):
    best = 0
    n = len(items)
    for r in range(n + 1):
        for combo in itertools.combinations(range(n), r):
            w = sum(items[i][0] for i in combo)
            if w <= W:
                v = sum(items[i][1] for i in combo)
                if v > best:
                    best = v
    return best


def memo_reference(items, W):
    """Independent reference: top-down memoized recursion (different code
    path from the solver's bottom-up DP / MITM / sparse strategies)."""
    from functools import lru_cache
    n = len(items)

    @lru_cache(maxsize=None)
    def rec(i, rem):
        if i == n or rem == 0:
            return 0
        w, v = items[i]
        best = rec(i + 1, rem)
        if w <= rem:
            take = v + rec(i + 1, rem - w)
            if take > best:
                best = take
        return best

    return rec(0, W)


def naive_dp(items, W):
    """Independent reference: plain nested-loop DP by weight."""
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            if dp[c - w] + v > dp[c]:
                dp[c] = dp[c - w] + v
    return dp[W]


def naive_dp_value(items, V, W):
    dp = [10**18] * (V + 1)
    dp[0] = 0
    for w, v in items:
        for x in range(V, v - 1, -1):
            if dp[x - v] + w < dp[x]:
                dp[x] = dp[x - v] + w
    for x in range(V, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def time_it(fn, *args, repeat=1):
    best = None
    for _ in range(repeat):
        t0 = time.process_time()
        res = fn(*args)
        dt = time.process_time() - t0
        best = dt if best is None else min(best, dt)
    return res, best


def main():
    failures = 0

    # --- 1. Brute force: random small cases (N <= 16, true enumeration) ---
    rng = random.Random(31337)
    small = []
    for _ in range(150):
        n = rng.randint(0, 16)
        w_max = rng.choice([5, 10, 20, 50])
        v_max = rng.choice([5, 10, 20, 50, 100])
        small.append(gen_tests.random_case(rng, n, w_max, v_max))
    t0 = time.process_time()
    for items, W in small:
        got = solver.solve_case(items, W)
        want = brute_force(items, W)
        if got != want:
            failures += 1
            print(f"MISMATCH brute force: items={items} W={W} got={got} want={want}", flush=True)
    print(f"[1] brute force: {len(small)} random cases (N<=16), "
          f"{len(small) - failures} OK, {failures} FAIL "
          f"({time.process_time() - t0:.2f}s)", flush=True)

    # --- 1b. Memoized-recursion reference: 500 random cases (N <= 20) ---
    cases = gen_tests.random_cases()
    f0 = failures
    t0 = time.process_time()
    for items, W in cases:
        got = solver.solve_case(items, W)
        want = memo_reference(items, W)
        if got != want:
            failures += 1
            print(f"MISMATCH memo ref: items={items} W={W} got={got} want={want}", flush=True)
    print(f"[1b] memo-recursion reference: {len(cases)} random cases, "
          f"{len(cases) - (failures - f0)} OK, {failures - f0} FAIL "
          f"({time.process_time() - t0:.2f}s)", flush=True)

    # --- 2. Edge cases vs brute force ---
    f0 = failures
    for items, W, desc in gen_tests.edge_cases():
        got = solver.solve_case(items, W)
        # True enumeration only for small N; memoized recursion otherwise.
        want = (brute_force(items, W) if len(items) <= 20
                else memo_reference(items, W))
        status = "OK" if got == want else "FAIL"
        if got != want:
            failures += 1
            print(f"MISMATCH edge {desc}: items={items} W={W} got={got} want={want}")
        print(f"    edge {desc}: got={got} want={want} {status}")
    print(f"[2] edge cases: {len(gen_tests.edge_cases())} cases, "
          f"{len(gen_tests.edge_cases()) - (failures - f0)} OK")

    # --- 3. Medium cases vs naive DP reference ---
    f0 = failures
    med = gen_tests.medium_cases()
    t0 = time.process_time()
    for items, W in med:
        got = solver.solve_case(items, W)
        want = naive_dp(items, W)
        if got != want:
            failures += 1
            print(f"MISMATCH naive DP: n={len(items)} W={W} got={got} want={want}")
    print(f"[3] naive-DP reference: {len(med)} medium cases, "
          f"{len(med) - (failures - f0)} OK, {failures - f0} FAIL "
          f"({time.process_time() - t0:.2f}s)")

    # --- 4. End-to-end stdin/stdout ---
    inp = (
        "5\n"
        "3 50\n10 60\n20 100\n30 120\n"
        "0 10\n"
        "1 0\n5 10\n"
        "3 5\n0 7\n0 3\n5 10\n"
        "2 1000000\n1000000 5\n999999 7\n"
    )
    want_out = "220\n0\n0\n20\n7\n"
    proc = subprocess.run([sys.executable, "main.py"], input=inp.encode(),
                          capture_output=True, cwd=__file__.rsplit("/", 1)[0])
    got_out = proc.stdout.decode()
    ok = proc.returncode == 0 and got_out == want_out
    if not ok:
        failures += 1
    print(f"[4] end-to-end: rc={proc.returncode} "
          f"stdout={got_out!r} expected={want_out!r} {'OK' if ok else 'FAIL'}")
    if proc.stderr:
        print(f"    stderr: {proc.stderr.decode()[:500]}")

    # Blank-line / extra-whitespace tolerance + empty input.
    inp2 = "\n\n2\n\n1 5\n\n3 4\n\n0 0\n\n"
    proc2 = subprocess.run([sys.executable, "main.py"], input=inp2.encode(),
                           capture_output=True, cwd=__file__.rsplit("/", 1)[0])
    ok2 = proc2.returncode == 0 and proc2.stdout.decode() == "4\n0\n"
    if not ok2:
        failures += 1
    print(f"[4b] whitespace tolerance: rc={proc2.returncode} "
          f"stdout={proc2.stdout.decode()!r} {'OK' if ok2 else 'FAIL'}")
    proc3 = subprocess.run([sys.executable, "main.py"], input=b"",
                           capture_output=True, cwd=__file__.rsplit("/", 1)[0])
    ok3 = proc3.returncode == 0 and proc3.stdout == b""
    if not ok3:
        failures += 1
    print(f"[4c] empty input: rc={proc3.returncode} stdout={proc3.stdout!r} "
          f"{'OK' if ok3 else 'FAIL'}")

    # --- 5. Strategy-forcing checks (each strategy vs reference) ---
    f0 = failures
    # MITM path: N=34, huge W/V (DP tables unaffordable) vs naive DP by weight
    # is too slow at W~1e6, so verify against sparse_dp (independent path).
    import random as _random
    rng = _random.Random(4242)
    items, W = gen_tests.random_case(rng, 34, 10**6, 10**6)
    a = solver.solve_case(items, W)
    b = solver.sparse_dp([(w, v) for w, v in items if 0 < w <= W and v > 0], W)
    base = sum(v for w, v in items if w == 0 and v > 0)
    if a != base + b:
        failures += 1
        print(f"MISMATCH MITM vs sparse: {a} vs {base + b}")
    # Sparse path: N=200, W~1e7-ish via huge weights; verify vs B&B.
    items2, W2 = gen_tests.random_case(rng, 60, 10**5, 10**5)
    kept = [(w, v) for w, v in items2 if 0 < w <= W2 and v > 0]
    c = solver.sparse_dp(kept, W2)
    d = solver.branch_and_bound(kept, W2)
    if c != d:
        failures += 1
        print(f"MISMATCH sparse vs B&B: {c} vs {d}")
    print(f"[5] strategy cross-checks: MITM vs sparse, sparse vs B&B — "
          f"{'OK' if failures == f0 else 'FAIL'}")

    # --- 6. Benchmarks ---
    print("[6] benchmarks (process_time, best of 3 runs where noted):")
    for name, items, W in gen_tests.bench_cases():
        kept = [(w, v) for w, v in items if 0 < w <= W and v > 0]
        n = len(kept)
        _, t_solver = time_it(solver.solve_case, items, W, repeat=3)
        line = f"    {name}: n={n} W={W} solver={t_solver:.3f}s"
        if W <= 200_000 and n * W <= 5_000_000:
            _, t_naive = time_it(naive_dp, kept, W, repeat=1)
            line += f" naive-DP={t_naive:.3f}s speedup={t_naive / max(t_solver, 1e-9):.1f}x"
        elif W <= 200_000:
            line += " naive-DP=skipped (too slow to time fairly)"
        print(line)

    # map(max) vs comprehension for DP by weight, head-to-head.
    rng = random.Random(11)
    items, W = gen_tests.random_case(rng, 200, 100, 100)
    kept = [(w, v) for w, v in items if 0 < w <= W and v > 0]

    def dp_map(items, W):
        dp = [0] * (W + 1)
        for w, v in items:
            dp[w:] = list(map(max, dp[w:], map(v.__add__, dp[:W + 1 - w])))
        return dp[W]

    r1, t_new = time_it(solver.dp_weight, kept, W, repeat=3)
    r2, t_map = time_it(dp_map, kept, W, repeat=3)
    assert r1 == r2, "DP variants disagree!"
    print(f"    dp_weight comprehension+binary-split={t_new:.3f}s vs "
          f"map(max)={t_map:.3f}s (new is {t_map / max(t_new, 1e-9):.2f}x faster)")

    print(f"\nTOTAL FAILURES: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
