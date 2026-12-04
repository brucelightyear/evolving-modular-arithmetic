# EMA · Phase 1 — Establishing the baseline

**Execution date:** December 3, 2026 · Python 3.13.12 (Anaconda) · Windows 11 platform.

This phase follows the order proposed in section 7 of the experimentation program: reproduce C03 and the initial scan, run C02, then the small R01 trial (d=6, e=10). Each experiment is logged according to the program's minimal record (Question, Data, Method, Result, Conclusion).

---

## C03 · H2, exact computation — reflection identity

**Question.** Beyond the cardinality, mean, variance, and covariance already verified by `verify()`, does the reflection identity $R_k(P_k-1-x)=-D_k-R_k(x)$ hold exactly over the seven (then eight) primorial periods?

**Derivation.** Writing $W(x)=P_k\,R_k(x)=x\,\varphi(P_k)-P_k\,C_k(x)$ (an exact integer), the symmetry $n\leftrightarrow P_k-n$ of the residues coprime to $P_k$ gives $C_k(P_k-1-x)=\varphi(P_k)-C_k(x)$, hence the equivalent **integer** identity: $W(P_k-1-x)+W(x)+\varphi(P_k)=0$ for every $x\in[0,P_k-1]$.

**Method.** `src/modular_research.py::verify()`, modified to store $W(x)$ in an `array('q', …)` during the main loop, then verify the above identity for **all** $x$ (exhaustive, no sampling) before printing the status line. Command:

```bash
python src/modular_research.py verify --k 8
```

SHA-256 of `src/modular_research.py` at this run: `0e7929278122c8b73a65d622ca9a982fc37f4310df3b9e4485278292c78296ec`.

**Result.** $k=1$ to $8$ ($P_k$ from 2 to 9,699,690), reflection verified exhaustively over each period, in addition to the checks already in place (cardinality, expectation, variance, residue identity, recurrence, covariance for $k\le3$). Time: 0.40 s for $k\le7$, 3.89 s for $k=8$ (including the new check). No failure.

**Conclusion.** **Reproduced and proved** over the eight periods tested — and the derivation above is a proof for all $k$, not merely an empirical observation: the symmetry $n\leftrightarrow P_k-n$ on the residues coprime to $P_k$ is elementary and true by construction.

---

## Initial scan (`scan`)

**Question.** Does the scan up to $10^6$ from the November 28 report (78,498 primes, $M(10^6)=212$) reproduce identically, and how far can it be extended now that `scan` has a GPU backend (see previous session)?

**Method.** `python src/modular_research.py scan --limit <N> --epsilon 0.05`, CPU and GPU (CuPy) backends compared term by term.

**Result.**
- $N=10^6$: $\pi=78{,}498$, $M=212$ — identical to the November 28 report, on CPU and GPU.
- $N=10^9$: $\pi=50{,}847{,}534$ (known published value), $M=-222$ (known Mertens table).
- $N=2\times10^9$: $\pi=98{,}222{,}287$ (known published value), $M=6{,}556$.

**Conclusion.** **Reproduced exactly**, and extended from $10^6$ to $2\times10^9$ thanks to the GPU backend, with external confirmation (published $\pi(x)$ values) beyond the domain that a reference CPU computation could verify in reasonable time.

---

## C02 · H2, next prime — recursive wheel generation

**Question.** Does the rule "smallest free integer greater than 1, replicated wheel, elimination of multiples" generate exactly the sequence of primes, without ever diverging from an independent sieve?

**Method.** `src/exp_c02_wheel.py`: starting from $P=1$, search at each step for the smallest $n>1$ with $\gcd(n,P)=1$, append it to the found primes, $P\leftarrow P\cdot n$. Term-by-term comparison with `sieve()` (independent sieve). Explicit checks: 1 is never chosen; each newly incorporated prime $p$ and its square $p^2$ cease to be free immediately after incorporation.

```bash
python src/exp_c02_wheel.py --count 500
python src/exp_c02_wheel.py --count 2000   # edge trial, growing cost
```

SHA-256 of `src/exp_c02_wheel.py`: `79b6079ac96648900e0d114bd3aab72c69c44e02ac50175d6ce91ac2d9eb183f`.

**Result.** 500 primes (2 to 3571): exact agreement with the sieve, 0.37 s. 2000 primes (2 to 17,389): exact agreement, but 26 s — the cost grows with the bit size of $P_k$ (primorial), since each freeness test is a `gcd` on an integer that grows like $e^{p_k}$ (Chebyshev). This is exactly the question C04 poses (cost of recursion), left for phase 3. Handling of 1, of the introduced prime, and of its square: conformant at each step tested.

**Conclusion.** **Reproduced exactly** over the domains tested (no disagreement). The EMA rule for generating the primes coincides with the sieve of Eratosthenes, as expected (it is a reformulation, not a new algorithm) — but the exact coincidence over 2000 successive cases with no exception is the sought control. The cost growing with the size of $P_k$ already documents, in negative, the C04 question.

---

## R01 · Axis A, local covariance — trial d=6, e=10

**Question.** Does the full-period covariance $(\gcd(d,e)^2-1)/(12de)$ reappear exactly on windows of length equal to the lcm, and what does one measure on slightly shorter or longer windows?

**Method.** `src/exp_r01_covariance.py`: for $d=6$, $e=10$ (lcm=30), scan of the 30 possible starts and of lengths 29, 30, 31; covariance computed in exact rational arithmetic (`Fraction`), compared with the reference value $1/240$ and with the bound $3\min(1,\text{lcm}/L)$ mentioned in the program. Extension: all divisor pairs of $210=2\cdot3\cdot5\cdot7$ (16 divisors, 120 pairs), window of length equal to each pair's lcm (lcm $\le2000$ to keep the trial fast).

```bash
python src/exp_r01_covariance.py
```

SHA-256 of `src/exp_r01_covariance.py`: `420bca3aaf3f559442c1ceb9a54f87ee614a194f22e32d726b537d9581cd3706`.

**Result.**

| L | Max error over the 30 starts | Bound $3\min(1,\text{lcm}/L)$ |
|---|---|---|
| 29 | 1321/201840 ≈ 0.006545 | 3 |
| 30 | 0 (exact) | 3 |
| 31 | 1319/230640 ≈ 0.005719 | 2.903 |

The 30 windows of length 30 recover $1/240$ **exactly** (checked by assertion on each). The windows of length 29 and 31 show a non-zero but small error (less than 0.007), far below the theoretical bound $3\min(1,\text{lcm}/L)$ — which is therefore correct but very loose on this case. Extension to $210$: the 120 divisor pairs tested (lcm $\le2000$) all recover exactly their full-period value on a window of length lcm; max error = 0.

**Conclusion.** **Reproduced exactly** on complete-period windows, as expected algebraically. The first set of edge cases (L=29, L=31) is now available and reproducible. What remains open and deferred to phase 2 (R02): measure the cancellation after summation with the Möbius signs, and scan windows whose length is not a multiple of the lcm over a wider range (here only $L=\text{lcm}\pm1$).

---

## Synthesis and next step

The four strands of phase 1 are **reproduced exactly**, with no counterexample. The baseline is established:

- C03 additionally provides a **proof** (not just a finite verification) of the reflection identity, via an elementary symmetry argument.
- The initial scan is now extended to $2\times10^9$ with external confirmation.
- C02 confirms the recursive generation rule, documenting its growing cost (bridge to C04).
- R01 provides the first quantified set of local edge cases, with explicit comparison to the program's theoretical bound.

Proposed next step (phase 2 of the program): extend R01 to more varied window lengths and launch R02 (adding a dimension, $R_{k+1}(x)=R_k(x)-R_k(x/q)$) on the most favorable and least favorable windows identified here.
