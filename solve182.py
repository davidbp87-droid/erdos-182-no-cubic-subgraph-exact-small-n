#!/usr/bin/env python3
"""Erdos #182 finite table: ex(n) = max edges in an n-vertex graph with
no 3-regular subgraph (not necessarily induced), for n=4..9.

Lower bounds: explicit witness graphs, checked to contain no 3-regular
subgraph by exact backtracking (find_cubic).
Upper bounds: MILP maximising edges subject to necessary conditions:
  * no K4 subgraph and no cubic subgraph on 6 vertices (all labelled
    copies forbidden), and
  * every s-vertex induced subgraph has at most ex(s) edges, s<n
    (exact values proved earlier in the sequence).
The MILP optimum is therefore an upper bound on ex(n); optimality is
solver-trusted (HiGHS via scipy).  Where it meets the witness, ex(n) is
exact; otherwise we report a bracket.
"""
import itertools, json, os, sys, time
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy import sparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.setrecursionlimit(10000)

WITNESSES = {
    4: [(0,2),(0,3),(1,2),(1,3),(2,3)],
    5: [(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,4),(3,4)],
    6: [(0,1),(0,3),(0,5),(1,3),(1,5),(2,3),(2,4),(2,5),(3,4),(4,5)],
    7: [(0,1),(0,2),(0,3),(0,4),(0,5),(1,2),(1,5),(1,6),(2,3),(2,6),
        (3,4),(3,6),(4,5)],
    8: [(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),(0,7),(1,2),(1,4),(2,3),
        (2,5),(3,6),(3,7),(4,5),(4,6),(4,7)],
    9: [(0,1),(0,3),(0,5),(0,6),(0,7),(0,8),(1,2),(1,3),(1,4),(1,7),
        (1,8),(2,3),(2,5),(3,4),(3,5),(4,7),(5,6),(6,8)],
}

def find_cubic(n, edge_set):
    """Return a 3-regular subgraph (edge list) or None, by backtracking
    on vertex needs (3 = undecided, may deactivate; 2/1 = must complete;
    0 = done).  Success requires at least 6 chosen edges."""
    edges = list(edge_set); m = len(edges)
    adj = [[] for _ in range(n)]
    for k, (i, j) in enumerate(edges):
        adj[i].append(k); adj[j].append(k)
    seen = set()
    def rec(need, avail, nchosen=0):
        cand = None
        for v in range(n):
            if need[v] == 0:
                continue
            inc = [k for k in adj[v] if (avail >> k) & 1]
            if need[v] < 3 and len(inc) < need[v]:
                return None
            if need[v] == 3 and len(inc) < 3:
                navail = avail
                for k in inc: navail &= ~(1 << k)
                nneed = list(need); nneed[v] = 0
                return rec(tuple(nneed), navail, nchosen)
            if cand is None or (need[v] < 3 and need[cand] == 3):
                cand = v
        if cand is None:
            return 0 if nchosen >= 6 else None
        key = (need, avail)
        if key in seen:
            return None
        v = cand
        inc = [k for k in adj[v] if (avail >> k) & 1]
        if need[v] == 3:
            navail = avail
            for k in inc: navail &= ~(1 << k)
            nneed = list(need); nneed[v] = 0
            r = rec(tuple(nneed), navail, nchosen)
            if r is not None:
                return r
        for comb in itertools.combinations(inc, need[v]):
            navail = avail; nneed = list(need); ok = True; chosen = 0
            for k in inc: navail &= ~(1 << k)
            nneed[v] = 0
            for k in comb:
                chosen |= 1 << k
                i, j = edges[k]; u = j if i == v else i
                if nneed[u] == 0:
                    ok = False; break
                nneed[u] -= 1
                if nneed[u] == 0:
                    for kk in adj[u]: navail &= ~(1 << kk)
            if not ok:
                continue
            if all(x == 0 for x in nneed):
                if nchosen + len(comb) >= 6:
                    return chosen
                continue
            r = rec(tuple(nneed), navail, nchosen + len(comb))
            if r is not None:
                return chosen | r
        seen.add(key)
        return None
    r = rec(tuple([3]*n), (1 << m) - 1)
    if r is None:
        return None
    return [edges[k] for k in range(m) if (r >> k) & 1]

def cubic_labeled(n):
    edges = [(i, j) for i in range(n) for j in range(i+1, n)]
    deg = [0]*n; chosen = []; out = []; target = 3*n//2
    rem = [[0]*n for _ in range(len(edges)+1)]
    for k in range(len(edges)-1, -1, -1):
        rem[k] = rem[k+1][:]
        i, j = edges[k]; rem[k][i] += 1; rem[k][j] += 1
    def rec(k):
        if len(chosen) == target:
            if all(d == 3 for d in deg): out.append(tuple(chosen))
            return
        if k == len(edges) or len(chosen) + (len(edges)-k) < target:
            return
        for v in range(n):
            if deg[v] + rem[k][v] < 3:
                return
        i, j = edges[k]
        if deg[i] < 3 and deg[j] < 3:
            deg[i] += 1; deg[j] += 1; chosen.append(k)
            rec(k+1)
            chosen.pop(); deg[i] -= 1; deg[j] -= 1
        rec(k+1)
    rec(0)
    return edges, out

E6, C6 = cubic_labeled(6)
assert len(C6) == 70

def milp_upper(n, ex_exact, time_limit=90):
    edges = [(i, j) for i in range(n) for j in range(i+1, n)]
    eidx = {e: k for k, e in enumerate(edges)}
    rows = []; cols = []; data = []; lo = []; hi = []; r = 0
    def add(idxs, upper):
        nonlocal r
        for k in idxs:
            rows.append(r); cols.append(k); data.append(1.0)
        lo.append(-np.inf); hi.append(upper); r += 1
    for S in itertools.combinations(range(n), 4):
        add([eidx[(S[i], S[j])] for i in range(4) for j in range(i+1, 4)], 5)
    if n >= 6:
        for S in itertools.combinations(range(n), 6):
            for comb in C6:
                add([eidx[(S[E6[k][0]], S[E6[k][1]])] for k in comb], 8)
    for s, cap in sorted(ex_exact.items()):
        if s >= n: continue
        for S in itertools.combinations(range(n), s):
            add([eidx[(S[i], S[j])] for i in range(s) for j in range(i+1, s)], cap)
    for v in range(n-1):  # degree ordering (relabeling symmetry)
        for k, (i, j) in enumerate(edges):
            coeff = (1 if v in (i, j) else 0) - (1 if v+1 in (i, j) else 0)
            if coeff:
                rows.append(r); cols.append(k); data.append(float(coeff))
        lo.append(0); hi.append(np.inf); r += 1
    A = sparse.csr_matrix((data, (rows, cols)), shape=(r, len(edges)))
    res = milp(c=-np.ones(len(edges)), integrality=np.ones(len(edges)),
               bounds=Bounds(0, 1), constraints=LinearConstraint(A, lo, hi),
               options={"time_limit": time_limit, "mip_rel_gap": 0})
    assert res.status == 0, (n, res.status, res.message)
    return int(round(-res.fun)), r

def main():
    t0 = time.time()
    rows = []; ex_exact = {}
    for n in range(4, 10):
        witness = WITNESSES[n]
        assert find_cubic(n, witness) is None, (n, "witness has cubic subgraph")
        upper, nrows = milp_upper(n, ex_exact)
        row = {"n": n, "lower": len(witness), "upper": upper,
               "witness_edges": [list(e) for e in witness],
               "milp_rows": nrows}
        if upper == len(witness):
            row["ex"] = upper
            row["status"] = "exact"
            ex_exact[n] = upper
        else:
            row["ex"] = None
            row["status"] = "bracket"
        rows.append(row)
        print(f"n={n} lower={len(witness)} upper={upper} {row['status']} "
              f"t={time.time()-t0:.0f}s", flush=True)
    data = {"problem": 182,
            "quantity": "ex(n)=max edges in n-vertex graph with no 3-regular subgraph",
            "rows": rows}
    with open(os.path.join(HERE, "data.json"), "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
    print("exact:", {r["n"]: r["ex"] for r in rows if r["ex"] is not None})
    print("brackets:", [(r["n"], r["lower"], r["upper"]) for r in rows if r["ex"] is None])

if __name__ == "__main__":
    main()
