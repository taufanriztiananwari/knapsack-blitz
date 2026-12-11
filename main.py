#!/usr/bin/env python3
"""0/1 Knapsack Blitz — exact solver, Python 3.13, standard library only.

Reads a batch of 0/1 knapsack instances from stdin:
    first line: T
    per case:   a line with N and W, then N lines of weight and value
Writes one line per case: the maximum achievable total value within capacity W.

The solver is adaptive per instance: it picks the cheapest exact algorithm
for the given (N, W, total value) — meet-in-the-middle for small N, DP by
weight or by value when the table is affordable, sparse Pareto DP for large
W and V, with branch-and-bound as an exact fallback.  Every answer is the
exact optimum; no heuristics or approximations are used anywhere.
"""

import sys
from bisect import bisect_right

# Cost ceiling (N * table size) for the dense DP strategies.  Above this,
# the sparse Pareto DP / branch-and-bound is normally far faster on
# random instances, and dense DP stops being competitive on CPU time.
_DP_COST_CAP = 20_000_000
# Maximum number of Pareto states before sparse DP gives up to B&B.
_SPARSE_CAP = 400_000
# N at or below which meet-in-the-middle beats every DP variant.
_MITM_MAX_N = 34


class _TooBig(Exception):
    """Raised by sparse_dp when the Pareto frontier exceeds _SPARSE_CAP."""


def _binary_split(items):
    """Replace k identical (weight, value) items by O(log k) pseudo-items
    with weights/values 1, 2, 4, ... x (w, v).  Exact: any count 0..k of
    the original item can be formed from the pseudo-items, and vice versa.
    Speeds up the dense DPs a lot when many items share (w, v)."""
    from collections import Counter
    out = []
    for (w, v), k in Counter(items).items():
        p = 1
        while k > 0:
            take = p if p < k else k
            out.append((w * take, v * take))
            k -= take
            p *= 2
    return out


def dp_weight(items, W):
    """DP by weight. dp[c] = best value with capacity exactly c (<= W).

    The per-item update is a list comprehension over slices.  The slices
    are copies, so dp[c - w] is always read from the pre-item table:
    correct 0/1 semantics (each item used at most once).  Measured in QA:
    this comprehension is ~2x faster than the map(max)/map(add) variant.
    """
    dp = [0] * (W + 1)
    for w, v in _binary_split(items):
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def dp_value(items, V, W):
    """DP by value. dp[x] = minimum weight achieving total value x.

    Returns the largest value achievable with weight <= W.
    """
    INF = 10 ** 30
    dp = [INF] * (V + 1)
    dp[0] = 0
    for w, v in _binary_split(items):
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp[:V + 1 - v])]
    for val in range(V, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _enum_pruned(part, W):
    """Enumerate all subsets of part (weight <= W), pruned to nondominated
    (weight, value) pairs sorted by ascending weight with strictly
    increasing value."""
    states = [(0, 0)]
    for w, v in part:
        states += [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
    states.sort()
    pruned = []
    best = -1
    for w, v in states:
        if v > best:
            pruned.append((w, v))
            best = v
    return pruned


def meet_in_the_middle(items, W):
    """Exact meet-in-the-middle, for small N (<= ~34)."""
    n = len(items)
    half = n // 2
    left = _enum_pruned(items[:half], W)
    right = _enum_pruned(items[half:], W)
    rw = [w for w, _ in right]
    rv = [v for _, v in right]
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0 and v + rv[i] > ans:
            ans = v + rv[i]
    return ans


def sparse_dp(items, W, cap=_SPARSE_CAP):
    """Sparse Pareto DP.

    Maintains the nondominated (weight, value) frontier as two parallel
    lists, weights ascending and values strictly increasing.  Exact.
    Raises _TooBig if the frontier exceeds cap.
    """
    ws = [0]
    vs = [0]
    for wi, vi in sorted(items):  # ascending weight keeps frontier small
        nws = []
        nvs = []
        for w, v in zip(ws, vs):
            nw = w + wi
            if nw <= W:
                nws.append(nw)
                nvs.append(v + vi)
        # Merge the two weight-sorted lists, then prune dominated states.
        mws = []
        mvs = []
        i = j = 0
        na, nb = len(ws), len(nws)
        while i < na or j < nb:
            if j >= nb or (i < na and ws[i] < nws[j]):
                mws.append(ws[i])
                mvs.append(vs[i])
                i += 1
            elif i >= na or nws[j] < ws[i]:
                mws.append(nws[j])
                mvs.append(nvs[j])
                j += 1
            else:  # equal weight: keep the larger value first
                if vs[i] >= nvs[j]:
                    mws.append(ws[i])
                    mvs.append(vs[i])
                else:
                    mws.append(nws[j])
                    mvs.append(nvs[j])
                i += 1
                j += 1
        # Prune: keep a state only if its value beats every lighter state.
        ws = []
        vs = []
        best = -1
        for w, v in zip(mws, mvs):
            if v > best:
                ws.append(w)
                vs.append(v)
                best = v
        if len(ws) > cap:
            raise _TooBig
    return vs[-1]


def branch_and_bound(items, W):
    """Exact branch-and-bound with a fractional-knapsack upper bound.

    Fallback for instances where the Pareto frontier explodes.  Items are
    sorted by value/weight ratio; the bound for a node is the current value
    plus the fractional fill of the remaining capacity (prefix sums).
    An iterative stack is used (no recursion-depth risk).
    """
    # Sort by decreasing value density; zero-weight items were removed
    # upstream, so w > 0 here.
    items = sorted(items, key=lambda p: p[1] / p[0], reverse=True)
    n = len(items)
    pref_w = [0] * (n + 1)
    pref_v = [0] * (n + 1)
    for i, (w, v) in enumerate(items):
        pref_w[i + 1] = pref_w[i] + w
        pref_v[i + 1] = pref_v[i] + v

    # Greedy incumbent: take items in ratio order while they fit.
    best = 0
    wsum = 0
    for w, v in items:
        if wsum + w <= W:
            wsum += w
            best += v

    def bound(idx, weight, value):
        """Fractional-knapsack upper bound from item idx onward."""
        rem = W - weight
        if rem <= 0 or idx >= n:
            return value
        # Binary search how many whole items fit in the remaining capacity.
        lo, hi = idx, n
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if pref_w[mid] - pref_w[idx] <= rem:
                lo = mid
            else:
                hi = mid - 1
        k = lo
        total = value + (pref_v[k] - pref_v[idx])
        used = pref_w[k] - pref_w[idx]
        if k < n and used < rem:
            wk, vk = items[k]
            total += (rem - used) * vk / wk
        return total

    # Stack entries: (idx, weight, value).  DFS, take-branch first.
    stack = [(0, 0, 0)]
    while stack:
        idx, weight, value = stack.pop()
        if idx >= n:
            if value > best:
                best = value
            continue
        if bound(idx, weight, value) <= best:
            continue
        w, v = items[idx]
        # Skip branch (pushed first so take branch is explored first).
        stack.append((idx + 1, weight, value))
        if weight + w <= W:
            stack.append((idx + 1, weight + w, value + v))
    return best


def solve_case(items, W):
    """Exact optimum for one 0/1 knapsack instance."""
    base = 0
    kept = []
    for w, v in items:
        if v <= 0:
            continue  # never helps to take a non-positive-value item
        if w <= 0:
            base += v  # zero-weight, positive-value: always take
        elif w > W:
            continue  # can never fit
        else:
            kept.append((w, v))
    if not kept:
        return base
    total_w = sum(w for w, _ in kept)
    if total_w <= W:
        return base + sum(v for _, v in kept)

    n = len(kept)
    if n <= _MITM_MAX_N:
        return base + meet_in_the_middle(kept, W)

    total_v = sum(v for _, v in kept)
    cost_w = n * (W + 1)
    cost_v = n * (total_v + 1)
    if cost_w <= cost_v and cost_w <= _DP_COST_CAP:
        return base + dp_weight(kept, W)
    if cost_v <= _DP_COST_CAP:
        return base + dp_value(kept, total_v, W)
    try:
        return base + sparse_dp(kept, W)
    except _TooBig:
        return base + branch_and_bound(kept, W)


def solve() -> None:
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    t = data[0]
    pos = 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(data):
            break
        n = data[pos]
        W = data[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            if pos + 1 >= len(data):
                break
            items.append((data[pos], data[pos + 1]))
            pos += 2
        out.append(str(solve_case(items, W)))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


if __name__ == "__main__":
    solve()
