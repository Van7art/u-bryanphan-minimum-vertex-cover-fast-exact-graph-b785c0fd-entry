#!/usr/bin/env python3
"""Exact minimum vertex cover, N <= 40, T <= 64. Stdlib only, no network.

Hybrid solver, chosen per graph by density:
- Sparse: bitmask branching kernel. Reductions drop isolated vertices and
  force the neighbour of a degree-1 vertex into the cover; branch on the
  highest-degree vertex (take it, or exclude it and take all neighbours);
  memoise on the remaining-vertex mask.
- Dense: min cover = N - max independent set = N - max clique of the
  complement, solved with Tomita-style branch and bound + colouring bounds.
"""

import sys
from functools import lru_cache


def _cover_sparse(adj, n):
    """Minimum vertex cover via memoised branching on vertex masks."""
    full = (1 << n) - 1

    @lru_cache(maxsize=None)
    def solve(mask):
        cost = 0
        # Kernel reductions until none apply.
        while True:
            if not mask:
                return cost
            reduced = False
            m = mask
            while m:
                bit = m & -m
                v = bit.bit_length() - 1
                m ^= bit
                nbrs = adj[v] & mask
                if not nbrs:  # isolated: never needed
                    mask ^= bit
                    reduced = True
                elif nbrs & (nbrs - 1) == 0:  # degree 1: take its neighbour
                    cost += 1
                    mask &= ~nbrs
                    reduced = True
                    break
            if not reduced:
                break
        if not mask:
            return cost
        if mask in _memo:
            return cost + _memo[mask]
        # Branch on the highest-degree vertex.
        best_v, best_deg, best_nbrs = -1, -1, 0
        m = mask
        while m:
            bit = m & -m
            v = bit.bit_length() - 1
            m ^= bit
            nbrs = adj[v] & mask
            deg = nbrs.bit_count()
            if deg > best_deg:
                best_v, best_deg, best_nbrs = v, deg, nbrs
        take_v = 1 + solve(mask & ~(1 << best_v))
        exclude_v = best_deg + solve(mask & ~((1 << best_v) | best_nbrs))
        ans = take_v if take_v < exclude_v else exclude_v
        _memo[mask] = ans
        return cost + ans

    _memo = {}
    return solve(full)


def _max_clique(comp, n):
    """Tomita MCQ maximum clique over bitset adjacency `comp`."""
    best = [0]

    def colour_sort(p):
        # Greedy colouring; returns (vertices, colour bounds) in order.
        verts, bounds = [], []
        uncoloured = p[:]
        colour = 0
        while uncoloured:
            colour += 1
            avail = uncoloured[:]
            while avail:
                v = avail.pop()
                verts.append(v)
                bounds.append(colour)
                uncoloured.remove(v)
                avail = [u for u in avail if not (comp[v] >> u) & 1]
        return verts, bounds

    def expand(depth, p):
        verts, bounds = colour_sort(p)
        for i in range(len(verts) - 1, -1, -1):
            if depth + bounds[i] <= best[0]:
                return
            v = verts[i]
            new_p = [u for u in verts[:i] if (comp[v] >> u) & 1]
            if new_p:
                expand(depth + 1, new_p)
            elif depth + 1 > best[0]:
                best[0] = depth + 1

    expand(0, list(range(n)))
    return best[0]


def _cover_dense(adj, n):
    full = (1 << n) - 1
    comp = [full & ~adj[v] & ~(1 << v) for v in range(n)]
    return n - _max_clique(comp, n)


def min_vertex_cover(n, edges):
    adj = [0] * n
    forced = 0
    forced_mask = 0
    for u, v in edges:
        if u == v:  # self-loop forces u into every cover
            if not (forced_mask >> u) & 1:
                forced_mask |= 1 << u
                forced += 1
        else:
            adj[u] |= 1 << v
            adj[v] |= 1 << u
    if forced_mask:
        keep = [v for v in range(n) if not (forced_mask >> v) & 1]
        remap = {v: i for i, v in enumerate(keep)}
        sub = [0] * len(keep)
        for v in keep:
            bits = adj[v] & ~forced_mask
            m = 0
            while bits:
                bit = bits & -bits
                m |= 1 << remap[bit.bit_length() - 1]
                bits ^= bit
            sub[remap[v]] = m
        adj, n = sub, len(keep)
    if n == 0:
        return forced
    degs = [a.bit_count() for a in adj]
    m_edges = sum(degs) // 2
    # Benchmarked crossover: complement-clique wins once density passes
    # ~0.18, and also on near-regular graphs of average degree >= 4, where
    # the branching kernel has no high-degree vertex to exploit.
    dense = m_edges * 11 > n * (n - 1) or (
        2 * m_edges >= 4 * n and max(degs) - min(degs) <= 2)
    if dense:
        return forced + _cover_dense(adj, n)
    return forced + _cover_sparse(adj, n)


def solve_text(text):
    nums = iter(text.split())
    try:
        t = int(next(nums))
    except StopIteration:
        return ""
    out = []
    for _ in range(t):
        try:
            n = int(next(nums))
            m = int(next(nums))
        except StopIteration:
            break
        edges = []
        for _ in range(m):
            try:
                u = int(next(nums))
                v = int(next(nums))
            except StopIteration:
                break
            if 0 <= u < n and 0 <= v < n:
                edges.append((u, v))
        out.append(str(min_vertex_cover(n, edges)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    import glob
    import os

    inputs = sorted(glob.glob("/input/*.in"))
    if inputs:
        os.makedirs("/output", exist_ok=True)
        for path in inputs:
            with open(path, "r", encoding="utf-8") as fh:
                result = solve_text(fh.read())
            name = os.path.splitext(os.path.basename(path))[0]
            with open(os.path.join("/output", name + ".out"), "w",
                      encoding="utf-8") as fh:
                fh.write(result)
    else:
        sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
