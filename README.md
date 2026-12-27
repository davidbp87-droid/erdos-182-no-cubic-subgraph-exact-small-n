# Erdős Problem #182 — finite partial: exact ex(n) for n ≤ 8, bracket at n = 9

**Bottom line: finite partial result only. This does not solve Erdős
Problem #182 (whose asymptotic order is already known), and no prize is
claimed or eligible for this finite table.**

## Claim

Let ex(n) be the maximum number of edges in a simple graph on n vertices
containing no 3-regular subgraph (not necessarily induced; the subgraph
may use any vertex subset). Then

| n | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|
| ex(n) | 5 | 8 | 10 | 13 | 16 | 18 ≤ ex(9) ≤ 20 |

Witness graphs attaining the lower bounds are in `data.json` and are
checked literally to contain no 3-regular subgraph.

## Problem and prior work (declared)

Erdős Problem #182 asks, for fixed k ≥ 3, for the maximum number of edges
in an n-vertex graph with no k-regular subgraph, and whether it is
≪ n^{1+o(1)}. The asymptotic question is resolved in substance:

- Pyber (1985): f_k(n) < c·k²·n·log n, where f_k(n) is the least number
  of edges forcing a k-regular subgraph.
- Pyber–Rödl–Szemerédi (1995): constructions with ≥ c·n·log log n edges
  and no 3-regular subgraph, so the answer to the O(n) question for
  k = 3 (for which a $100 prize was offered in 1978) is negative.
- Janzer–Sudakov (Forum of Mathematics, Pi, 2023): O_k(n log log n)
  edges force a k-regular subgraph, determining the order.
- Chakraborti–Janzer–Methuku–Montgomery (arXiv:2411.11785): the constant
  in k is Θ(k²), tight up to an absolute constant.
- A December 2026 unrefereed claim ("Regular subgraphs at every density:
  a complete solution", submitted 2026-12-23) asserts the exact order
  across all density ranges; it is declared here and not relied upon.

This package only computes exact small-n values for k = 3. It is not a
complete solution, not prize-eligible, and the problem is not untouched.

## Novelty checks (dated, not a priority proof)

Searched 2026-12-26, before computing: OEIS by description and by the
value sequence 5, 8, 10, 13, 16 (including b-files/Links of returned
entries; no sequence for maximum edges without a 3-regular subgraph was
located); Zenodo/DataCite (no specific #182 finite-table record located);
Erdős Problem a Day (no #182 submission located); December 2026 claims
(the Hexagon claim above). Negative searches are dated evidence only;
small-n values may well be known or derivable from the literature, and
no novelty or priority is claimed beyond the explicit verified table.

## Method

Lower bounds: explicit witnesses in `data.json` (found by greedy /
local search), each verified to contain no 3-regular subgraph by exact
backtracking (`solve182.py: find_cubic`) and independently by brute-force
edge-subset enumeration (`verify.py`).

Upper bounds: MILP (HiGHS via scipy) maximising the number of edges
subject to necessary conditions for having no 3-regular subgraph:

1. no K4 subgraph and no cubic subgraph on 6 vertices (every labelled
   copy forbidden; there are 70 labelled cubic graphs on 6 vertices);
2. every s-vertex induced subgraph has at most ex(s) edges for s < n,
   using the exact values proved earlier in the sequence;
3. degree ordering (relabeling symmetry breaking).

The MILP optimum is an upper bound on ex(n) because every graph with no
3-regular subgraph satisfies 1–3. For n ≤ 8 it meets the witness, giving
exact values; for n = 9 it gives ex(9) ≤ 20 against a witness with 18
edges. A heuristic anneal (60 restarts, 19 edges on 9 vertices) found no
cubic-free example, every run ending with exactly one cubic subgraph;
that is not a proof and ex(9) ∈ {18, 19, 20} remains open here.

**Solver trust:** MILP optimality (HiGHS) is trusted for the upper
bounds at n = 8 and n = 9. The second implementation (`alt182.py`)
re-derives the upper bounds for n ≤ 7 by brute force over all graphs
above the claimed value, and the n = 9 bound by a caps-only MILP
encoding; its caps-only bound at n = 8 is 17, one weaker, so ex(8) = 16
rests on the solver encoding plus the witness.

## Verification

`./run.sh` runs, under `nice -n 10`:

1. `solve182.py` — regenerates `data.json` (witness checks + MILP upper
   bounds);
2. `alt182.py` — adversarial second implementation (above);
3. `verify.py` — literal witness verification by brute-force enumeration,
   consistency of exact/bracket claims, and negative controls (a K4
   witness, an inflated exact value, and an upper bound below the
   witness must all be rejected).

Clean-copy reproduction was checked before packaging (see batch report).

## Repository and authorship

Intended repository:
https://github.com/davidbp87-droid/erdos-182-no-cubic-subgraph-exact-small-n

Signed David Balsa <davidbp87@gmail.com>. Publication consent: yes.
The work was carried out by an AI agent (Muse (Meta) Spark 1.3) at
David Balsa's direction; he authorised it and its publication but has
not personally checked the mathematics. Not human peer reviewed.

## Reviewer note (Erdős Problem a Day review, 2026-12-27, submission 6v78q2: VERIFIED)

The reviewer states the bracket above can be closed: ex(9) = 18, by
listing all 19-edge graphs on 9 vertices with nauty geng and checking
every one has a 3-regular subgraph. That closing value is the
reviewer's (2026-12-27), cited here; it is **not** claimed as verified
by this package. Our own attempts to verify it independently on
2026-12-27 (MILP with all labelled cubic copies on 4/6/8 vertices
forbidden, and a CEGAR/backtracking search adding violated cubic-8
copies) did not finish within the time spent, so this package's own
claim remains exact ex(n) for n ≤ 8 with 18 ≤ ex(9) ≤ 20, and ex(9) = 18
should be credited to the reviewer pending an independent check here.
Still finite/partial, not a complete solution, no prize.
