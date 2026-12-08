"""0/1 Knapsack Blitz: exact solver, fastest method per case.

Reads the batch from /input/<id>.in, writes answers to /output/<id>.out.
Every case meets at least one of four bounds, so per case we pick the
cheapest exact method: all-fit sum, meet-in-the-middle (n <= 30),
DP over capacities (n*W <= 2,000,000) or DP over values
(n*total_value <= 2,000,000). A Pareto-frontier solver is kept as a
fallback for any case that meets none of the bounds.
"""

import os
from bisect import bisect_right


def dp_cap(items, W):
    """Max value with capacity W. dp[c] = best value with weight <= c."""
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [x if x >= y + v else y + v for x, y in zip(dp[w:], dp)]
    return dp[W]


def dp_val(items, W, total_v):
    """Max value with capacity W. dp[s] = min weight reaching value s."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [x if x <= y + w else y + w for x, y in zip(dp[v:], dp)]
    best = total_v
    while dp[best] > W:
        best -= 1
    return best


def mitm(items, W):
    """Meet in the middle for n <= 30."""
    n = len(items)
    half = n // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(a + w, b + v) for a, b in left if a + w <= W]
    left.sort()
    ws = []
    vs = []
    best = -1
    for a, b in left:
        if b > best:
            ws.append(a)
            vs.append(b)
            best = b
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(a + w, b + v) for a, b in right if a + w <= W]
    right.sort()
    ans = 0
    best = -1
    for a, b in right:
        if b <= best:
            continue
        best = b
        i = bisect_right(ws, W - a) - 1
        if i >= 0 and b + vs[i] > ans:
            ans = b + vs[i]
    return ans


def pareto(items, W):
    """Exact solver over the nondominated (weight, value) frontier."""
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in frontier if a + w <= W]
        merged = []
        i = j = 0
        nf = len(frontier)
        nc = len(cand)
        while i < nf and j < nc:
            if frontier[i][0] <= cand[j][0]:
                merged.append(frontier[i])
                i += 1
            else:
                merged.append(cand[j])
                j += 1
        merged += frontier[i:]
        merged += cand[j:]
        out = []
        best = -1
        for a, b in merged:
            if b > best:
                out.append((a, b))
                best = b
        frontier = out
    return frontier[-1][1]


def solve_case(items, W):
    """items: list of (weight, value). Returns the max total value."""
    base = 0
    usable = []
    total_w = 0
    total_v = 0
    for w, v in items:
        if w <= 0:
            if v > 0:
                base += v
            continue
        if w > W or v <= 0:
            continue
        usable.append((w, v))
        total_w += w
        total_v += v
    n = len(usable)
    if n == 0:
        return base
    if total_w <= W:
        return base + total_v
    if n <= 30:
        mitm_cost = 1 << (n // 2 + 1)
        dp_cost = n * min(W, total_v)
        if mitm_cost <= dp_cost or (n * W > 2000000 and n * total_v > 2000000):
            return base + mitm(usable, W)
    cap_ok = n * W <= 2000000
    val_ok = n * total_v <= 2000000
    if cap_ok and val_ok:
        if W <= total_v:
            return base + dp_cap(usable, W)
        return base + dp_val(usable, W, total_v)
    if cap_ok:
        return base + dp_cap(usable, W)
    if val_ok:
        return base + dp_val(usable, W, total_v)
    return base + pareto(usable, W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(in_dir))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[0] if nums else 0
    pos = 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(str(solve_case(items, W)))
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        if answers:
            f.write("\n".join(answers))
            f.write("\n")


if __name__ == "__main__":
    main()
