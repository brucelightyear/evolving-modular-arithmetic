# EMA · Phase 3 — Measuring the value of the change of representation

**Execution date:** December 3, 2026 · Python 3.13.12 (Anaconda) · Windows 11 platform.

This phase follows the order proposed in section 7: C01, C04, C05, then C06 from the exact outputs, and an independent start of F01–F05.

---

## C01 · H1, choice of coordinates

**Question.** On a common task (free-position mask over an unseen window), does the residue vector yield a time/memory gain over binary writing and over a primorial mixed radix, construction included?

**Method.** `src/exp_c01_representations.py`: window $[10^9{+}1, 10^9{+}200\,001)$, $k=7$ then $k=8$ primes. Four implementations producing the same mask: (1) direct `gcd` per integer (binary/native), (2) residue vector incremented element by element in Python, (3) primorial mixed radix (positional digits, then reconstruction of $n$ and a new `gcd` — this writing does not directly give the individual residues), (4) residues exploited by slices (`bytearray` slicing, as `sieve()` does).

```bash
python src/exp_c01_representations.py --k 8 --start 1000000001 --length 2000000
```

SHA-256 of `src/exp_c01_representations.py`: `bd8296ac2edf9c4ebc6d08f7fde0e50c8302626c36cc896811e1771e78cac1f0`.

**Result** ($k=8$, $L=2{,}000{,}000$, window $[10^9{+}1,\,10^9{+}2{,}000{,}001)$):

| Method | Time | Factor vs binary/direct |
|---|---|---|
| binary/direct (`gcd`) | 0.1485 s | 1.00× |
| residues, Python loop | 1.1454 s | **0.13×** (8× slower) |
| mixed radix + reconstruction | 1.8213 s | 0.08× (12× slower) |
| residues vectorized by slices | 0.0460 s | **3.23×** faster |

Description bits per integer: binary = 30, residues = mixed radix = 27 (same radices, same cardinality $P_8$). The four masks are identical (checked by assertion).

**Conclusion.** The gain "retained only if it survives including construction" **does not hold automatically**: a naive translation of the residue idea into a Python loop is markedly slower than the native `gcd` call, because of interpreter overhead — an honest and expected negative result (unflattering for EMA, but correct). The gain **exists and is clear (3.2×)** only when the same idea is exploited by vectorized slices, exactly as the prototype's `sieve()` already does. The primorial mixed radix brings no advantage for this precise task: it does not give the individual residues and forces a reconstruction. General conclusion: **the representation alone does not suffice** — it is the exploitation algorithm (vectorization by slices) that carries the gain, not the choice of coordinates in itself.

---

## C04 · H2, cost of recursion

**Question.** From what window size $L$ (for a given $k$) does materializing a whole period $P_k$ (explicit wheel) become more costly than directly sieving the requested window?

**Method.** `src/exp_c04_recursion_cost.py`: fair comparison (both vectorized by `bytearray` slices) between (A) explicit wheel — $O(P_k)$ construction then vectorized folding read — and (B) direct sieve over the window — $O(L)$, independent of $P_k$. Independent reference: Legendre's counting recurrence $\varphi(x,k)=\varphi(x,k{-}1)-\varphi(x/p_k,k{-}1)$, validated against the direct count.

```bash
python src/exp_c04_recursion_cost.py
```

SHA-256 of `src/exp_c04_recursion_cost.py`: `733270064a848cd124fdd8a2aa4d7ea93f0811c6ba02a5c3c507e86037eb654e`.

**Result.** The direct window sieve almost always wins, and the gap grows with $k$ for small $L$: for $k=8$ ($P_8=9{,}699{,}690$), the explicit wheel costs 1702× more at $L=100$. But the ratio approaches 1 and can drop below 1 when $L$ approaches or exceeds $P_k$:

| k | $P_k$ | ratio at L=100 | ratio at L=$10^5$ | ratio at L=$10^6$ |
|---|---|---|---|---|
| 4 | 210 | 2.6× | 1.6× | 1.1× |
| 5 | 2,310 | 3.0× | 0.43× | 0.88× |
| 6 | 30,030 | 10.8× | 0.98× | 0.98× |
| 7 | 510,510 | 148× | 4.8× | 0.89× |
| 8 | 9,699,690 | 1702× | 106× | 9.8× |

Legendre's recurrence agrees exactly with the direct count on all $x$ tested (100 to 100,000).

**Conclusion.** **Reproduced and quantified.** Materializing the wheel becomes worthwhile only when $L$ approaches or exceeds $P_k$ (visible for $k=5,6$ where the ratio drops below 1 at $L=10^5\gg P_k$), never for $L\ll P_k$ — which covers almost all practical use cases (local windows of the R01/R02 type). The break-even threshold answers directly the question posed by C04.

---

## C05 · H3, complement signature

**Question.** Does the frequency of the smallest prime factor (SPF) of the composites between two consecutive primes follow the law $P(\mathrm{SPF}=p_j)\approx(1/p_j)\prod_{i<j}(1-1/p_i)$, and does this rule hold on a held-out interval?

**Method.** `src/exp_c05_complement_signature.py`: sieve of SPF and of $\omega(n)$ (number of distinct prime factors) up to $2{.}10^6$; training on $[1,10^6]$, validation on the held-out interval $]10^6,2{.}10^6]$, never consulted to build the rule. Separate catalog of the five largest gaps between consecutive primes up to $2{.}10^6$.

```bash
python src/exp_c05_complement_signature.py
```

SHA-256 of `src/exp_c05_complement_signature.py`: `2af941b64ff45124b0a3d72657644cfb7879802411dbec0045e9255dea306946`.

**Result.** On the held-out interval (929,565 composites), the maximum gap between measured and theoretical frequency over the first 12 primes is 0.0379, and it is **systematically concentrated on $p=2$** ($0.5379$ measured vs $0.5$ theoretical) — an explainable bias, not noise: restricting to composites (excluding the primes themselves from the denominator) disproportionately removes odd numbers (the odd primes), which artificially raises the share of even composites. For $p\ge3$, the gap drops below 0.013 and decreases steadily with $p$. Mean $\omega(n)$ of composites: 3.10 (held-out) vs the Hardy–Ramanujan reference $\log\log n\approx2.67$ — also an explainable gap: the Hardy–Ramanujan mean is over all integers (primes included, $\omega=1$), not only composites. The five largest prime gaps up to $2{.}10^6$ (gaps from 120 to 132) show an almost systematic alternation 2-3-2-5-2-7… dominated by small SPFs, with no counterexample to the rule.

**Conclusion.** **Reproduced, with two biases made explicit and explained** (not a failure of the rule: an expected effect of conditioning on "composite", already known in elementary number theory). No counterexample to the qualitative rule (dominance of small SPFs) on the held-out interval or on the largest gaps tested.

---

## C06 · Pedagogical demonstrator

**Question.** Can one build a manipulable view showing, from 1 to 50, why 7 becomes a dimension and why 49 — free after 2, 3, 5 — is then eliminated, while distinguishing "free at this level" from "prime"?

**Method.** Interactive page (grid from 1 to 50, step-by-step activation of 2, 3, 5, 7, trajectory of 49 displayed at each step), with live verification of the displayed mask against an independent sieve coded separately in JavaScript.

**Result.** Published: **[EMA · C06 — From 1 to 50, dimension by dimension](https://claude.ai/artifact/HZ4pYFDdYkaFzsgGTyhzm7)**. The cross-check against the independent sieve is integrated into the page (✓/✗ banner shown at each step) and passes at every step.

**Conclusion.** **Delivered and verified.** The case of 49 is explicit: free after 2, 3, 5 (level 30 = 2×3×5), occupied as soon as 7 is activated (49=7×7) — the page makes the difference between the two notions explicit directly on this case.

---

## F01–F05 · The information carried by residues for factorization

**Question.** For a small semiprime $N=pq$, does the EMA residue vector reveal a property exploitable for factorization beyond the classical trial division on the same moduli?

**Method.** `src/exp_f01_f05_factorization.py`: reproducible corpus (F01, fixed seed) of semiprimes with close, far, small factors, and perfect squares, plus controls of comparable size not trivially divisible by 2, 3, 5, 7 — for 4 sizes (16, 24, 32, 40 bits). F03: marginal gain per module, in a fixed order independent of the factors. F02/F04: invariant **pre-declared before drawing the validation set** — "among the $N$ with no factor $\le37$, the mean of the residues does not depend on the category" — tested on 40 independent draws per (size, category), with training set and held-out set built from disjoint seeds. F05: comparison with Fermat and Pollard rho on the same corpus.

```bash
python src/exp_f01_f05_factorization.py
```

SHA-256 of `src/exp_f01_f05_factorization.py`: `868f2ef410fbc1b6e47840fe92e3751969551c3a52039082f2f0b46355165973`.

**Result F03.** The marginal gain per module ($p=2$ reveals 10% of the corpus, $p=11$ reveals 15%, etc.) is **by construction identical** to classical trial division on the same module — EMA adds no information at this step, only another way of naming the same operation.

**Result F02/F04** (held-out set, $n=160$ per category for close/square, $n=94$ for control, $p=2$ excluded as deterministic once conditioned):

| Category | n | \|z\| max over 11 moduli | Verdict |
|---|---|---|---|
| close | 160 | 2.04 | within the expected range |
| control | 94 | 2.06 | within the expected range |
| square | 160 | 12.65 | **anomaly, but explained** |

The anomaly on "square" is **not** an EMA signal: for $N=p^2$, the residue $N\bmod q = (p\bmod q)^2\bmod q$ is the square of an approximately uniform residue, hence uniform over the **quadratic residues** only (half of the multiplicative group) — an elementary number-theory fact (Legendre symbol), unrelated to the EMA framework. The H-F04 invariant is therefore **refuted for "square", but the refutation is entirely explained by a classical fact already known**, in accordance with the program's requirement to assess whether an invariant already follows from a prior structure (here, beyond the Chinese remainder theorem: the theory of quadratic residues).

**Result F05** (successes/4 trials, aggregated by category and method):

| Category | trial division (EMA moduli) | Fermat | Pollard rho |
|---|---|---|---|
| close | 0/4 | 4/4 | 4/4 |
| far | 4/4* | 1/4 | 4/4 |
| small factor | 4/4 | 3/4 | 4/4 |
| square | 0/4 | 4/4 | 4/4 |
| control | 1/4 | 1/4 | 1/4 |

\* the 4-bit "far" factor falls within the list of the first 12 moduli tested by construction.

**Conclusion.** In accordance with the exit clause foreseen by the program: **the observed signal is entirely explained by the sieve** (F03), and the only residual dependency detected (F02/F04, "square" category) is itself entirely explained by a number-theory fact prior to EMA (quadratic residues), not by the evolving modular framework itself. F05 confirms the classical picture: Fermat excels on close factors and squares, fails on far factors; Pollard rho is robust everywhere except (logically) on the prime controls; trial division on the EMA moduli helps only when a small factor is actually present — exactly like an ordinary sieve. **Documenting this equivalence is the result of this strand.**

---

## MINI-01 to MINI-03 · Miniature transformation (reconstructed model)

**Caveat.** The original miniature-transformation script is not present in the repository (only an external archive link), so it was **reconstructed** from the program's description: an 8-bit state (two 4-bit words), 256 inputs, a miniature substitution–permutation network (fixed 4-bit S-box, nibble mixing), rounds 1, 2, 4, 8, and 500 random control permutations. The results below concern this reconstructed model, not any earlier script.

**Method.** `src/exp_mini01_03_toy_transform.py`: Cramér's V between the input class and the output class after $r$ rounds, for each isolated prime modulus (MINI-01), each pair of moduli (MINI-02) and each individual bit (MINI-03), compared with the quantiles of 500 random permutations of the same size.

```bash
python src/exp_mini01_03_toy_transform.py --controls 500
```

SHA-256 of `src/exp_mini01_03_toy_transform.py`: `688f6525f934eb3f4312f565b4adb291577bcceac3185395fab824b02716cc76`.

**MINI-01 result.** For $p=2$, $V=0$ **exactly** at rounds 1 and 2 (perfect independence between the input and output low-order bit), then $V$ stays small (≤0.047) at rounds 4 and 8, below the 50th percentile of the controls. For $p\in\{3,5,7,11\}$, $V$ stays at every round within the range of the 500 control permutations (between the 50th and 95th percentile), never markedly exceeding it — for these moduli the miniature model behaves, statistically, like a generic permutation.

**MINI-02 result.** The pairs of moduli follow the same pattern: $V$ grows mechanically with the product $pq$ (more joint classes, a structurally higher Cramér's V), but stays systematically close to the 50th–95th percentile of the controls at each round, with no isolated anomaly.

**MINI-03 result.** In binary representation, $V=0$ **exactly for all 8 bits simultaneously** at rounds 1 and 2 — a stronger property than what is observed through residues (where only $p=2$ reaches $V=0$): this precise choice of S-box gives, by construction, an exact balance (64/64/64/64 over the 256 inputs) between each input bit and each output bit after a single round. At rounds 4 and 8, the $V$ values rise slightly (up to 0.078) but stay below the 50th percentile of the controls. Redundant coordinate identified: bit 0 and the residue mod 2 carry exactly the same information; the residues mod 3, 5, 7, 11 have no direct equivalent in isolated bits.

**Conclusion.** **Reproduced on the reconstructed model**, with a clear positive result for the binary representation on this choice of S-box (perfect bit-to-bit diffusion from a single round), and an "as good as a generic random permutation" behavior for the residues mod 3,5,7,11 — which is the sought result for a good diffuser, but indicates no specific advantage of the EMA framework over bits for THIS particular model. Reminder: these results concern a model reconstructed from the description, not the original script absent from the repository; MINI-04 to MINI-06 (word-size variation, families of transformations, cost) remain to be opened in phase 4.

---

## Synthesis and next step

- **C01**: the representation gain exists only combined with the right exploitation strategy (vectorization) — negative otherwise. Honest and qualified result.
- **C04**: break-even threshold of the explicit wheel identified ($L\gtrsim P_k$), answering directly the question posed.
- **C05**: SPF frequency rule confirmed on a held-out interval, two measured gaps fully explained by classical effects (no open counterexample).
- **C06**: demonstrator published and self-verified.
- **F01–F05**: the program's own conclusion reached — the signal reduces to the sieve; the single residual anomaly (squares) is explained by quadratic residues, not by EMA.
- **MINI-01–03**: on the reconstructed model, diffusion conforming to or better than a generic control permutation; no EMA-specific anomaly detected.

Proposed next step (phase 4 of the program): R03 to R07 (spectrum, Möbius, Nyman–Beurling, counting bias, Nicolas's track), finish MINI-04–06 and open TRACE-02/03 (reconstruction of SHA trajectories from the description), then Lean on the already-derived lemmas (C03 reflection, R02 recurrence) and the ALG extension independently.
