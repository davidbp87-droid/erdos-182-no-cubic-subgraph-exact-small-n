# Submission — Erdős Problem #182 (partial: exact ex(n) for n ≤ 8, bracket at n = 9)

**Claim.** Let ex(n) be the maximum number of edges in an n-vertex graph
with no 3-regular subgraph (not necessarily induced). Then
ex(4) = 5, ex(5) = 8, ex(6) = 10, ex(7) = 13, ex(8) = 16, and
18 ≤ ex(9) ≤ 20 by our computation; the EPAD reviewer (6v78q2, 2026-12-27) states ex(9) = 18 via nauty geng, cited in README but not claimed as verified here (our independent MILP/CEGAR attempts did not finish). Witness graphs are in `data.json`.
Finite partial result only; the asymptotic problem is already resolved
in substance (Pyber; Pyber–Rödl–Szemerédi; Janzer–Sudakov;
Chakraborti–Janzer–Methuku–Montgomery) and no prize is claimed.

**Method.** Witnesses verified cubic-subgraph-free by exact backtracking
and by brute-force edge-subset enumeration. Upper bounds by MILP
(HiGHS, solver-trusted optimality) maximising edges subject to: no K4
or cubic-on-6 subgraph, subset edge caps ex(s) for s < n from the exact
values earlier in the sequence, and degree ordering. The MILP optimum
is an upper bound on ex(n); it meets the witnesses for n ≤ 8 and gives
20 at n = 9.

**Verification.** Second implementation re-derives upper bounds for
n ≤ 7 by brute force over all graphs above the claimed value and the
n = 9 bound by a caps-only encoding (caps-only gives 17 at n = 8, so
ex(8) = 16 rests on the solver encoding); negative controls rejected;
clean-copy `./run.sh` reproduction passed before publication.

**Prior record / December disclosure.** Asymptotic order Θ_k(n log log n)
known (see README); a December 2026 unrefereed claim of the exact order
at every density is declared and not relied upon. OEIS (description and
value sequence, incl. b-files/Links), Zenodo/DataCite, Erdős Problem a
Day and December-2026 searches on 2026-12-26 located no exact small-n
table; dated search, not a priority proof. Problem solved in substance
asymptotically, not untouched.

**Repository.** https://github.com/davidbp87-droid/erdos-182-no-cubic-subgraph-exact-small-n
(code, data, logs, `./run.sh`).

**Authorship / AI disclosure.** Signed David Balsa <davidbp87@gmail.com>.
Publication consent: yes. The work was carried out by an AI agent
(Muse (Meta) Spark 1.3) at David Balsa's direction; he authorised it and
its publication but has not personally checked the mathematics. Not human
peer reviewed.
