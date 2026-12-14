# Notes — Minimum Vertex Cover: Fast Exact Graph Kernel

Input: T graphs (T up to 64), each N up to 40 vertices, M edges. Output the
exact minimum vertex-cover size per graph. Least CPU wins, stdlib only.

## Three variants

1. **Branch on a high-degree vertex with kernel reductions (sparse graphs).**
   Bitmask adjacency in Python ints. Reductions: drop isolated vertices; a
   degree-1 vertex forces its neighbour into the cover. Branch: take v, or
   exclude v and take all its neighbours. Memoise on the remaining-vertex
   mask. Superb when the cover is small (sparse graphs), because the
   exclude-branch removes a whole neighbourhood at once.
2. **Maximum clique on the complement (dense graphs).** Minimum vertex cover
   = N - maximum independent set = N - maximum clique of the complement.
   Tomita-style branch and bound with greedy colouring bounds over bitsets.
   On dense graphs the complement is sparse, colouring bounds are tight, and
   this finishes almost instantly where variant 1 would crawl (cover near N).
3. **Meet-in-the-middle / subset DP over halves.** Split 40 vertices into two
   halves of 20, enumerate independent sets per half, combine. Predictable
   but always pays ~2^20 work even on trivial graphs — strictly worse than
   the adaptive pair above for a least-CPU contest.

## Choice

Hybrid of 1 and 2, chosen per graph by density: dense graphs go to the
complement-clique solver, sparse graphs to the branching kernel. Self-loops
force their vertex into the cover before either solver runs. Both paths are
exact; verified against brute force on small random graphs and benchmarked
on dense N=40 graphs.
