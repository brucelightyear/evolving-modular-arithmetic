# EMA · Grid of hypotheses and results

**Scope.** Summary table, one identifier per row, of all experiments carried out (phases 1 to 4 + continuations). Each row points to the phase report that contains the full record (Question/Data/Method/Result/Conclusion) and the script with its SHA-256. **Nothing here constitutes or claims a proof or a refutation of the Riemann hypothesis** — a status made explicit at the top of this repository.

**Status legend**

| Symbol | Meaning |
|---|---|
| ✅ Proved | Complete algebraic proof (not merely verified on a finite domain) |
| ✅ Verified | Exhaustive or statistically powerful verification on a finite domain, with an independent control |
| ⚠️ Negative/qualified | Honest but unflattering result for EMA (no gain, bias explained, signal reducible to the classical one) |
| 🔢 Numerical | Quantitative observation with no claimed bound or proof |
| ⛔ Blocked | Not started, missing dependency (toolchain, data, definitions) |
| — | Not applicable (precondition not met) |

---

## 2 · EMA-CORE — representations

| ID | Hypothesis / question | Result | Status | Report |
|---|---|---|---|---|
| C01 | Does the choice of representation (binary / primorial mixed-radix / residues) give a net gain on a free-position mask task? | The naive residue loop is **slower** than native `gcd` (interpreter overhead); the gain (×3.2) exists only when vectorized by slices, as `sieve()` already does. The mixed radix brings nothing for this task. | ⚠️ Negative/qualified | Phase 3 |
| C02 | Does recursive wheel generation (smallest free integer, elimination) coincide with an independent sieve? | Exact agreement over 2000 successive primes, no exception. | ✅ Verified | Phase 1 |
| C03 | Reflection $R_k(P_k{-}1{-}x)=-D_k-R_k(x)$; exact cardinality, mean, variance, covariance. | Complete algebraic derivation (symmetry $n\leftrightarrow P_k-n$) + exhaustive verification over 8 primorial periods. | ✅ Proved | Phase 1 |
| C04 | From what size does the materialized wheel become more costly than processing a window directly? | Threshold identified: worthwhile only when $L\gtrsim P_k$, never for $L\ll P_k$ (covers the local use cases R01/R02). | ✅ Verified | Phase 3 |
| C05 | Does the smallest prime factor (SPF) of the composites between two consecutive primes follow an explicit pattern? | Dominance of small SPFs confirmed; two biases identified and explained by conditioning on "composite" (a classical fact). | ⚠️ Negative/qualified (bias explained) | Phase 3 |
| C06 | Demonstrator 1–50: can one predict the fate of 49 (free at 30, eliminated at 49)? | [Interactive demonstrator](https://claude.ai/artifact/HZ4pYFDdYkaFzsgGTyhzm7) delivered, mask verified by an independent JS sieve. | ✅ Verified | Phase 3 |

## 3 · EMA-RIEMANN — local windows

| ID | Hypothesis / question | Result | Status | Report |
|---|---|---|---|---|
| R01 | Local covariance of $(n\bmod d)/d,(n\bmod e)/e$: does one recover the full-period value on a complete window, and how does the error behave off-period? | Exact on complete windows; error decreases with $L$, never above the tested bound $3\min(1,\mathrm{lcm}/L)$ (0 counterexamples on an extended domain, see also LAB). | ✅ Verified | Phases 1–2 |
| R02 | Recurrence $R_{k+1}(x)=R_k(x)-R_k(x/q)$ when a dimension is added. | Proved by inclusion-exclusion + exact periodicity of $R_k$; verified exhaustively over 6 complete periods. | ✅ Proved | Phase 2 |
| R03 | Does the discrete spectrum of the coprime-to-$P_k$ indicator coincide with the Ramanujan sum? | Identity confirmed exactly (deviation = FFT floating-point error only). | ✅ Proved | Phase 4 |
| R03-Mellin | Notebook identity (8.4) $\int_0^\infty R_k(x)x^{-s-1}dx=-\zeta(s)/s\prod(1-p_j^{-s})$, $0<\mathrm{Re}(s)<1$. | Verified numerically (mpmath, resolved via the Hurwitz zeta) for $k=1..4$ and several real/complex $s$ (relative deviation $<10^{-10}$), and at the first two exact non-trivial zeros of $\zeta$ (cancellation reproduced to ${\sim}10^{-24}$). | ✅ Verified | Phase 4 (continued) |
| R04 | What becomes of the $\sqrt x$ cancellation of $M(x)$ when $\mu$ is truncated to the first $k$ factors? | Truncation **destroys** the cancellation (normalized max ×100); full $\mu$ ≈ shuffled control (random walk), truncated $\mu_k$ grows almost linearly. | 🔢 Numerical (clear result) | Phase 4 |
| R05 | Imposed vs optimized Möbius coefficients to approximate 1 by $\mathrm{frac}(u/n)$, $n\mid P_k$ — and can one go robustly beyond $k=6$, how far? | $k\le6$: catastrophic ill-conditioning (cond $\sim10^{52}$) of the normal equations. **Extended to $k=14$** (16,384 divisors) via direct SVD: optimized distance decreases steadily (0.129→0.061), imposed distance stagnates. Floating-point precision wall characterized: reached as early as $k=5$, flat thereafter, confirmed by a second independent rank threshold. Scope: this basis ≠ the classical Báez-Duarte sequence. | 🔢 Numerical + ⚠️ methodological limit resolved and characterized | Phase 4 + continued ×2 |
| R06 | Does $E(x)=R_k(x)-[k{-}1+xD_k-\mathrm{Li}(x)]$ reduce to the classical error $\mathrm{Li}(x)-\pi(x)$? | Exact algebraic reduction proved; verified up to $x=10^7$, independent control by direct sieve up to $10^5$. | ✅ Proved | Phase 4 |
| R07 | Margin $1/D_k - e^\gamma\log\log P_k$ (Nicolas's track, equivalent to RH): does it stay positive? | Positive over the 500 values tested, decreasing from 1.961 to 0.066. Consistent with the literature; no asymptotic bound claimed. | 🔢 Numerical | Phase 4 |

## 4 · EMA-FACTORIZATION — information carried by the residues

| ID | Hypothesis / question | Result | Status | Report |
|---|---|---|---|---|
| F01 | Reproducible corpus of pedagogical semiprimes (close/far/small factors + squares + controls). | Corpus built, factors preserved, labels not revealing the factors. | ✅ Verified | Phase 3 |
| F02 | Dependencies between residue dimensions persisting on a held-out set, after correction for the null law (conditioning on non-divisibility). | One residual dependency detected (the "square" category). | ⚠️ Negative/qualified | Phase 3 |
| F03 | Marginal gain per added dimension, published order independent of the factors. | The observed signal is **entirely explained by the elementary sieve**. | ⚠️ Negative (conclusion of the strand) | Phase 3 |
| F04 | Does an invariant (symmetry, covariance, recurrence) stated before opening the set hold? | The "square" anomaly is explained by quadratic residues (Legendre symbol) — a classical fact, not specific to EMA. | ⚠️ Negative/qualified (explained) | Phase 3 |
| F05 | EMA vs Fermat/Pollard rho at equal information budget. | Classical picture confirmed (Fermat: close/squares; Pollard rho: robust except on prime controls; EMA trial division ≈ ordinary sieve). | ⚠️ Negative (equivalence documented) | Phase 3 |
| F06 | Demonstrator of an explicit candidate rule. | Not applicable: F03/F04 produced no candidate rule beyond the classical sieve. | — | — |
| F07 | Cost profile by binary size $b$, 8 to 64 bits. | Not undertaken (depends on F06). | ⛔ Blocked (not applicable) | — |
| F08 | Replay of the protocol by an independent implementation, factors masked. | Not undertaken (depends on a candidate rule from F04/F06). | ⛔ Blocked (not applicable) | — |

## 5 · EMA-SHA — trajectories and miniature model

| ID | Hypothesis / question | Result | Status | Report |
|---|---|---|---|---|
| MINI-01 | Cramér's V (moduli 2,3,5,7,11) at rounds 1,2,4,8 on the reconstructed miniature model, with permutation controls. | Reproduced; residual dependency comparable to the control noise after only a few rounds. | ✅ Verified (reconstructed model) | Phase 3 |
| MINI-02 | Isolated-dimension vs pairs-of-dimensions dependency. | Measured with per-class counts and controls of the same occupancy. | ✅ Verified | Phase 3 |
| MINI-03 | Same diffusion property in binary vs in residues, at comparable information. | Perfect binary diffusion from 1 round for this S-box choice; residues mod 3,5,7,11 ≈ behavior of a generic random permutation — no specific advantage of EMA identified. | ⚠️ Negative/qualified | Phase 3 |
| MINI-04 | Robustness of the behavior by word size ($w=3..6$ bits). | Qualitative behavior identical at every size; negligible cost up to $w=6$. | ✅ Verified | Phase 4 |
| MINI-04 (continued) | Same question, extended to $w=7,8$; 95% control interval and gap vs same-size control. | Behavior still stable; the control interval tightens markedly with $w$ (e.g. $p=7$: width 0.082→0.038 from $w=4$ to $w=8$) — this tightening explains the MINI-05 (continued) detections at large $w$. | ✅ Verified | Phase 4 (continued) |
| MINI-05 | Comparison of families (nonlinear S-box / linear rotation+XOR / random control permutation), $w=4$. | Linear family: strong, detectable residual dependency from round 1 (specific to the absence of nonlinear mixing), dissipated by round 4. | ✅ Verified (isolated property) | Phase 4 |
| MINI-05 (continued) | Same question at $w=6,7,8$, with corrected decision (Bonferroni, $m=5$) and a control separate from the calibration. | **Qualifies Phase 4**: at $w\ge6$, the linear family stays significant (corrected) at round 4 on most moduli, but its effect size drops by a factor 8–10. The nonlinear family shows significant but tiny gaps (0.01–0.03) on 21/60 combinations, partly explained ($\mathrm{odd\_mult}\equiv0\bmod3$ for even $w$) and partly attributable to the MINI-04 (continued) tightening. The random control never trips the threshold (validation of the procedure). | ⚠️ Negative/qualified | Phase 4 (continued) |
| MINI-06 | Partitioning cost by $N$ and modulus. | $O(N)$ cost confirmed, independent of the tested modulus. | ✅ Verified | Phase 4 |
| MINI-06 (continued) | Same question, cost decomposed into 4 separately timed phases (generation, residues, contingency, controls), memory measured. | The control campaign dominates the total cost by a factor ${\sim}60$ (2.01 s vs 0.034 s for the partitioning itself); $O(N)$ and the absence of dependence on $p$ confirmed independently, consistent with reading the code (`Counter`, no dense $p\times p$ array). | ✅ Verified | Phase 4 (continued) |
| TRACE-02 | Description of the 64 rounds of a reconstructed SHA-256 trajectory (residue coverage, repetitions). | Rounds 0–4 identical (differing byte outside the word in use), transition at round 5. | ✅ Verified (reconstructed model) | Phase 4 |
| TRACE-03 | Slide / "constant step" on a triplet of consecutive inputs. | Abrupt transition at round 5 (43/44 moduli), structure lost from round 6. Observation on **one** triplet. | ✅ Verified (single anecdote) | Phase 4 |
| TRACE-04 | Is the TRACE-02/03 transition stable, and is the round of divergence predictable exactly? | **1000 random trials**: round of divergence = $\lfloor b/4\rfloor+1$ with no counterexample (structural identity); loss of structure exactly 1 round later in 93.8% of cases. | ✅ Verified (1000 trials, replaces the anecdote) | Phase 4 (continued) |

## 6 · Formal proofs, algebraic extension, independent validation

| ID | Hypothesis / question | Result | Status | Report |
|---|---|---|---|---|
| LEAN EMA-01–06 | Lean 4 formalization of the framework, periodicity, counting, cost model. | Not started: no `lean`/`lake` toolchain installed; explicit user decision required before installing (substantial environment change). | ⛔ Blocked | — |
| ALG | Generalize the CRT projection to $\mathbb Z^n$ / polynomial ring. | Polynomial CRT proved on a hand-computable example; identical to the classical CRT (no new gain attributable to EMA). | ✅ Proved (classical equivalence) | Phase 4 |
| LAB | One command replays a positive result + a counterexample search + a CPU reference + a GPU trial, with full export. | `src/lab.py` delivered: `verify` OK, 0 counterexamples over 6 R01 pairs, CPU 4.4 s, GPU ×28.1 identical to CPU. Export in `results/lab_run.json`. | ✅ Verified | Phase 4 (LAB) |
| REV | Priority: each EMA statement compared to its classical equivalent. | 11 correspondences tabulated; **no new result in number theory** — each statement is an exact reformulation of a classical fact, or a finite numerical result consistent with the literature. | ✅ Verified (synthesis) | Phase 4 |

---

## 7 · EMA-IA — EMA measures as a detection signal

| ID | Hypothesis / question | Result | Status | Report |
|---|---|---|---|---|
| EMA-IA-01 | At equal false-alarm rate (5%), does a model detect a between-group distribution bias better when EMA residue measures (Cramér's V) are added to the usual statistics, on unseen programs? | Yes, reproducibly on two large-scale draws (800 test programs each): 56.0% detection (usual statistics alone) → 67.75% (+ EMA), vs 59.25% for a simple unlearned chi² control — the 95% CI of the EMA addition ([63.0%; 72.1%]) lies above both others. Compute overhead ×6.8–8.1. | ✅ Verified (proof of concept) | Phase 4 (continued) |
| EMA-IA-02 | Does this gain transfer to new biases — against a learned generic control rather than bare statistics, and to a defect family entirely excluded from training, notably one with no residual structure? | No, across the three strands tested: (1) information — at equal data, no net gain from EMA residues over a generic control (id/time slices), even on the family that reproduces IA-01 exactly, once the model must also learn other defect families; (2) learning — a direct test on residues alone stays well below the learned models (8% vs 19–28%); (3) transfer — the pre-registered primary contrast (families with no residual structure, excluded from training) stays negative over two independent draws, significant on the one that meets the planned comparability condition, inconclusive on the other. Integrity control (group histogram preserved for 3 of the 4 injected families) confirmed exactly. | ⚠️ Negative (well characterized) | Phase 4 (continued) |

---

## Quantitative summary

| Status | Number of items |
|---|---|
| ✅ Proved / Verified | 24 |
| ⚠️ Negative or qualified (honest, documented) | 9 |
| 🔢 Numerical, no claimed bound | 3 |
| ⛔ Blocked / — not applicable | 4 |
| **Total** | **40** |

**Overall reading.** Across the 40 items of the program, none constitutes a new result in number theory (the conclusion of REV); the value of the work lies in the systematic verification — exhaustive where possible, statistically powerful otherwise (TRACE-04, F02, R03-Mellin, MINI-05 continued, EMA-IA-01, EMA-IA-02) — and in the honest exposure of the limits rather than their concealment (C01, C04, C05, F02–F05, MINI-03, MINI-05 continued, R05, EMA-IA-02). **EMA-IA-01 and EMA-IA-02 are the first items of the program that step outside the "reformulation/verification of a classical fact" register: a measured (not proved) practical use of the residue measures, outside number theory itself — IA-01 finds a circumscribed benefit, IA-02 shows it does not transfer as soon as the setting becomes more realistic (a fairer comparison baseline, multiple defects, a novel defect family).**

**What remains open:** LEAN (user decision required), F06–F08 (not applicable as long as no candidate rule emerges). R05 (extended to $k=14$), the Mellin strand of R03 and MINI-04–06 (extended to $w=7,8$) were all handled with their numerical or statistical limit characterized explicitly rather than masked — floating-point precision wall (R05), insufficient quadrature degree near an exact zero (Mellin), multiple-comparison correction and noise tightening with domain size (MINI-05 continued); none bears on RH. EMA-IA-02 closes, rather than opens, the anomaly-detection track: the IA-01 gain did not transfer, and nothing in this setup suggests that an extension (more families, more scale) would change the conclusion without a change of method (a control specifically tailored to each type of structure, rather than a single shared-capacity model).
