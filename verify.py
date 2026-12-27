#!/usr/bin/env python3
"""Literal verification of data.json for Erdos #182, with negative controls.

Witness graphs are checked to contain no 3-regular subgraph by enumerating
every even-sized vertex subset and every edge subset of the right size
(independent of the solver's backtracking checker).  Upper bounds are
MILP-optimality claims (solver-trusted); here they are only checked for
consistency with the exact/bracket logic.  alt182.py re-derives the upper
bounds for n<=7 by brute force and for n=9 by a caps-only encoding.
"""
import copy, itertools, json, os

HERE = os.path.dirname(os.path.abspath(__file__))

def has_cubic_bruteforce(n, edges):
    # a 3-regular subgraph has 2s vertices and 3s edges for some s>=2
    for r in (6, 9, 12, 15):
        if r > len(edges):
            continue
        for comb in itertools.combinations(range(len(edges)), r):
            deg = [0]*n
            for t in comb:
                i, j = edges[t]; deg[i] += 1; deg[j] += 1
            if all(d in (0, 3) for d in deg) and sum(deg) == 2*r:
                return [edges[t] for t in comb]
    return None

def check(data):
    assert data["problem"] == 182
    rows = data["rows"]
    assert [r["n"] for r in rows] == list(range(4, 10))
    for r in rows:
        n = r["n"]; edges = [tuple(e) for e in r["witness_edges"]]
        assert len(edges) == r["lower"]
        assert len(set(edges)) == len(edges)
        assert all(0 <= i < j < n for i, j in edges)
        cub = has_cubic_bruteforce(n, edges)
        assert cub is None, (n, "witness contains cubic subgraph", cub)
        assert r["lower"] <= r["upper"]
        if r["ex"] is not None:
            assert r["ex"] == r["lower"] == r["upper"]
        else:
            assert r["lower"] < r["upper"]
    return {r["n"]: r["ex"] for r in rows if r["ex"] is not None}

def main():
    with open(os.path.join(HERE, "data.json")) as f:
        data = json.load(f)
    exact = check(data)
    print("witnesses verified cubic-free; exact ex(n):", exact)
    def expect_reject(mut, name):
        bad = copy.deepcopy(data)
        mut(bad)
        try:
            check(bad)
        except AssertionError:
            print(f"negative control rejected: {name}")
            return
        raise SystemExit(f"FAIL: negative control accepted: {name}")
    # add the missing edge to the n=4 witness, creating K4 (3-regular)
    expect_reject(lambda d: (d["rows"][0]["witness_edges"].append([0, 1]),
                             d["rows"][0].update(lower=6)),
                  "K4 witness at n=4")
    expect_reject(lambda d: d["rows"][4].update(ex=17),
                  "inflated exact value at n=8")
    expect_reject(lambda d: d["rows"][5].update(upper=17),
                  "upper bound below witness at n=9")
    print("PASS")

if __name__ == "__main__":
    main()
