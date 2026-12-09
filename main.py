import os
from bisect import bisect_right

INF = 1 << 62
BOUND = 2000000


NEG = -(1 << 60)


def dp_capacity(items, W):
    # Exact-weight DP: dp[t] is the best value of a subset weighing exactly
    # t, NEG when unreachable. (A "weight at most t" table cannot be cut
    # off at the running total weight, because entries past it would go
    # stale; exact-weight entries past it are genuinely unreachable.)
    dp = [NEG] * (W + 1)
    dp[0] = 0
    top = 0
    for w, v in items:
        top += w
        if top > W:
            top = W
        hi = top + 1
        lim = hi - w
        dp[w:hi] = [a if a >= b + v else b + v for a, b in
                    zip(dp[w:hi], dp[:lim])]
    return max(dp)


def dp_capacity_grouped(items, W):
    # Group items by weight. Within one weight class, taking any j items is
    # best done with the j largest values, so each class contributes the
    # options (j*w, prefix_sum[j]) and needs only min(k, W//w) DP updates
    # instead of one per item. A snapshot of dp per multi-item class keeps
    # the 0/1 semantics (a class is used at most once).
    items.sort(key=lambda t: (t[0], -t[1]))
    dp = [NEG] * (W + 1)
    dp[0] = 0
    top = 0
    i = 0
    n = len(items)
    while i < n:
        w = items[i][0]
        j = i
        psum = 0
        psums = [0]
        while j < n and items[j][0] == w:
            psum += items[j][1]
            psums.append(psum)
            j += 1
        k = j - i
        J = k if k * w <= W else W // w
        if J:
            new_top = top + J * w
            if new_top > W:
                new_top = W
            hi = new_top + 1
            if J == 1:
                v = psums[1]
                lim = hi - w
                dp[w:hi] = [a if a >= b + v else b + v for a, b in
                            zip(dp[w:hi], dp[:lim])]
            else:
                old = dp[:]
                for jj in range(1, J + 1):
                    s = jj * w
                    lim = hi - s
                    pv = psums[jj]
                    dp[s:hi] = [a if a >= b + pv else b + pv for a, b in
                                zip(dp[s:hi], old[:lim])]
            top = new_top
        i = j
    return max(dp)


def dp_value(items, W, V):
    # Min-weight DP over exact values; entries past the running total value
    # are unreachable (INF), so the update window grows with that total.
    dp = [INF] * (V + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        cur += v
        hi = cur + 1
        lim = hi - v
        dp[v:hi] = [a if a <= b + w else b + w for a, b in
                    zip(dp[v:hi], dp[:lim])]
    best = 0
    for val, wt in enumerate(dp):
        if wt <= W and val > best:
            best = val
    return best


def _subsets(items):
    res = [(0, 0)]
    for w, v in items:
        res += [(rw + w, rv + v) for rw, rv in res]
    return res


def _pareto(pairs):
    pairs.sort()
    out = []
    best_v = -1
    for w, v in pairs:
        if v > best_v:
            best_v = v
            out.append((w, v))
    return out


def _frontier(items, W, cap=1024):
    # Pareto frontier of one half's subset sums, built item by item.
    # Frontier stays tiny for large random weights (far below 2^(n/2)),
    # which makes this much faster than enumerating and sorting all subsets.
    # When value tracks weight closely the frontier balloons instead, so
    # give up past `cap` points and let the caller fall back to enumeration.
    fr = [(0, 0)]
    for w, v in items:
        cand = [(fw + w, fv + v) for fw, fv in fr if fw + w <= W]
        merged = sorted(fr + cand, key=lambda p: (p[0], -p[1]))
        new = []
        bv = -1
        prev_w = -1
        for fw, fv in merged:
            if fw == prev_w:
                continue
            prev_w = fw
            if fv > bv:
                bv = fv
                new.append((fw, fv))
        fr = new
        if len(fr) > cap:
            return None
    return fr


def meet_in_middle(items, W):
    h = len(items) // 2
    left = _frontier(items[:h], W)
    if left is None:
        left = _pareto(_subsets(items[:h]))
    right = _frontier(items[h:], W)
    if right is None:
        right = _pareto(_subsets(items[h:]))
    rw = [w for w, _ in right]
    best = 0
    for w1, v1 in left:
        rem = W - w1
        if rem < 0:
            continue
        i = bisect_right(rw, rem) - 1
        if i >= 0:
            tot = v1 + right[i][1]
            if tot > best:
                best = tot
    return best


def solve_frontier(items, W):
    # Exact Pareto-frontier fallback, used only if no bound's method applies
    # (the rules guarantee one always does). Memory stays proportional to
    # the frontier, never to W or to the total value.
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= W]
        merged = sorted(frontier + cand, key=lambda p: (p[0], -p[1]))
        new = []
        bv = -1
        prev_w = -1
        for fw, fv in merged:
            if fw == prev_w:
                continue
            prev_w = fw
            if fv > bv:
                bv = fv
                new.append((fw, fv))
        frontier = new
    return frontier[-1][1] if frontier else 0


def solve_case(items, W, total_value):
    n = len(items)
    if n == 1:
        return items[0][1]
    cap_cost = INF
    use_grouped = False
    if n * W <= BOUND:
        upd = n
        if n >= 100:
            counts = {}
            for w, _ in items:
                counts[w] = counts.get(w, 0) + 1
            g = 0
            for w, k in counts.items():
                g += k if k * w <= W else W // w
            if g * 5 <= n * 4:
                upd = g
                use_grouped = True
        cap_cost = upd * W
    val_cost = n * total_value if n * total_value <= BOUND else INF
    mitm_cost = (1 << (n // 2)) * 24 if n <= 30 else INF
    if cap_cost == INF and val_cost == INF and mitm_cost == INF:
        return solve_frontier(items, W)
    if mitm_cost <= cap_cost and mitm_cost <= val_cost:
        return meet_in_middle(items, W)
    if val_cost < cap_cost:
        return dp_value(items, W, total_value)
    if use_grouped:
        return dp_capacity_grouped(items, W)
    return dp_capacity(items, W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    name = next((x for x in names if x.endswith(".in")), names[0])
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    p = 0
    t = nums[p]
    p += 1
    out = []
    for _ in range(t):
        n = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        tw = 0
        tv = 0
        for _ in range(n):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v:
                items.append((w, v))
                tw += w
                tv += v
        if not items:
            out.append("0")
        elif tw <= W:
            out.append(str(tv))
        else:
            out.append(str(solve_case(items, W, tv)))
    os.makedirs(out_dir, exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "w") as f:
        f.write("\n".join(out))
        f.write("\n")


main()
