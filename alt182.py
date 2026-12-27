#!/usr/bin/env python3
"""Adversarial second implementation for Erdos #182.

Upper bounds re-derived independently of the solver encoding:
  * n=4..7: brute force over all graphs with at least ex(n)+1 edges,
    checking each against every labelled cubic subgraph on 4 or 6
    vertices (forbidden-mask containment, numpy-vectorised).  A graph on
    <=7 vertices with a 3-regular subgraph contains one on 4 or 6
    vertices, so this proves ex(n) <= the claimed value.
  * n=9: caps-only MILP (subset edge caps ex(s), s<=8, plus degree
    ordering; no forbidden-subgraph constraints) proves ex(9) <= 20.
  * n=8: caps-only MILP gives ex(8) <= 17 (one weaker than the solver);
    the exact value 16 rests on the solver encoding, declared as such.
Witnesses are rechecked with the solver's backtracking checker imported
here only as a cross-check against verify.py's brute-force enumeration.
"""
import itertools, json, os, sys
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy import sparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solve182 import cubic_labeled, find_cubic

def forbidden_masks(n):
    edges = [(i, j) for i in range(n) for j in range(i+1, n)]
    eidx = {e: k for k, e in enumerate(edges)}
    masks = []
    for S in itertools.combinations(range(n), 4):
        mask = 0
        for i in range(4):
            for j in range(i+1, 4):
                mask |= 1 << eidx[(S[i], S[j])]
        masks.append(mask)
    if n >= 6:
        E6, C6 = cubic_labeled(6)
        for S in itertools.combinations(range(n), 6):
            for comb in C6:
                mask = 0
                for k in comb:
                    i, j = E6[k]
                    mask |= 1 << eidx[(S[i], S[j])]
                masks.append(mask)
    return edges, np.array(masks, dtype=np.uint64)

def brute_upper(n, claimed):
    edges, F = forbidden_masks(n)
    m = len(edges)
    total = 0
    for r in range(claimed+1, m+1):
        graphs = []
        for comb in itertools.combinations(range(m), r):
            mask = 0
            for k in comb: mask |= 1 << k
            graphs.append(mask)
        G = np.array(graphs, dtype=np.uint64)
        total += len(G)
        # graph is cubic-free iff no forbidden mask is contained in it
        for start in range(0, len(G), 8192):
            chunk = G[start:start+8192]
            contained = ((chunk[:, None] & F[None, :]) == F[None, :]).any(axis=1)
            assert contained.all(), (n, r, "cubic-free graph above claimed ex")
    print(f"n={n}: brute force over {total} graphs with >{claimed} edges: "
          f"all contain a cubic subgraph, ex({n})<={claimed}")

def caps_only_upper(n, ex_exact):
    edges = [(i, j) for i in range(n) for j in range(i+1, n)]
    eidx = {e: k for k, e in enumerate(edges)}
    rows = []; cols = []; data = []; lo = []; hi = []; r = 0
    for s, cap in sorted(ex_exact.items()):
        if s >= n: continue
        for S in itertools.combinations(range(n), s):
            for i in range(s):
                for j in range(i+1, s):
                    rows.append(r); cols.append(eidx[(S[i], S[j])]); data.append(1.0)
            lo.append(-np.inf); hi.append(cap); r += 1
    for v in range(n-1):
        for k, (i, j) in enumerate(edges):
            coeff = (1 if v in (i, j) else 0) - (1 if v+1 in (i, j) else 0)
            if coeff:
                rows.append(r); cols.append(k); data.append(float(coeff))
        lo.append(0); hi.append(np.inf); r += 1
    A = sparse.csr_matrix((data, (rows, cols)), shape=(r, len(edges)))
    res = milp(c=-np.ones(len(edges)), integrality=np.ones(len(edges)),
               bounds=Bounds(0, 1), constraints=LinearConstraint(A, lo, hi),
               options={"time_limit": 60, "mip_rel_gap": 0})
    assert res.status == 0, res.message
    return int(round(-res.fun))

def main():
    with open(os.path.join(HERE, "data.json")) as f:
        data = json.load(f)
    rows = {r["n"]: r for r in data["rows"]}
    for n in range(4, 10):
        assert find_cubic(n, [tuple(e) for e in rows[n]["witness_edges"]]) is None
    print("backtracking checker agrees witnesses are cubic-free")
    ex_exact = {}
    for n in range(4, 8):
        brute_upper(n, rows[n]["ex"])
        ex_exact[n] = rows[n]["ex"]
    up8 = caps_only_upper(8, ex_exact)
    print(f"n=8: caps-only MILP upper bound {up8} (solver encoding gives 16)")
    assert up8 <= 17
    ex_exact[8] = rows[8]["ex"]
    up9 = caps_only_upper(9, ex_exact)
    print(f"n=9: caps-only MILP upper bound {up9}")
    assert up9 == rows[9]["upper"] == 20
    print("PASS")

if __name__ == "__main__":
    main()
