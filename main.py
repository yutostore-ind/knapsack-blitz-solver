#!/usr/bin/env python3
"""0/1 knapsack solver -- exact, fast.

Reads the batch of cases from /input/<id>.in (the only file in /input) and
writes one answer per case to /output/<id>.out. Standard input is closed and
standard output is not read on the grader; INPUT_DIR / OUTPUT_DIR env vars
exist only so the program can be exercised locally.

Per case the solver picks the cheapest exact method among:
  * all items fit            -- answer is the total value
  * DP over capacities       -- when n * W is small
  * DP over values           -- when n * total value is small
  * meet in the middle       -- when n is small (<= 34)
Items that can never help are dropped first: weight > W and value 0.
(No single-item dominance pruning: for 0/1 knapsack it is unsound -- an
optimal solution can need a "dominated" item alongside its dominator.)
"""

import glob
import os
import sys
from bisect import bisect_right

INF = 10 ** 30


def _dp_weight(items, W):
    """Max value with capacity W. dp[c] = best value with weight at most c.

    Plain reverse loop (benchmarked faster than the map/slice form, whose
    per-item slice copies dominate).
    """
    dp = [0] * (W + 1)
    d = dp
    for w, v in items:
        for c in range(W, w - 1, -1):
            if (nv := d[c - w] + v) > d[c]:
                d[c] = nv
    return d[W]


def _dp_value(items, total_value, W):
    """Max value with capacity W. dp[x] = min weight achieving value x."""
    V = total_value
    dp = [INF] * (V + 1)
    dp[0] = 0
    d = dp
    for w, v in items:
        for x in range(V, v - 1, -1):
            if (nw := d[x - v] + w) < d[x]:
                d[x] = nw
    best = 0
    for val, wt in enumerate(d):
        if wt <= W and val > best:
            best = val
    return best


def _frontier(items, W):
    """Exact Pareto-frontier DP.

    Maintains the list of nondominated (weight, value) pairs, sorted by
    weight with strictly increasing values. Used only as a safety net when
    no bounded method applies (the bounty guarantees one always does);
    exact, but its size is data-dependent.
    """
    pairs = [(0, 0)]
    for w, v in items:
        cand = []
        ap = cand.append
        for w2, v2 in pairs:
            nw = w2 + w
            if nw > W:
                break
            ap((nw, v2 + v))
        merged = []
        i = j = 0
        npairs, ncand = len(pairs), len(cand)
        while i < npairs and j < ncand:
            pw, pv = pairs[i]
            cw, cv = cand[j]
            if pw < cw:
                merged.append((pw, pv))
                i += 1
            elif cw < pw:
                merged.append((cw, cv))
                j += 1
            else:
                merged.append((pw, pv if pv >= cv else cv))
                i += 1
                j += 1
        if i < npairs:
            merged.extend(pairs[i:])
        if j < ncand:
            merged.extend(cand[j:])
        pruned = []
        best = -1
        for ww, vv in merged:
            if vv > best:
                pruned.append((ww, vv))
                best = vv
        pairs = pruned
    return pairs[-1][1] if pairs else 0


def _mitm(items, W):
    """Meet in the middle for small n."""
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    def enum(part):
        res = [(0, 0)]
        for w, v in part:
            res += [(w2 + w, v2 + v) for w2, v2 in res if w2 + w <= W]
        res.sort()
        pruned = []
        best = -1
        for w, v in res:
            if v > best:
                pruned.append((w, v))
                best = v
        return pruned

    L = enum(left)
    R = enum(right)
    rw = [w for w, _ in R]
    rv = [v for _, v in R]
    best = 0
    for w, v in L:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def solve_case(items, W):
    """items: list of (weight, value) as read. Returns the max total value."""
    if W == 0 or not items:
        return 0
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(usable)
    if n == 1:
        return usable[0][1]
    items = usable
    total_v = 0
    for _, v in items:
        total_v += v
    cost_w = n * (W + 1)
    cost_v = n * (total_v + 1)
    if n <= 34:
        # MITM enumerates 2**(n/2) subsets per half in Python-level loops;
        # weight it ~8x a C-level DP cell.
        cost_m = 8 * (1 << (n // 2)) + 8 * (1 << (n - n // 2))
    else:
        cost_m = None
    if cost_m is not None and cost_m <= cost_w and cost_m <= cost_v:
        return _mitm(items, W)
    if min(cost_w, cost_v) <= 3000000:
        if cost_w <= cost_v:
            return _dp_weight(items, W)
        return _dp_value(items, total_v, W)
    # No bounded method applies (outside the bounty's guarantees):
    # exact Pareto-frontier fallback instead of allocating a huge DP.
    return _frontier(items, W)


def main():
    in_dir = os.environ.get("INPUT_DIR", "/input")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    paths = sorted(glob.glob(os.path.join(in_dir, "*.in")))
    if paths:
        in_path = paths[0]
        stem = os.path.basename(in_path)[:-3]
        with open(in_path, "rb") as f:
            data = f.read()
        out_path = os.path.join(out_dir, stem + ".out")
    else:
        data = sys.stdin.buffer.read()
        out_path = None
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos] if nums else 0
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        out_lines.append(str(solve_case(items, W)))
    out_text = "\n".join(out_lines)
    if out_lines:
        out_text += "\n"
    if out_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w") as f:
            f.write(out_text)
    else:
        sys.stdout.write(out_text)


if __name__ == "__main__":
    main()
