# EMA · Phase 2 — Looking for the first new result

**Execution date:** December 3, 2026 · Python 3.13.12 (Anaconda) · Windows 11 platform.

This phase follows the order proposed in section 7: extend R01, then launch R02 on the most favorable and least favorable windows, and state a first local observation with its quantifiers.

---

## R01 extended · window-length scan

**Question.** Beyond $L=\text{lcm}\pm1$ (phase 1), how does the local covariance error evolve over a wider range of lengths, and which lengths are the most favorable or unfavorable?

**Method.** `src/exp_r01_covariance.py::run_length_sweep()`: for $d=6$, $e=10$ (lcm=30), scan of $L=1$ to $90$ (three complete periods), max error over the 30 starts for each $L$, in exact rational arithmetic.

```bash
python src/exp_r01_covariance.py
```

SHA-256 of `src/exp_r01_covariance.py` at this run: `e40f852aa3138c4be6742f5670f4233a394b927414b3ebfbbacb68984d64a087`.

**Result.**
- Favorable lengths (zero error): exactly $L\in\{30,60,90\}$, i.e. the multiples of the lcm — confirming that the nullity of the error is tied precisely to the completeness of the period, not to a size effect.
- Most unfavorable length over the whole scan: $L=2$, error $=11/60\approx0.1833$ (window too short for the sample to be representative — a trivial expected edge effect, not a new phenomenon).
- Local maxima between two consecutive multiples of the lcm (excluding $L=2$): $L=16$ (0.0281), $L=18$ (0.0296), $L=36$ (0.0157), $L=42$ (0.0127), $L=48$ (0.0111), then a steady decrease down to $L=84$ (0.0067). These local maxima decrease globally as $L$ increases, consistent with the program's bound $3\min(1,\text{lcm}/L)$ (which tends to 0).

**Conclusion.** **Reproduced** and quantified: the local covariance error vanishes exactly at the multiples of the lcm and otherwise decreases with $L$, without ever exceeding the theoretical bound tested in phase 1. No counterexample to the bound on this scan. The open question (not addressed here): does a tighter bound than $3\min(1,\text{lcm}/L)$ exist, for example $O(\text{lcm}/L)$ without the factor 3 or the cap at 1?

---

## R02 · Axis B, adding a dimension

**Question.** Does the identity $R_{k+1}(x)=R_k(x)-R_k(x/q)$ (where $q=p_{k+1}$ and $R_k$ is extended to rationals by $R_k(t)=tD_k-C_k(\lfloor t\rfloor)$) hold exactly for every integer $x$ over a complete period of $R_{k+1}$? Which windows fall under cancellation (the two opposite-sign terms largely cancel) and which under reinforcement (they add up)?

**Preliminary derivation.** $C_{k+1}(x)=C_k(x)-C_k(\lfloor x/q\rfloor)$ by inclusion-exclusion (the integers coprime to $P_k$ and divisible by $q$ are in bijection $n=qm$ with the integers coprime to $P_k$, since $q$ is coprime to $P_k$). One deduces algebraically $R_{k+1}(x)=R_k(x)-R_k(x/q)$ — so this is not a conjecture but a provable identity, of the same family as the C03 reflection. One further observes that $R_k$ is **exactly periodic** with period $P_k$ for every integer $x$ (not only on $[0,P_k)$), since $C_k$ grows by exactly $\varphi(P_k)=P_kD_k$ per complete period — which exactly cancels the linear term $xD_k$.

**Method.** `src/exp_r02_recursion.py`: for $k=1$ to $6$ (so $k{+}1=2$ to $7$), exact construction (`Fraction`) of $R_k$ and $R_{k+1}$ over a complete period, exhaustive verification of the identity for every $x\in[0,P_{k+1})$, classification of each $x$ by the ratio $\lvert R_{k+1}(x)\rvert/(\lvert R_k(x)\rvert+\lvert R_k(x/q)\rvert)$ — close to 0: cancellation; close to 1: reinforcement (total cancellation or total addition of magnitudes under the subtraction).

```bash
python src/exp_r02_recursion.py --kmax 7
```

SHA-256 of `src/exp_r02_recursion.py` at this run: `9e9ada9883f84883d6c0d0df494c6faabe2b819572bfd6b373deec4d7f8f9713`.

**Result.**

| k→k+1 | q | $P_{k+1}$ | $D_{k+1}$ | max\|R_{k+1}\| | x cancellation | ratio | x reinforcement | ratio |
|---|---|---|---|---|---|---|---|---|
| 1→2 | 3 | 6 | 0.3333 | 0.6667 | 3 | 0 (exact) | 1 | 1 |
| 2→3 | 5 | 30 | 0.2667 | 0.9333 | 4 | 0.1111 | 1 | 1 |
| 3→4 | 7 | 210 | 0.2286 | 1.5143 | 35 | 0 (exact) | 1 | 1 |
| 4→5 | 11 | 2310 | 0.2078 | 2.5195 | 154 | 0 (exact) | 1 | 1 |
| 5→6 | 13 | 30030 | 0.1918 | 3.5475 | 4541 | 0.000855 | 1 | 1 |
| 6→7 | 17 | 510510 | 0.1805 | 5.4388 | 17017 | 0 (exact) | 1 | 1 |

The identity is verified **without exception** over each of the six complete periods tested (no `ArithmeticError`). Maximal reinforcement (ratio exactly 1) occurs systematically at $x=1$: at that point $R_k(1)$ and $R_k(1/q)$ have opposite signs, so the subtraction $R_k(1)-R_k(1/q)$ adds their magnitudes rather than cancelling them — this is the predicted worst case, and it is reached exactly, not merely approached. Near-total or total cancellation often appears at $x=q$ or at structured multiples of $q$ (3, 35=5·7, 154=11·14, 17017=7·11·13·17), except for $k{=}2{\to}3$ and $k{=}5{\to}6$ where the minimum found over the whole period is not exactly zero (0.1111 and 0.000855 respectively): cancellation exists but does not reach zero on these two particular domains.

The maximum $\max_x\lvert R_{k+1}(x)\rvert$ grows with $k$ (0.667 → 0.933 → 1.514 → 2.520 → 3.547 → 5.439); the ratio between successive values (≈1.40; 1.62; 1.66; 1.41; 1.53) is not constant over this finite range, so these six values suffice neither to confirm nor to rule out a simple growth law (for example geometric with a fixed ratio). This point remains an open question for a more thorough study (R06/R07), and is **not** presented here as a bound.

**Conclusion.** **Proved** (by the algebraic derivation) and **reproduced exhaustively** (without exception over six complete periods) for the identity itself. The maximal reinforcement at the predicted worst case ($x=1$) is now archived with its exact value. The growth of $\max_x\lvert R_{k+1}(x)\rvert$ with $k$ is documented empirically without any bound being claimed — in accordance with the program's theoretical criterion, a sequence of measured maxima does not suffice to establish a uniform bound.

---

## Synthesis and next step

- R01 extended confirms, over a range of lengths three times wider than phase 1, that the local error vanishes exactly at the multiples of the lcm and stays below the theoretical bound everywhere else on the tested domain.
- R02 establishes a second exact identity (proved, not merely verified) relating $R_{k+1}$ to $R_k$, archives its exact extreme cases of cancellation and reinforcement over six complete periods, and documents — without claiming it as a theorem — an empirical growth of $\max_x\lvert R_k(x)\rvert$ with $k$.
- No counterexample encountered in this phase.

Proposed next step (phase 3 of the program): C01 (comparison of representations), C04 (cost of recursion — already begun by C02's observation on the growing bit cost), C05 (complement signature), C06 (pedagogical demonstrator), then independent start of F01–F05 and MINI-01–03.
