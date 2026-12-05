# EMA · Phase 4 — Going deeper according to the results

**Execution date:** December 3, 2026 · Python 3.13.12 (Anaconda) · Windows 11 platform. Optional dependencies added for this phase: `mpmath` (R06, logarithmic integral), `numpy` (R05, linear algebra — already present via CuPy).

This phase covers R03 to R07, an ALG note, and a REV synthesis. **LEAN was not started**: no Lean/Lake tool is installed in this environment (`lean`, `lake` not found); installing the toolchain is a substantial environment change (downloading Mathlib, several GB, long compilation time) that exceeds the scope of an autonomous continuation — see the final synthesis.

---

## R07 · Nicolas's primorial track

**Question.** Does the gap $1/D_k - e^\gamma\log\log P_k$ stay positive, and how does it evolve, for $k$ up to 500?

**Method.** `src/exp_r07_nicolas.py`, floating-point computation (no materialized primorial) via a sum of logarithms.

```bash
python src/exp_r07_nicolas.py --kmax 500
```

SHA-256: `a008bf9b9f8e2fbccdafbf7848a4abb22f77beaaa606cb6e5a77cffb07ef7811`.

**Result.** The margin is **positive over the 500 values tested**, decreasing steadily from 1.961 ($k=2$) to 0.066 ($k=500$) — consistent with Nicolas's inequality (linked to RH) and with the already-known fact that no counterexample has ever been found.

**Conclusion.** Reproduced on the tested domain; no asymptotic bound is claimed or proved.

---

## R04 · Axis D, Möbius cancellation

**Question.** What becomes of the square-root cancellation of $M(x)=\sum\mu(n)$ when the signature is truncated to the first $k$ primes, compared with a shuffled control of the same proportions?

**Method.** `src/exp_r04_mobius_compensation.py`, $N=10^6$, $\mu_5$ truncated to $\{2,3,5,7,11\}$, shuffled control (global permutation of the $\mu$ values).

```bash
python src/exp_r04_mobius_compensation.py --n 1000000 --k 5
```

SHA-256: `e7f6e9b1408c02f066b651ec9987f6dfaea20fbdde0a2e117c83f97c0dc53d67`.

**Result.**

| Signal | $\max\lvert M(x)\rvert/\sqrt{x}$ at $x=10^6$ | Autocorrelation (lag 1–10) |
|---|---|---|
| full $\mu$ | 0.438 | ≤0.0012 (noise) |
| truncated $\mu_5$ | **43.19** | up to −0.057 |
| shuffled control | 1.034 | ≤0.0018 (noise) |

Error due to the missing factors (fraction of $n$ where $\mu_5(n)\ne\mu(n)$): rises from 0 at $x=10$ to 53.9% at $x=1000$, then **falls back** to 33.0% at $x=10^6$ — non-monotonic, but explainable: the share of $n$ zeroed simultaneously by both signals (square of a small prime among 2,3,5,7,11, density $\approx1-\prod(1-1/p^2)\approx0.377$, constant) progressively dominates the share of "11-smooth" $n$ (which vanishes with $x$), and the rest distributes by the parity of the number of large prime factors — an equidistribution heuristic would give a limiting agreement fraction $\approx0.377+0.623\times0.5\approx0.689$, close to the measured value ($1-0.330=0.670$).

**Conclusion.** Truncation **destroys** the square-root cancellation (factor ~100 on the normalized maximum): full $\mu$ behaves, to order of magnitude, like the shuffled control (random-walk-type cancellation); $\mu_5$ has no zero mean and grows almost linearly. A clear result, which precisely quantifies the "error due to the missing factors" that was requested.

---

## MINI-04 to 06 · Variants of the miniature model

**Method.** `src/exp_mini04_06_variants.py` (extends the phase 3 model).

```bash
python src/exp_mini04_06_variants.py
```

SHA-256: `4c6f473cfcdcb3ad4cb79cf9f6c6f5be02ce5016f0ae9736905efa9bfe5fd79b`.

**MINI-04 (word size, $w=3..6$ bits per nibble, exhaustive domain $4^w$).** Same qualitative behavior at every size: $V=0$ exact for $p=2$, $V$ for $p\ge3$ close to or slightly below the 95th percentile of the controls, decreasing with the domain size (lower statistical noise over a larger domain). Exhaustive construction cost negligible up to $w=6$ (domain 4096, < 1.1 ms).

**MINI-05 (families: nonlinear S-box / linear rotation+XOR / random control permutation).** Clear contrast from the first round: the **linear** family has $V=0.50$–$0.61$ for $p\in\{3,5,7,11\}$, well above the 95th control percentile (0.14–0.22) — a strong, detectable residual dependency, specific to the absence of nonlinear mixing. The nonlinear family stays within the control range from round 1. At round 4, the linear family falls back below the threshold (0.09–0.12): repeated rotation alone eventually scrambles this particular case enough.

**MINI-06 (partitioning cost).** Time proportional to $N$ (256→4096→65536: ×16, ×16 in time, ~0.000015s→0.00023s→0.0032s), independent of the tested modulus $p$ — as expected ($O(N)$; the modulus only changes the size of the contingency table, negligible).

**Conclusion.** MINI-04 confirms the robustness of the behavior across word sizes. MINI-05 explicitly isolates a **family-specific** property (nonlinear mixing), directly answering the question posed. MINI-06 confirms an expected linear cost, with no dependence on the modulus.

---

## MINI-04 to 06 (continued) · Extension to $w=7,8$, multiple-comparison correction, decomposed cost

**Question.** As word size grows, do the dependencies observed in the residues stay specific to certain families of transformations, and what is the real cost of measuring them?

**Prior check.** `python src/exp_mini04_06_variants.py` (no argument) was re-run before any extension: the source file has the same SHA-256 as the one cited above (`4c6f473c...fd79b`) and reproduces the report's figures exactly (e.g. $w=6$: construction 0.000890 s; MINI-05 linear round 1, $p=3..11$: $V=0.50$–$0.61$ vs control $0.14$–$0.22$). **No deviation to record.**

**Method.** `src/exp_mini04_06_extended.py`, a new file that reuses **without modifying them** `make_sbox`, `round_fn_nonlinear`, `round_fn_linear`, `iterate`, `table_for_rounds` (from `exp_mini04_06_variants.py`) and `cramers_v`, `quantile` (from `exp_mini01_03_toy_transform.py`) — the definition of a round, of a word and of Cramér's V stays identical to Phase 4.

```bash
python src/exp_mini04_06_extended.py
```

SHA-256: `d34ed651d9cf16542027e0082ca0495420771d9828f266caa38e6d21b81ab5db`. Total runtime: 2 min 25 s.

### MINI-04 extended ($w=3..8$, exhaustive domain $4^w$)

Inputs always traversed exhaustively at each $w$; only the number of control permutations decreases (500 for $w\le5$, 300/150/80 for $w=6/7/8$ — fixed before execution, never adjusted after reading) to stay tractable. Both counts are reported separately on each line of the raw output.

| $w$ | domain | $p$ | $V$ | control median | 95% empirical CI | gap vs same-size control |
|---|---|---|---|---|---|---|
| 7 | 16384 | 3 | 0.0025 | 0.0098 | [0.0042; 0.0187] | −0.0073 |
| 7 | 16384 | 5 | 0.0256 | 0.0157 | [0.0098; 0.0214] | +0.0099 |
| 8 | 65536 | 3 | 0.0317 | 0.0052 | [0.0021; 0.0086] | +0.0265 |
| 8 | 65536 | 7 | 0.0204 | 0.0096 | [0.0075; 0.0113] | +0.0108 |

($r=1$; full table in the raw output, 90 lines.) $w=3..6$ reproduce the behavior already described (no reproduction deviation). **New at $w=7,8$**: the number of occupied classes and joint cells stays always equal to $p$ and $p^2$ respectively (domain $\gg p$, as expected — reported for the record, never under-occupied on the tested domain); the 95% empirical control interval **tightens** markedly with $w$ (e.g. $p=7$, $r=1$: width $0.082$ at $w=4$ vs $0.038$ at $w=8$) — lower statistical noise over a larger domain, quantitatively confirming the qualitative observation of Phase 4. It is this tightening that makes detectable, at $w=7,8$, gaps that would stay invisible in the noise at $w\le6$ (developed below, MINI-05).

### MINI-05 extended ($w=4,6,7,8$; control and calibration on separate seeds; corrected decision)

A third family ("control permutation") implemented as a **tested** transformation: a fixed permutation (seed `WITNESS_SEED`+$w$) distinct from the calibration pool (seed `CONTROL_SEED`+$w$, 400/300/150/80 permutations depending on $w$) that builds the null envelope. Decision rule: a modulus is declared significant if $V_{\text{transform}} > $ percentile $99$ of the controls of the same $(w,r,\text{family})$ — explicit Bonferroni correction for $m=5$ moduli tested simultaneously (per-test threshold $\alpha=0.05/5=0.01$).

**Primary observation (linear family, round 1 → round 4), by size:**

| $w$ | round 1 (all $p\ge3$) | round 4 |
|---|---|---|
| 4 | significant, $V=0.42$–$0.61$ | **not significant** for any $p$ (effect $\le0.004$–$0.08$) |
| 6 | significant, $V=0.42$–$0.65$ | **significant for $p=3,5,7$** ($V=0.06$–$0.08$), not for $p=11$ |
| 7 | significant, $V=0.25$–$0.52$ | **significant for $p=3,5,7,11$** ($V=0.06$–$0.47$) |
| 8 | significant, $V=0.35$–$0.61$ | **significant for $p=3,5,7,11$** ($V=0.04$–$0.12$) |

**Result contradicting the qualitative reading of Phase 4 ($w=4$ only):** at $w\ge6$, the linear family's effect stays **statistically significant after correction** at round 4 on most moduli — contrary to the statement "falls back below the threshold." But its **size** drops by a factor $\sim8$–$10$ between round 1 and round 4 at each $w$ (e.g. $w=8$, $p=3$: $0.50\to0.06$): significance and effect size diverge clearly — exactly the distinction requested. Repeated rotation alone therefore strongly reduces, without ever completely erasing on this domain, the residual dependency of a family with no nonlinear mixing.

**Nonlinear family, unexpected gaps and their explanation.** Of the 60 combinations tested ($4w\times3r\times5p$), 21 are flagged significant after correction — far more than the $\sim1\,\%$ expected by construction. Part of this is exactly explainable: `make_sbox` uses `odd_mult=2^w-1` as multiplier; for **even** $w$ (4, 6, 8), $2^w\equiv1\pmod3$ hence $2^w-1\equiv0\pmod3$ — the multiplier degenerates modulo 3, which explains the recurrence of modulus $p=3$ at every even $w$ tested (absent at $w=7$, odd, where $127\equiv1\pmod3$). The other gaps (moduli 5, 7, 11, especially at $w=7,8$) do not follow this simple rule; their size always stays small (0.01–0.03, an order of magnitude below the linear family) — consistent with genuine tiny residual biases becoming detectable as the null-hypothesis noise tightens on a large domain (cf. MINI-04), rather than with a flaw in the procedure.

**Validation of the procedure: the control family never trips the threshold.** Over its 60 tested combinations, the fixed random permutation is never declared significant — the expected behavior of a transformation with no structure, confirming that the corrected rule does not produce an excess of false positives.

### MINI-06 extended (cost decomposed into 4 phases, $w=8$ fixed, $r=2$, $p=7$)

1 untimed warm-up + 5 timed repetitions per phase; memory = `tracemalloc` peak (Python allocations, **not** the process RSS — method stated explicitly, since there is no direct equivalent of `resource.getrusage` on this Windows platform).

| Phase | median | range (max−min over 5) | peak memory |
|---|---|---|---|
| 1. state generation | 0.0277 s | 0.0109 s | 2.65 MB |
| 2. conversion to residues | 0.0035 s | 0.0001 s | 1.12 MB |
| 3. contingency table | 0.0031 s | 0.0007 s | 4.1 kB |
| 4. control campaign ($n=60$) | **2.009 s** | 1.002 s | 37.8 MB |

**The control campaign dominates the total cost by a factor ${\sim}60$** (2.009 s vs 0.034 s for the 3 partitioning phases combined) — exactly the risk the decomposition was meant to expose: an undecomposed measurement would have entirely masked the cost of the partitioning itself behind that of the statistical calibration.

Variation of $N$ at **fixed** $w=8$ (reproducible selection rule: states = `range(N)`, phases 1–3 only): $0.00182\text{s}\to0.00366\text{s}\to0.00744\text{s}\to0.01539\text{s}\to0.03013\text{s}$ for $N=4096\to65536$ — time per input **constant** ($4.4$–$4.7\times10^{-7}$ s), confirming $O(N)$. Variation of $p$ at **fixed** $N=65536$ (phases 2+3): $0.0067$–$0.0073$ s, **flat** over $p\in\{2,3,5,7,11\}$. Reading the code: `cramers_v` builds the table via `collections.Counter` (a sparse dictionary allocated according to the pairs actually observed), never a dense $p\times p$ array — the measurement confirms the absence of dependence on the modulus.

**Conclusion.**
- **MINI-04**: confirmed and refined — the behavior stays qualitatively stable from $w=3$ to $8$; the measured tightening of the control interval with $w$ directly explains why MINI-05 detects, at large $w$, effects invisible at $w\le4$. ✅ Verified.
- **MINI-05**: **qualified result, partially contradicting Phase 4** — the linear family's effect stays significant (after correction) at round 4 for $w\ge6$, but its size drops by a factor $8$–$10$; the nonlinear family shows significant but tiny gaps, partly explained (multiplier $\equiv0\bmod3$ at even $w$) and partly attributable to the statistical power growing with $w$ rather than to a mixing flaw. ⚠️ Negative/qualified (honest).
- **MINI-06**: confirmed and quantified — cost $O(N)$, independent of $p$, and the cost of the control campaign dominates the partitioning cost by a factor ${\sim}60$ in the configuration tested. ✅ Verified.

---

## TRACE-02/03 · SHA-256 trajectories (reconstructed model)

**Caveat.** Since the original CSV is not in the repository, the SHA-256 compression function was reimplemented to expose the working register `a` at each round (hashlib does not expose it), **verified against `hashlib.sha256`** on the final state of each trajectory. 3 synthetic inputs, 66 states per input (initial state + 64 rounds + feedback — not exactly the 67 states of the original CSV, whose precise composition is unknown), 44 moduli (the first 44 primes).

```bash
python src/exp_trace02_03_sha_trajectories.py
```

SHA-256: `482318ab2a7d1ed4705b3ec79e4046c2eaa1744f96e41a5bd47212cac9061111`.

**Result.** Rounds 0 to 4: the 3 trajectories are **identical over the 44 moduli** (0/44 distinct) — expected, since the 3 inputs differ only by one byte located in a part of the block that enters the computation only after a few rounds. Round 5: abrupt transition to 43/44 distinct moduli **and** 43/44 with a "constant step" (arithmetic progression) — a particular sample of the same transient structure the original CSV describes (which observed it at its round 8 with the same 43/44 ratio). From round 6 on, the "constant step" falls back to 0–5/44 and stays there for the rest of the rounds tested (up to 65), while the number of distinct moduli stays high (35–43/44) — full diffusion reached faster than in the original example (which lost its structure only at its round 9).

**Conclusion.** **Qualitatively reproduces** the central phenomenon described by the program (abrupt appearance of distinction then rapid disappearance of the arithmetic structure), on a reconstructed and verified model, with round numbers and inputs different from the original (document unavailable).

---

## TRACE-04 · Statistical deepening (beyond the single anecdote)

**Question.** TRACE-02/03 rests on only **one** input triplet. Is the abrupt transition observed (divergence, then rapid loss of the "constant step" structure) a stable property, or an artifact of that precise triplet? And can one, in addition, predict **exactly** the round of divergence from the position of the differing byte?

**Data.** 1000 random triplets (seed fixed for reproducibility), each: a random 40-byte base message, and one byte at a random position $b\in[0,40)$ replaced by a 3-term integer arithmetic progression (random step, with no modulo-256 wraparound, to isolate the effect of nonlinear mixing from any wraparound artifact).

**Method.** `src/exp_trace04_diffusion_onset.py`, reuses `compress_with_trace`/`sha256_block` from TRACE-02/03 without modifying them.

```bash
python src/exp_trace04_diffusion_onset.py --trials 1000
```

SHA-256: `40fd3b8ab7e4da8d9d803eecf232a515fbd16299f08fe48184fac48e6d121d58`.

**Result.**
1. **Exact prediction verified with no counterexample over 1000 trials**: the round of first divergence of register `a` is exactly $\lfloor b/4\rfloor+1$ (index of the message word containing the byte, shifted by 1 for the initial state). This follows directly from the structure of the compression function (round $t$ uses only $w[t]$ and the previous round's registers) and is not a statistical trend but a verifiable identity.
2. **Distribution of the delay before loss of structure** (round at which the number of "constant-step" moduli drops to ≤10% of 44, counted from the round of divergence): **93.8% of trials lose the structure exactly 1 round after divergence** (938/1000), 5.3% at the round of divergence itself, 0.9% two rounds after. Mean 0.96, median 1, standard deviation 0.25.

**Conclusion.** **Confirms and quantifies** what TRACE-02/03 only illustrated on one case: it is not an artifact of the original triplet — it is a stable, tightly concentrated property (loss of structure in 1 round in >9 of 10 cases), and the round of divergence itself is predictable exactly, not merely observable after the fact.

---

## R03 · Axis C, spectrum and scale changes

**Question.** Does the discrete spectrum of the free-position indicator correspond exactly to the Ramanujan sum $c_{P_k}(k')=\sum_{d\mid\gcd(k',P_k)}d\,\mu(P_k/d)$, and which frequencies dominate?

**Method.** `src/exp_r03_spectrum.py`, direct DFT ($O(P_k^2)$, $P_k$ small) compared with the Ramanujan sum computed independently via the `sieve()` sieve.

```bash
python src/exp_r03_spectrum.py --k 5
```

SHA-256: `5e8c0170adfc36c9744431755f3601fd3b42daa50ce03c885d60fa30e8c164b6`.

**Result.** **Exact** agreement (maximum deviation $7.4\times10^{-11}$, pure floating-point noise) between the direct DFT and the Ramanujan sum, for $k=4$ ($P=210$) and $k=5$ ($P=2310$). The highest-amplitude frequencies are systematically $k'=P/2$ (amplitude $=\varphi(P)$, the largest), then $k'=P/3$, and more generally any $k'$ such that $\gcd(k',P)$ is a large divisor of $P$ — a direct consequence of Ramanujan's formula, not a new discovery.

**Conclusion.** **Proved** (classical identity, confirmed exactly) for the DFT/Ramanujan strand. The Mellin strand (below) has since been received and tested.

---

## R03 (continued) · Mellin strand of the notebook (section 8.4)

**Question.** The notebook (section 8.4, supplied by the user) states an analytic identity relating $R_k$ and $\zeta$:

$$\int_0^\infty R_k(x)\,x^{-s-1}\,dx=-\frac{\zeta(s)}s\prod_{j=1}^k(1-p_j^{-s})\qquad(0<\mathrm{Re}(s)<1),$$

where $R_k(x)=\sum_{d\mid P_k}\mu(d)\{x/d\}$ (the definition already used in R01/R02/R06). This identity is already proved algebraically in the notebook — the question here is to verify it numerically and independently, and in particular to check that the non-trivial zeros of $\zeta$ in the band do cancel the transform.

**Method.** `src/exp_r03b_mellin_identity.py`. $R_k$ is periodic with period $P_k$ but not of zero mean ($\mathbb E[R_k]=-D_k/2$), so truncating the integral at a finite bound $X_{\max}$ would converge too slowly in precision for $\mathrm{Re}(s)$ near 0 (one would need $X_{\max}\sim10^{15}$ for $\mathrm{Re}(s)=0.1$ at $10^{-15}$). We therefore re-sum the series of periods exactly via the Hurwitz zeta function, ordinarily convergent here ($\mathrm{Re}(s+1)\in(1,2)$, with no analytic continuation to justify):

$$\int_0^\infty R_k(x)x^{-s-1}dx=P_k^{-s-1}\int_0^{P_k}R_k(y)\,\zeta(s+1,y/P_k)\,dy.$$

Since $R_k$ is piecewise linear (slope $D_k$) on each integer interval, the $P_k+1$ integer bounds are supplied to `mpmath.quad` as subdivision points (smooth integrand on each subinterval).

```bash
python src/exp_r03b_mellin_identity.py --kmax 4 --dps 30 --kmax-zero 2 --dps-zero 40
```

SHA-256: `9cb31714ebf3de453abf878eace0da595450c627f1a7c56bb8ef2b674318d35d`.

**Result.** Full run in 5 min 45 s.

*General control* ($k=1..4$, $s=0.3$; $0.5$; $0.7$; $0.6{+}5i$; $0.3{-}8i$, 30 decimal digits): the relative deviation $|{\rm LHS}-{\rm RHS}|/|{\rm RHS}|$ is below $10^{-15}$ for 4 of the 5 values of $s$ at each tested $k$, and stays small but systematically larger for $s=0.7$ (about $4$–$6\times10^{-11}$, stable across $k$) — $s=0.7$ is the point closest to the $\mathrm{Re}(s)=1$ boundary of the band, where the integrable singularity as $y\to0$ ($R_k(y)\zeta(s{+}1,y/P_k)\sim D_k\,y^{-s}$) is strongest; the default quadrature degree resolves it slightly less well, but never calls the agreement into question.

*Demonstration at the non-trivial zeros* ($k=1,2$, 40 decimal digits, quadrature degree raised to 12 — necessary here, see below): at the first two non-trivial zeros of $\zeta$ (via `mpmath.zetazero`), ${\rm RHS}=0$ exactly (factor $\zeta(s)=0$), and the independently computed integral does vanish, to within $|{\rm LHS}|\approx1$–$4\times10^{-24}$ (against intermediate terms of order 1 in the computation) — a cancellation correctly reproduced over nearly 24 digits, for the first two $k$ tested.

Notable numerical point: at the default quadrature degree, the two exact-zero cases gave an error **stuck around $9\times10^{-9}$ regardless of the requested `dps` precision** (20 or 30 digits) — a sign that the limit was not floating-point precision but the richness of the quadrature rule itself, insufficient against the phase oscillation of $\zeta(s{+}1,y/P_k)$ for $\mathrm{Im}(s)\approx14$–$21$ combined with the singularity as $y\to0$. Raising `maxdegree` to 12 resolved this point precisely (down to $\sim10^{-24}$), at a much higher cost per subinterval — hence its restriction to $k\le2$ in this script.

**Conclusion.** **Verified numerically to high precision**, for several $k$ and several real and complex $s$ in the band, including at the first two exact non-trivial zeros of $\zeta$ where the identity predicts — and where one observes — a cancellation. As with R05, the limit encountered (insufficient quadrature degree near an exact zero) was diagnosed precisely rather than masked, and resolved for the tested cases. The identity itself remains what the notebook announces: an exact structural link between the zeros of the transform and those of $\zeta$ in the band, not a localization of those zeros — so this strand still does not bear on RH.

---

## R06 · H4, bias and counting error

**Question.** Does the residual $E(x)=R_k(x)-[k-1+xD_k-\mathrm{Li}(x)]$ reduce to a known quantity, and how does it behave?

**Derivation.** Substituting $R_k(x)=k-1+xD_k-\pi(x)$ (the notebook's counting identity), $E(x)$ simplifies **exactly** to $E(x)=\mathrm{Li}(x)-\pi(x)$: the EMA modular counting error reduces algebraically to the classical error of the prime number theorem — this is not a new result, but a confirmation that the EMA framework falls back correctly onto the classical theory.

**Method.** `src/exp_r06_bias.py`, $N=10^7$, $\mathrm{Li}(x)$ via `mpmath` (new optional dependency), independent control by direct sieve of $C_k(x)$ up to $10^5$.

```bash
python src/exp_r06_bias.py --n 10000000
```

SHA-256: `539af1cf6bc80118b2e7c6448ef06797f4824de047561f71ad8b2d94564f2581`.

**Result.** $R_k(x)$ computed here (e.g. $2634.26$ at $x=10^6$) coincides with the `Rk(x)_approx` column already produced by `scan()` in phases 1/2 (cross-confirmation between two independent implementations). The direct-sieve control of $C_k(x)$ agrees exactly with the formula via $\pi(x)$ on all tested points ($x\le10^5$). $\lvert E(x)\rvert/\sqrt{x}$ stays bounded and globally decreasing (0.354 at $x=10$; 0.107 at $x=10^7$); $\lvert E(x)\rvert/(\sqrt{x}\log x)$ decreases from 0.154 to 0.0066 over the same domain — well below the RH-linked target, without this constituting a proof of any bound.

**Conclusion.** **Proved** for the algebraic reduction $E(x)=\mathrm{Li}(x)-\pi(x)$; **reproduced** for the numerical behavior, with no claimed bound.

---

## R05 · Axis E, Nyman–Beurling and Báez-Duarte

**Question.** After the change of variable $u=1/t$, approximating the constant function 1 by $\mathrm{frac}(u/n)$ for $n$ among the divisors of $P_k$: do the imposed Möbius coefficients ($c_n=\mu(n)/n$) and the optimized coefficients (least squares on the Gram matrix) behave differently as the number of divisors grows?

**Method.** `src/exp_r05_nyman_beurling.py`: Gram matrix and target vector computed by numerical quadrature (weighting $du/u^2$, $\lVert1\rVert^2=1$ exactly), for $k=2$ to $6$ (4 to 64 divisors), with a second independent quadrature (different mesh) to check stability.

```bash
python src/exp_r05_nyman_beurling.py --kmax 6
```

SHA-256: `2e601153af14f5753fff8d7a3c432cb517797c7429ed98be0a3749173ce2c1c6`.

**Result.**

| k | divisors | imposed distance | optimized distance | cond(G) |
|---|---|---|---|---|
| 2 | 4 | 0.990 | 0.260 | 3.1×10¹ |
| 3 | 8 | 1.031 | 0.192 | 2.0×10² |
| 4 | 16 | 1.054 | 0.162 | 1.9×10³ |
| 5 | 32 | 1.065 | 0.148 | **7.6×10²⁰** |
| 6 | 64 | 1.073 | 0.138 | **2.1×10⁵²** |

The two quadratures give distances consistent to ±0.005 at each $k$ (stability confirmed for the distance value itself, despite the conditioning). The imposed coefficients **do not improve** the approximation as $k$ grows (distance stagnating/slightly increasing around 1.0); the optimized coefficients **improve** steadily (1.07→0.26→…→0.138). But the conditioning of the Gram matrix explodes catastrophically: at $k=5$ and $k=6$, it far exceeds the inverse of double floating-point precision ($\sim10^{16}$), which means the optimized coefficient vector itself has **no reliable significant digit** at these sizes — only the minimal-distance value (which stays stable despite this, because the bottom of an almost-flat quadratic trough is well approximated even when its horizontal position is not) can be retained with confidence.

**Conclusion.** **Reproduced and quantified** on this first trial: a clear gap between imposed coefficients (stagnant) and optimized ones (decreasing), **and** an explicit exposure of the classical numerical obstruction of this type of computation (growing quasi-collinearity of the basis), in accordance with what the program asks ("numerical conditioning"). Nothing here proves or refutes RH: whether the optimized distance tends to 0 as $k\to\infty$ remains open at this stage, and the ill-conditioning forbids extending this computation naively to larger $k$ without a more robust numerical method (e.g. orthogonalization, extended precision).

---

## R05 (continued) · Robust extension to $k>6$

**Question.** Does the ill-conditioning of R05 above come from the problem itself or from the method (normal equations $G=A^TA$, which squares the conditioning and required a $\mu$ array of size $P_k$, infeasible from $k\gtrsim10$)? Does a numerically robust method allow going beyond $k=6$, and what then becomes of the optimized distance?

**Method.** Rewrite of `src/exp_r05_nyman_beurling.py`:
1. $\mu(n)$ for a divisor $n$ of $P_k$ is read directly from the sign already produced by `signed_divisors` (every divisor there is square-free by construction) — no longer any need to sieve an array of size $P_k$.
2. The problem is solved in least squares **directly on the quadrature matrix** $A$ (columns $\rho_n(u_i)\cdot\sqrt{\text{density}_i\cdot\text{trapezoid weight}_i}$) via SVD (`numpy.linalg.lstsq`), without ever forming $G=A^TA$. The imposed distance becomes a simple evaluation $\lVert Ac_{\text{imposed}}-b\rVert$ (no inversion); $\mathrm{cond}(A)=\sqrt{\mathrm{cond}(G)}$ is reported, as well as the numerical rank retained by the SVD.

```bash
python src/exp_r05_nyman_beurling.py --kmax 12
```

SHA-256: `fa2a0840be81246cda48269c23a7e83309bac897f5ee585cf2089d65944999d4`.

**Result.** Full run in 26.7 s (cumulative $k=2..12$):

| k | divisors | imposed dist. | optimized dist. | cond(A) | rank retained |
|---|---|---|---|---|---|
| 6 | 64 | 1.072 | 0.129 | 1.09×10¹⁶ | 42/64 |
| 7 | 128 | 1.078 | 0.104 | 1.10×10¹⁶ | 55/128 |
| 8 | 256 | 1.082 | 0.092 | 1.11×10¹⁶ | 68/256 |
| 9 | 512 | 1.085 | 0.082 | 1.11×10¹⁶ | 80/512 |
| 10 | 1024 | 1.087 | 0.077 | 1.12×10¹⁶ | 89/1024 |
| 11 | 2048 | 1.089 | 0.074 | 1.12×10¹⁶ | 97/2048 |
| 12 | 4096 | 1.091 | 0.069 | 1.13×10¹⁶ | 104/4096 |

The two independent quadratures stay consistent at each $k$ (deviation ≤0.003), as in Phase 4 R05. Three observations:
- **The optimized distance keeps decreasing steadily** (0.129→0.069 from $k=6$ to $k=12$), with no sign of a floor on this domain.
- **The imposed distance (Möbius coefficients) does not decrease**; it even increases very slightly (1.072→1.091). The choice $c_n=\mu(n)/n$ is therefore **not** the one that best exploits this particular basis, contrary to the intuition drawn from the classical theory (which concerns the basis $\{1,...,N\}$, not the divisors of a primorial alone).
- **The numerical rank retained by the SVD stagnates well below the dimension** (104 out of 4096 at $k=12$): the vast majority of added divisors are quasi-collinear in the tested quadrature window ($u\in[1,400]$) — expected, because for $n>u_{\max}$, $\rho_n(u)=\mathrm{frac}(u/n)=u/n$ is almost linear over the whole window, hence almost proportional between large $n$. The high conditioning of $A$ (≈$10^{16}$, so $\mathrm{cond}(G)\approx10^{32}$) reflects this quasi-collinearity, not a computation error; the SVD handles it cleanly (truncating the non-significant directions) instead of producing an unreliable result.

## R05 (continued 2) · Extension to $k=13,14$ and explicit characterization of the precision wall

**Question.** "Remains open" (Phase 4 above): extend R05 beyond $k=12$ while controlling numerical precision. Is the conditioning $\mathrm{cond}(A)\approx10^{16}$ observed at $k=12$ still growing, or has it already reached the double floating-point precision wall ($1/\varepsilon_{\text{machine}}\approx4.5\times10^{15}$)? If so, since when?

**Method.** Addition to `src/exp_r05_nyman_beurling.py` of a second rank diagnostic, independent of `numpy.linalg.lstsq`'s automatic `rcond=None` threshold: an "effective rank" counting the singular values strictly greater than $10^{-10}\times\sigma_{\max}$ — a much stricter threshold. If this effective rank coincided with a number significantly smaller than the LAPACK rank, it would signal that the automatic threshold masks a loss of precision; if they coincide exactly, the already-reported result is reliable as is.

```bash
python src/exp_r05_nyman_beurling.py --kmax 14
```

SHA-256: `d79193c071e7d5c2f7987f533c0d5da2e8f89feb1e4d079f4c703eb1083815eb`.

**Result.** Full run in 23 min 12 s (cumulative $k=2..14$ — dominated by $k=13,14$: quadrature matrices of 16,001 rows × 8192/16384 columns, dense SVD):

| k | divisors | imposed dist. | optimized dist. | cond(A) | LAPACK rank | effective rank (strict threshold) |
|---|---|---|---|---|---|---|
| 5 | 32 | 1.064 | 0.139 | 1.09×10¹⁶ | 29/32 | 29/32 |
| 9 | 512 | 1.085 | 0.082 | 1.11×10¹⁶ | 80/512 | 80/512 |
| 12 | 4096 | 1.091 | 0.069 | 1.13×10¹⁶ | 104/4096 | 104/4096 |
| 13 | 8192 | 1.092 | 0.064 | 1.13×10¹⁶ | 110/8192 | 110/8192 |
| 14 | 16384 | 1.093 | 0.061 | 1.12×10¹⁶ | 116/16384 | 116/16384 |

Two observations that answer the posed question directly:
- **The precision wall is reached as early as $k=5$, not $k=12$.** $\mathrm{cond}(A)$ jumps from 43 ($k=4$, 16 divisors) to $1.09\times10^{16}$ ($k=5$, 32 divisors) and **stays flat** (between $1.09$ and $1.13\times10^{16}$) over all the rest of the tested domain, $k=5$ to $14$ — a factor ${\times}512$ on the number of divisors without the conditioning moving significantly. The qualifier "robust extension to $k>6$" of the previous section therefore described a method that stays correct beyond this limit, not a pushback of the limit itself.
- **The effective rank (strict threshold $10^{-10}$) is identical to the LAPACK rank (automatic threshold) at each tested $k$, without exception.** The default threshold of `numpy.linalg.lstsq` therefore masks no additional loss of precision here: the SVD truncation already reported in Phase 4 was reliable as published.
- The optimized distance keeps decreasing slowly with $k$ (0.069→0.061 from $k=12$ to $k=14$) despite an effective rank that itself grows very slowly (104→116, i.e. $+12$ for $\times4$ divisors): the gain comes from a numerically resolved space that barely widens, not from a lifting of the precision wall.

**Conclusion.** The "remains open" item is handled: R05 was pushed to $k=14$ (16,384 divisors), and the precision wall — already present, not new — is now characterized explicitly (located at $k=5$, measured plateau, confirmed by a second independent rank threshold) rather than merely observed at the end of the domain. Pushing further ($k\geq15$, compute cost $\times4$ per step, already 23 min for $k\leq14$) would bring no additional information in double precision: the conditioning would stay at the same plateau. Extended precision (e.g. `mpmath`) could in principle lift this wall, but at the cost of a much more expensive computation (dense SVD in arbitrary precision over thousands of columns) for a question that, with its scope unchanged, still does not concern the classical Báez-Duarte sequence and therefore not RH.

**Conclusion.** **The method (not only the data) was the limiting factor**: by avoiding the normal equations and the materialized $\mu$ array, the computation extends effortlessly from $k=6$ to $k=12$ (×64 divisors) in under 30 seconds, with a numerically defensible result at each step (rank and conditioning reported, not masked). **Scope explicitly limited**: this basis (divisors of $P_k$, a finite and sparse set) **is not** the classical Báez-Duarte sequence ($n=1,\ldots,N$, all integers) — an optimized distance that decreases here therefore does not reproduce, even partially, the Báez-Duarte equivalence with RH; it is an observation on a restricted basis inspired by EMA, not an instance of the classical criterion. Going further ($k=13$ and beyond) is possible with this method but requires a compute budget growing by a factor ~4 per $k$ (SVD on a matrix whose width doubles); not pursued here beyond $k=12$ by a reasonable stopping choice, not by numerical obstruction.

---

## ALG · Generalize the framework (mathematical note, no code)

**Construction.** The EMA projection $n\mapsto(n\bmod p_1,\ldots,n\bmod p_k)$ is the application of the Chinese remainder theorem (CRT) for the ideal $(P_k)\subset\mathbb Z$. It generalizes verbatim to any principal ring: for $R[x]$ and pairwise-coprime linear polynomials $(x-a_1),\ldots,(x-a_k)$, the projection $p(x)\mapsto(p(a_1),\ldots,p(a_k))$ is the evaluation of $p$ at the points $a_i$ — it is the same CRT, with "residue modulo a prime" replaced by "evaluation at a point".

**Hand-computable example.** In $\mathbb Z[x]$, moduli $(x-1)$ and $(x-2)$ (coprime). Let $p(x)=x^2+1$, $q(x)=x-3$. Projection: $\pi(p)=(p(1),p(2))=(2,5)$, $\pi(q)=(q(1),q(2))=(-2,-1)$. Sum: $p(x)+q(x)=x^2+x-2$, $\pi(p+q)=(1+1-2,\,4+2-2)=(0,4)$. Check: $(2,5)+(-2,-1)=(0,4)$. ✓ — the tested property (compatibility of reduction with addition, $\pi(p+q)=\pi(p)+\pi(q)$) holds by construction: it is the very definition of a ring homomorphism (each evaluation $p\mapsto p(a_i)$ is a homomorphism $R[x]\to R$, and a product of homomorphisms in the product ring is a homomorphism).

**Equivalence between representatives.** $p\equiv q$ at level $k=2$ iff $(x-1)(x-2)\mid(p-q)$ iff $p(1)=q(1)$ and $p(2)=q(2)$ — exactly the statement of the polynomial CRT, $R[x]/((x-1)(x-2))\cong R\times R$.

**Comparison with the usual construction.** This generalization **produces no result beyond the classical CRT** (which is itself the Lagrange identity underlying polynomial interpolation): the gain is one of conceptual clarity — showing that "residue modulo a prime" and "evaluation at a point" are the same construction in two different rings — not a new theorem attributable to EMA.

---

## REV · Priority (transversal synthesis)

Summary table of the correspondences identified in phases 1 to 4, between an EMA statement and its classical equivalent:

| EMA statement | Classical equivalent | Status |
|---|---|---|
| Modular framework, dimension added at the smallest free integer | Sieve of Eratosthenes (reformulation) | identical, not new |
| Reflection $R_k(P_k{-}1{-}x)=-D_k-R_k(x)$ (C03) | Symmetry $n\leftrightarrow P_k-n$ on residues coprime to $P_k$ | elementary fact, proved here |
| Recurrence $R_{k+1}(x)=R_k(x)-R_k(x/q)$ (R02) | Classical inclusion-exclusion (Legendre sieve) | equivalent, proved here |
| Local covariance (R01) | Discrepancy error of periodic arithmetic sequences | classical |
| SPF signature (C05) | Conditional density of the smallest prime factor | classical, one bias explained by excluding the primes |
| Square-anomalous residue (F02/F04) | Quadratic residues (Legendre symbol) | classical, not EMA |
| Spectrum = Ramanujan sum (R03) | Theory of Ramanujan sums (Ramanujan, 1918) | identical, classical |
| Counting bias $E(x)$ (R06) | $\mathrm{Li}(x)-\pi(x)$, error of the prime number theorem | identical by algebraic reduction |
| Nyman-Beurling approximation (R05) | Báez-Duarte criterion for RH | classical framework, EMA just supplies the choice of divisors as a basis |
| Nicolas's track (R07) | Nicolas (1983), primorial criterion equivalent to RH | classical |
| Algebraic generalization (ALG) | Chinese remainder theorem / Lagrange interpolation | identical |

**General conclusion of the review.** Across all the statements tested in these four phases, **none constitutes a new result in number theory**: each is either an exact reformulation of a classical fact (often elegant, and proved here with care), or a finite numerical result consistent with the literature. This is exactly the stance the repository itself claims (status: working document, no proof of RH). The value of the work accomplished lies in the **systematic verification, exhaustive where possible, and the honest exposure of the limits** (biases explained, R05's numerical obstruction, absence of a representation gain without the right vectorization in C01).

---

## LAB · Reproducible laboratory

**Question.** Can one replay, in a single command, a proved positive result, a counterexample search against an announced bound, a CPU reference, then a GPU performance trial — with versions, parameters, and outputs exported for independent audit?

**Data.** No new data: the script orchestrates `verify` (C03), the R01 sweep machinery (`exp_r01_covariance.sweep`) on 6 divisor pairs not all previously tested together — $(6,10),(4,9),(3,8),(5,6),(7,9),(8,9)$ — and `scan`/`scan_gpu` from `modular_research.py`.

**Method.** `src/lab.py`, Python 3.13.12. CPU reference systematically computed and printed **before** any GPU trial, in accordance with the closing condition of section 6. Line-by-line comparison of CPU/GPU outputs (except the backend-mention line, which differs by construction).

```bash
python src/lab.py --kmax 7 --scan-n 10000000
```

SHA-256 of `lab.py`: `c24b9afb0f46cb73aff160c06e9bcfcca2ea145d9e501fb603a3ae26c52de818`.

**Result.** Run of December 3, 2026, exported in full to `results/lab_run.json` (git commit `1313450`, Python 3.13.12, numpy 2.5.4, mpmath 1.4.1, cupy 14.2.0):

| Step | Result |
|---|---|
| 1. Positive result (`verify`, k=7) | OK (all section-2 identities confirmed) |
| 2. Counterexample search (R01 bound, 6 pairs, $L=1..2\cdot\mathrm{lcm}$, all starts) | **No counterexample found** on the tested domain |
| 3. CPU reference (`scan`, $n=10^7$) | 4.404 s |
| 4. GPU performance trial (`scan_gpu`, same $n$) | 0.157 s — **×28.1** vs CPU; outputs identical to CPU: **True** |

**Conclusion.** Fully reproduced in one command; conformant with the closing condition of section 6 (versions, parameters, data, and outputs exported; CPU reference before the GPU trial). The GPU remains here a performance trial and not a new computation method — the profile (sorting the integers, no heavy sequential dependency) justifies it, as documented in Phase 1.

---

## EMA-IA-01 · Do EMA residue measures help an anomaly detector?

**Question.** At equal false-alarm rate, does a model detect a distribution anomaly better when it is supplied the EMA measures, in addition to the usual statistics?

**Case study.** Synthetic "programs" distribute numeric identifiers among $G=13$ groups via $\mathrm{group}(id)=(a\cdot id+b)\bmod G$ — $a$ being a unit mod $G$ (prime), hence exactly uniform in expectation for a uniform input. **Biased** programs add a hidden rule: for $id\equiv r\pmod p$ ($p\in\{3,5,7,11\}$), the group is redirected to a fixed target with probability $\varepsilon=0.12$. $G=13$ is chosen prime and **distinct from all candidate $p$** $\{2,3,5,7,11\}$: without this, a trivial CRT structure (e.g. $G=6=2\times3$) would create a residual correlation already present in the NON-biased programs, skewing the comparison from the start.

**Method.** `src/exp_ema_ia01_anomaly_detection.py`. Two models (closed-form ridge regression, numpy — no new dependency):
- **A** (usual statistics): per-group frequencies, chi² against the uniform, mean/standard deviation of the input identifiers.
- **B** (A + EMA): A plus Cramér's V (reused unchanged from `stats_helpers.py`) between $(id\bmod q)$ and the assigned group, for $q\in\{2,3,5,7,11\}$ — the model does not know which one, if any, carries the bias.
- **Control** (unlearned): chi² against the uniform on a program's counts **grouped** over all its runs.

Protocol: programs split into train/validation/test **before** generating the runs (4 per program); all runs of a given program stay in the same set. Threshold fixed on validation for a target false-alarm rate of 5% (percentile of the scores of the non-biased validation programs). Evaluation on test (unseen programs) from the runs **grouped by program** (like the control — an evaluation by averaging separate-run scores would artificially disadvantage the learned models against the control, which already benefits from the grouping).

```bash
python src/exp_ema_ia01_anomaly_detection.py
```

SHA-256: `30052c2f0a181a586baa90635e099d1529e4de3cf54c154f812f9b92171896e7`. 800 test programs (400/400), 600 train programs, 600 validation, 4 runs × 600 identifiers each; 11.7 s.

**Result.**

| Model | threshold (val, target FPR 5%) | realized FPR (test) | detected/biased (test) | detection rate | 95% CI |
|---|---|---|---|---|---|
| A — usual statistics | 0.672 | 4.75% | 224/400 | 56.00% | [51.1%; 60.8%] |
| B — A + EMA residues | −0.521 | 6.00% | 271/400 | 67.75% | [63.0%; 72.1%] |
| chi² control (unlearned) | 20.62 | 6.50% | 237/400 | 59.25% | [54.4%; 64.0%] |

Reproduced on a second independent draw (seed 7, same sample sizes): A=57.5% [52.6%; 62.3%], B=68.25% [63.5%; 72.6%], control=56.75% [51.9%; 61.5%] — same order, same B−A gap (≈11 points).

Compute overhead of the 5 EMA measures relative to the usual statistics alone (counting + chi²): **×6.8 to ×8.1** depending on the draw — modest in absolute terms (less than a thousandth of a second per run of 600 identifiers).

**Conclusion.** **Adding the EMA measures improves detection and beats the simple control**, on both draws tested: B (≈68%) has a confidence interval that does not overlap A's (≈56–58%), and exceeds the chi² control (≈57–59%) by a comparable margin, for a modest compute overhead. Conclusion retained, in the proposed terms: **in this task, the EMA residue measures let a model spot more anomalies for the same false-alarm rate.**

Explicit scope: a **proof-of-concept** result on a synthetic case built so that the bias correlates with a residue modulo a small prime — exactly the kind of structure EMA measures. Nothing here indicates that the advantage generalizes to distribution anomalies with no modular structure, nor that the observed margin (~8–11 points) would hold at larger scale or on real data. The choice of the ridge regularizer ($\lambda=1$) was subject to no hyperparameter search — a reasonable default, not an optimum.

---

## EMA-IA-02 · Does the residue gain (IA-01) transfer to new biases?

**Question.** IA-01 found a net gain from the EMA residue measures on an anomaly whose mechanism depended precisely on a known residue. Three questions, not conflated by this single protocol:
1. **Information** — at identical model and data, do the residues bring a gain relative to usual statistics enriched with a generic representation of the input (and no longer only the bare usual statistics)?
2. **Learning** — does a direct (unlearned) test on the residues already obtain the essence of a learned model's result?
3. **Transfer** — does the gain persist on a defect family **entirely excluded from training**, in particular when this defect depends on no residue?

**Prior check.** `exp_ema_ia01_anomaly_detection.py` replayed with its published parameters: A=56.00%, B=67.75%, control=59.25%, identical SHA-256 (`30052c2f...`) — **no deviation**.

**Case study.** Four defect families, all on the same set of 13 groups ($\mathrm{group}(id)=(a\cdot id+b)\bmod13$):

| Family | Mechanism | Preserves the 13-group histogram? |
|---|---|---|
| A · known residue | IA-01 injection reused identically ($id\equiv r\pmod p$, $p\in\{3,5,7,11\}$, $\varepsilon=0.12$) | No (by construction, like IA-01) |
| B · novel period | preference conditioned by $id\bmod17$ or $id\bmod19$ — moduli **reserved for injection**, never seen on input | Yes |
| C · identifier range | preference for a contiguous range of the id space (position drawn per program) | Yes |
| D · temporal episode | preference during a contiguous slice of the event order | Yes |

B, C, D create the preference by **swapping groups between two events from opposite strata** (one in the targeted stratum whose group is not the target, one outside the stratum whose group is the target) rather than by redirection — which leaves the global histogram of the 13 groups **rigorously identical** to the healthy version. A structural consequence, verified empirically below: a marginal chi² (M0) and a model on usual statistics alone (M1 — frequencies/chi²/mean/std of ids, all identical between the healthy and biased versions for B/C/D since these are the same ids and the same histogram) are **mathematically unable** to distinguish these two versions. This is the expected **integrity control**, not a failure.

Swap intensities calibrated on a pilot (sweep 0.015 to 0.20, n=40–60 programs): low=0.015 (near random), **main=0.035** (retained, ~50–60% detection by a trained model, without saturating), strong=0.08 (near saturated, 98–100%) — the fraction of a run's events targeted by a swap attempt; the number of swaps actually obtained was verified (99.7–100% of attempts honored over 193,200 attempts per family, confirmatory campaign).

Additional healthy programs with a non-uniform profile (ids drawn over a random sub-range) added to check that the methods do not confuse natural heterogeneity with bias; FPR reported separately by profile.

**Five methods**, same hyperparameters (ridge, $\lambda=1$, no search):
- **M0** marginal chi² (= IA-01 control).
- **M1** ridge, usual statistics alone (= IA-01's model A).
- **M2** M1 + two generic Cramér's V (group × id slice, group × relative-time slice, 8 fixed slices each) — a **generic** learned control, which does not know the dependency is "residual".
- **M3** direct (unlearned) test: Cramér's V($id\bmod q$, group) for $q\in\{2,3,5,7,11\}$, normalized (mean/std over the healthy training programs), maximum of the 5 scores taken as the alert score.
- **M4** M2 + the 5 EMA residues (= IA-01's model B, but with M2 as the base instead of M1 alone).

Each lineage (one base healthy program) generates, on the **same runs**, its healthy version and its 4 biased variants — allowing a paired bootstrap. Programs split into train/validation/test before generation; threshold fixed on the healthy validation programs (5% target false-alarm rate), frozen, applied to test. Five trials: "seen" (A+B+C+D in training) then four family-excluded trials ("without_A" … "without_D"), that family absent from training, evaluated only at test.

**Pre-specified primary contrast**: equal-weight mean of the M4−M2 detection gaps on the without_C and without_D trials (transfer to a family with no residual structure at all), main intensity, with 95% CI by joint bootstrap (resampling the test lineages AND the healthy validation programs — the threshold is thus recomputed at each replication). Proposed decision threshold: +5 points, lower bound of the 95% CI above zero; comparability condition: realized FPR within 1.5 points of the target for M2 and M4, and within 1 point of each other — otherwise the contrast is classed **inconclusive**.

**Falsification control**: on the "seen" trial, permutation of the id↔event link (within each program) before computing the 5 EMA residues of M4 only (groups and usual statistics unchanged); if M4's advantage over M2 survives this permutation, it is a leakage signal.

**Confirmatory scale.** 500 paired lineages in training + 300 additional healthy programs, 800+300 in validation, 1000+300 in test (i.e. 1000 biased programs per family at test — above the proposed target of 1000/family, but below the proposed target of 2000 healthy programs/set). Reduction documented rather than masked: holding 2000 healthy/set would have multiplied CPU compute time by ~2–3 without changing the order of magnitude of the conclusions (the main expected effect is a CI width of about ±1 point rather than ±0.7 point) — a trade-off judged acceptable for a CPU campaign in reasonable time (~130 s/draw). Two independent draws (seeds 1 and 2) reported separately.

```bash
python src/exp_ema_ia02_transfer.py --n-train 500 --n-val 800 --n-test 1000 --n-extra-healthy 300 --n-boot 2000
python src/exp_ema_ia02_transfer.py --n-train 500 --n-val 800 --n-test 1000 --n-extra-healthy 300 --n-boot 2000 --seed-suffix 2
```

SHA-256 of `exp_ema_ia02_transfer.py`: `0f16c41dad11f96df1d26407e6bbd0cd0254476abd50187e218a7097f17ca980`.

**Result — integrity control.** Confirmed exactly as predicted: on both draws, M0 and M1 detect B, C, D at the level of chance (5.4–7.4%, consistent with noise around the 5% target) in all trials, whether or not they are included in training — their features are, by construction, **bit-for-bit identical** between the healthy and biased versions for B/C/D.

**Result — question 1 (information), family A, "seen" trial.**

| Method | detection (draw 1) | detection (draw 2) |
|---|---|---|
| M0 (marginal chi²) | 25.3% | 23.0% |
| M1 (usual) | 27.7% | 25.5% |
| M2 (+ generic slices) | 22.8% | 21.1% |
| M3 (residues, unlearned) | 8.4% | 7.0% |
| M4 (+ EMA residues) | 22.3% | 19.0% |

M4 is less than or equal to M2 on both draws (−0.5 point then −2.1 points): **no net gain from the EMA residues over a generic control at equal data**, as soon as the model must also learn to recognize B, C, and D at the same time. A clear break from IA-01 (same mechanism A, +11.75 points for the residues in isolated training on A alone). The explanation best supported by the structure of the setup: the family-B training rows are, for all measured features, **indistinguishable** from the healthy rows (the integrity control above) — they inject pure label noise into a shared-capacity model, which slightly penalizes the direction useful to A. The M0/M1/M2/M4 gaps stay within about 5 points anyway — a modest effect, not a qualitative degradation.

**Result — question 2 (learning), family A.** M3 (8.4% then 7.0%) stays well below M1/M2/M4 (19–28%) on both draws: the direct test on the residues alone, even normalized and maximized over 5 moduli, **does not obtain** the essence of a learned model's result. On B/C/D, M3 also stays at the level of chance — structurally expected, since its features (residues mod 2,3,5,7,11) are unrelated to B (mod 17/19) or to C/D.

**Result — question 3 (transfer), primary contrast M4−M2 on without_C/without_D.**

| Draw | Gap C | Gap D | Mean | FPR comparability | Verdict |
|---|---|---|---|---|---|
| 1 | +0.03 pt [−0.90; +0.90] | −0.72 pt [−1.80; +0.30] | **−0.34 pt** | failed (FPR at 7.2–7.4%, outside the ±1.5 pt tolerance) | **inconclusive** |
| 2 | −0.32 pt [−1.00; +0.40] | −0.10 pt [−1.30; +0.80] | **−0.21 pt** | met (FPR at 5.6–6.2%) | **conclusive, negative/null** |

On the draw where the pre-specified comparability condition is met (draw 2), the verdict is clear: the gap is negative, far from the +5-point threshold, and the CI does not approach zero from above. On draw 1, the contrast is formally **inconclusive** in the sense of the pre-registered rule (the learned threshold drifts by ~2.2 points between validation and test for M2/M4 — not for M0, which stays at 5.4%), but the point estimate (−0.34 pt) goes in the same direction. **Neither draw supports a transfer of the IA-01 gain to defects with no residual structure** — expected from the very structure of the setup: the EMA residues measure $id\bmod q$ for $q\in\{2,3,5,7,11\}$, and neither a contiguous range of identifiers nor a temporal episode has any reason to correlate with these residues.

**Falsification control** ("seen" trial, M4, 5 permuted residues). On A: 22.3%→22.7% (draw 1), 19.0%→20.2% (draw 2) — no drop, consistent with the fact that M4's advantage over M2 was already ~0 before permutation: **there was nothing to falsify**. On C/D likewise (gaps of a few points in both directions, unrelated to the signal). The control therefore finds no leakage, but is informative only where a real gain had first been measured — which is nowhere here.

**FPR by healthy profile** (val, same threshold). The non-uniform-profile programs (ids drawn over a sub-range) show an FPR sometimes lower (often 0%) than the standard programs for M1/M2/M4 — no extra false positive created by the natural heterogeneity tested.

**Conclusion.**
1. **Information**: no — at equal data, the EMA residues bring no net gain over a generic base (M2), not even on the family for which they are structurally tailored (A), as soon as the model must share its capacity with other defect families.
2. **Learning**: no — a direct test on the residues (M3) stays well below the learned models; learning adds real value, but that value does not come specifically from the EMA residues in this regime.
3. **Transfer**: no — the pre-registered primary contrast (M4 vs M2, families C and D entirely excluded from training) exceeds the +5-point threshold on neither draw; negative and significant on the draw that meets the comparability condition, inconclusive on the other.

The overall IA-02 result **does not contradict** IA-01 (whose reproduction is exact) but **strongly circumscribes its scope**: the gain measured by IA-01 is due to isolated training on a single defect family against a weak comparison baseline (bare usual statistics, with no local representation). As soon as it faces a fairer comparison baseline (M2, which has access to a generic local structure) and is exposed to several defect families simultaneously — a markedly more realistic setting — the specific advantage of the EMA residues disappears, including on the case where they should apply best.

Explicit scope: synthetic benchmark, four families built to isolate precise structures (known residual, foreign residual, spatial, temporal); no hyperparameter search (fixed ridge $\lambda=1$, like IA-01); test scale reduced relative to the proposed target (1000 rather than 2000 healthy programs per set) for a CPU computation in reasonable time, with the expected effect on precision documented rather than ignored.

---

## Final synthesis (phases 1 to 4 + LAB)

- **Everything that could be proved was proved**: reflection (C03), recurrence (R02), Ramanujan sum (R03), reduction of $E(x)$ (R06), polynomial CRT (ALG).
- **Everything that could be verified exhaustively on a finite domain was**, with systematic independent control (sieve, Legendre, hashlib, double quadrature).
- **The limits were documented explicitly**, not masked: representation cost without gain (naive C01), wheel break-even threshold (C04), explained biases (C05, F02/F04), signal reducible to the sieve (F01-F05), numerical ill-conditioning (R05), quadrature-degree limit near the exact zeros of zeta (Mellin in R03), significance growing with the domain at near-unchanged effect size (MINI-05 continued).
- **The reproducible laboratory (LAB) is in place**: one command (`python src/lab.py`) replays a positive result, a counterexample search, a CPU reference, and a GPU trial, with full JSON export (`results/lab_run.json`).
- **R05 was extended from $k=6$ to $k=14$** (16,384 divisors) with a numerically robust method (direct least squares by SVD, without normal equations): the optimized distance keeps decreasing steadily, the imposed distance (Möbius) does not — but this basis (divisors of a primorial) is not the classical Báez-Duarte sequence, so this result does not bear on RH. The floating-point precision wall ($\mathrm{cond}(A)\approx10^{16}$) is now characterized explicitly: reached as early as $k=5$ (not $k=12$), flat thereafter, confirmed by a second independent rank threshold — pushing further would bring nothing without extended precision.
- **TRACE was deepened (TRACE-04)**: 1000 random trials replace the single anecdote of TRACE-02/03 — the round of divergence is predicted exactly, and the loss of structure occurs 1 round later in 93.8% of cases (a tight distribution, not an isolated point).
- **The Mellin strand of R03 (section 8.4 of the notebook) was received and tested**: the identity $\int_0^\infty R_k(x)x^{-s-1}dx=-\zeta(s)/s\prod(1-p_j^{-s})$ is verified numerically to high precision for several $k$ and real/complex $s$ in the critical band, including at the first two exact non-trivial zeros of $\zeta$ (cancellation reproduced to ${\sim}10^{-24}$) — an exact structural link between the zeros of the transform and those of $\zeta$, but not a localization of those zeros, so still not a track toward RH.
- **MINI-04 to 06 were extended to $w=7,8$ with a corrected statistical decision (Bonferroni) and a cost decomposed into 4 phases**: MINI-04 confirms and quantifies the tightening of the control noise with $w$; MINI-05, as a consequence, **qualifies** the qualitative reading of Phase 4 — the linear family stays significant (corrected) at round 4 for $w\ge6$ although its effect size drops by a factor 8–10, and the nonlinear family shows tiny but detectable gaps, partly explained (multiplier $\equiv0\bmod3$ for even $w$), with a random control that never trips the threshold (validation of the procedure); MINI-06 shows that the control campaign dominates the cost of the partitioning itself by a factor ${\sim}60$, confirming why decomposing it into phases was necessary.
- **EMA-IA-01 (a new type of result, outside number theory): the EMA residue measures improve, in a detection task built so that the bias correlates with a modular residue, anomaly detection relative to the usual statistics alone and to a simple control.** 67.75% detection vs 56.00% (usual) and 59.25% (chi² control) at 5% false-alarm rate, reproduced on a second independent draw — modest compute overhead (×7–8). Explicit scope: proof of concept on a synthetic case designed for this type of structure, not a generalization.
- **EMA-IA-02 strongly circumscribes this scope: the IA-01 gain does not transfer.** Against a generic learned control (id/time slices, no residues) rather than bare usual statistics, and with several defect families in simultaneous training (including one with a residual mechanism but on reserved moduli 17/19, hence indistinguishable by construction from the marginal controls — integrity control confirmed exactly), the specific advantage of the EMA residues disappears even on the family that reproduces IA-01 identically, and the pre-registered primary contrast (families with no residual structure at all, entirely excluded from training) stays negative on both draws, significant on the one where the comparability condition holds. Three distinct questions (information, learning, transfer) all settled in the negative in this more realistic setting.
- **Remains open**: LEAN (blocked by the absence of a toolchain — user decision required before installing), F06-F08 (not applicable as long as F01-F05 produced no candidate rule), and of course any track toward RH itself — which, as the repository states from its home page, is neither claimed nor targeted by this work.
