# Evolving Modular Arithmetic (EMA)

## Research Hypotheses on Integer Representation and the Distribution of Prime Numbers

**Status:** Working document — hypotheses to be tested  
**Purpose:** To formalize the human intuitions underlying the project and define the conditions under which they can be validated or refuted.

## 1. Introduction

The distribution of prime numbers is a central problem in number theory. Although primality is defined by an elementary property — an integer greater than 1 is prime if it has exactly two positive divisors, 1 and itself — the distribution of these integers exhibits fluctuations that are difficult to characterize.

The Riemann hypothesis concerns the nontrivial zeros of the zeta function and has equivalent formulations involving the accuracy with which the number of primes below a given value can be estimated.

The **Evolving Modular Arithmetic (EMA)** project takes a more general question as its starting point: how much of the difficulty encountered when studying a phenomenon stems from the mathematical representations chosen to describe it?

Conventional numeral systems rely on a fixed base. They are particularly well suited to the positional representation of integers, but they do not directly reveal all their divisibility relationships. A representation based on variable bases, evolving dimensions, or modular residues could make some of these relationships more accessible.

This does not imply that primality depends on the numeral system. The arithmetic properties of integers are invariant under a faithful change of representation. Rather, the hypothesis is that an alternative framework could facilitate the identification and proof of properties that remain difficult to uncover within a given framework.

Three successive human intuitions form the premise of this approach. Their formalization, exploration, and testing are supported by artificial intelligence and mathematical and computational tools. The following hypotheses are scientific reformulations of these intuitions, not verbatim quotations.

## 2. Hypothesis H1 — Relevance of a Variable-Base Representation

### Statement

> The apparent irregularity in the distribution of prime numbers may be partly related to our choice of integer representation. Fixed-base positional numeral systems favor a structure based on powers of a single base. A variable-base representation, better suited to the multiplicative structure of integers, could reveal regularities that are otherwise difficult to observe.

### Mathematical Foundation

In a fixed base $b$, an integer is represented by:

$$
n=\sum_{j=0}^{m}a_j b^j.
$$

In a mixed-radix positional system, the place values may instead be defined by:

$$
w_0=1,\qquad w_j=\prod_{i=1}^{j}b_i,\qquad n=\sum_{j=0}^{m}a_jw_j,
$$

with $b_i\geq 2$ and $0\leq a_j<b_{j+1}$. Choosing successive prime numbers as the bases yields the primorial place values: 1, 2, 6, 30, 210, 2310, and so on.

This positional system must be distinguished from the residue representation studied in the EMA project: both use variable bases or moduli, but their coordinates are different.

### Verification Protocol

- Compare fixed-base, mixed-radix primorial, and residue representations over the same sets of integers.
- Define the regularities being sought before conducting the experiment: periodicity, pattern description complexity, predictability of admissible positions, or accuracy of bounds.
- Measure construction, conversion, and computation costs under comparable conditions in terms of available arithmetic information and resource budgets.
- Verify whether the regularities remain useful over larger domains than those used to discover them.

### Validation or Refutation Criterion

H1 would be supported if an alternative representation made it possible to obtain invariants, predictions, or bounds more readily accessible according to explicit criteria, without simply encoding the properties being sought in advance. It would be weakened if the benefits disappeared after accounting for prior information and conversion costs, or if the same results could be obtained just as easily through baseline methods.

### Initial Status

The existence of variable-base representations is established. Their potential superiority for studying the distribution of prime numbers remains to be demonstrated.

## 3. Hypothesis H2 — Recursive Construction of a Prime-Dimensional Framework

### Statement

> Representing integers in a multidimensional space based on their prime factors raises the question of how the coordinate framework should be chosen. Since prime numbers are irreducible in the multiplicative structure of positive integers, would it not be more natural to regard each of them as a new independent dimension, within a framework that is constructed recursively rather than defined a priori?

### Mathematical Foundation

The fundamental theorem of arithmetic makes it possible to represent every positive integer by the exponents of its prime factors. In this representation, multiplication corresponds to the addition of exponent vectors, and each prime corresponds to a unit vector. However, obtaining these coordinates requires knowledge of the integer's factorization.

EMA also studies a different framework, consisting of modular coordinates:

$$
E_k=\prod_{i=1}^{k}\mathbb Z/p_i\mathbb Z,\qquad V_k(n)=(n\bmod p_1,\ldots,n\bmod p_k).
$$

This is a product of finite rings, not an ordinary vector space over a common field. The Chinese remainder theorem guarantees that each combination of coordinates occurs exactly once per primorial period $P_k$.

Defining the set of unoccupied positions by $S_k=\lbrace n\geq 1:\gcd(n,P_k)=1\rbrace$, the next prime can be determined by:

$$
p_{k+1}=\min\bigl(S_k\setminus\lbrace 1\rbrace\bigr).
$$

This property establishes the possibility of constructing the framework recursively. It does not, in itself, constitute a new algorithm that is more efficient than classical sieves.

### Verification Protocol

- Construct the framework starting from 2, without supplying a complete list of primes in advance.
- Verify the replication and elimination rules when each new modulus is introduced.
- Prove which properties are preserved or transformed when moving from $E_k$ to $E_{k+1}$.
- Compare the complexity and explanatory power of the resulting invariants with those of the sieves of Eratosthenes and Legendre, and wheel sieves.
- Search for recurrence relations that allow local fluctuations to be controlled without explicitly constructing an entire primorial period.

### Validation or Refutation Criterion

The recursive construction is already mathematically established. The exploratory aspect of H2 would be supported if this construction made it possible to obtain useful invariants or bounds that do not simply follow from classical identities already known. It would be weakened if the growth of the framework made every practical application more costly without a demonstrable benefit.

### Initial Status

Recursive construction proven; additional value for the theory of prime number distribution not established.

## 4. Hypothesis H3 — Characterizing Prime Numbers Through the Modular Structures of Their Complement

### Statement

> Rather than directly seeking a law describing the distribution of prime numbers, would it be possible to characterize the structure of the composite numbers that separate them? Studying modular residues, their periodicities, correlations, and interactions could reveal invariants that characterize prime numbers as the remaining positions of an evolving arithmetic structure.

### Mathematical Foundation

Each prime generates a periodic family of multiples. Excluding the prime itself, these multiples are composite numbers. The union of these families covers exactly the composite integers greater than 1. Prime numbers are therefore the remaining positions among integers greater than 1.

For a prime $p_i$, the residue $n\bmod p_i$ indicates the position of $n$ within the corresponding cycle. A zero residue indicates divisibility by $p_i$.

The admissibility function after $k$ moduli is defined by:

$$
A_k(n)=\prod_{i=1}^{k}(1-\mathbf{1}_{p_i\mid n}).
$$

It equals 1 when none of the selected moduli divides $n$, and 0 otherwise. An admissible position is not necessarily prime until all relevant prime factors have been considered.

Over a complete period, the density of admissible positions is exactly:

$$
D_k=\prod_{i=1}^{k}\left(1-\frac{1}{p_i}\right).
$$

The open question concerns the local distribution of these positions and the cancellation among residues, beyond this average density.

### Verification Protocol

- Characterize the divisibility signatures of integers located between two consecutive primes.
- Study residue correlations over complete periods, then over partial intervals of different lengths.
- Search for symmetries, recurrences, and spectral interactions that persist as new moduli are introduced.
- Compare the observations with classical results from sieve methods and explicitly defined baseline models.
- Test the invariants over independent domains and systematically search for counterexamples.

### Validation or Refutation Criterion

H3 would be supported by a proven quantitative property of cancellation or control of local fluctuations that goes beyond classical counting identities. It would be weakened if the regularities observed over complete periods failed to transfer to the relevant intervals, or if the proposed models failed over independent domains.

### Initial Status

The characterization of composite numbers through divisibility and several global correlation identities are established. Uniform control of local fluctuations remains an open question within this approach.

## 5. Synthesis Hypothesis — H4

> The distribution of prime numbers may be more intelligible within an evolving modular framework constructed recursively from their multiplicative irreducibility. Rather than directly seeking a law of prime number distribution, this approach proposes studying the periodic structures of multiples that generate composite numbers, together with the correlation and cancellation properties of their modular residues.

H4 brings together the three preceding intuitions. It is not a mathematical proposition sufficiently precise to be proven as stated. Instead, it defines a research program whose quantitative conjectures must be formulated, tested, and proven separately.

### Mathematical Target Related to the Riemann Hypothesis

Let $k=\pi(\sqrt{x})$, where $\pi(x)$ denotes the number of primes less than or equal to $x$. Define:

$$
R_k(x)=\sum_{d\mid P_k}\mu(d)\left\lbrace\frac{x}{d}\right\rbrace,
$$

where $\mu$ is the Möbius function and the braces denote the fractional part.

By inclusion–exclusion, we obtain the exact identity of Legendre's sieve in the form:

$$
\pi(x)=k-1+xD_k-R_k(x)\qquad (x\geq 1).
$$

A known equivalent formulation of the Riemann hypothesis is:

$$
\pi(x)=\mathrm{Li}(x)+O(\sqrt{x}\log x).
$$

The research target is therefore to establish, for a constant $C>0$ and a threshold $x_0$ independent of $x$:

$$
\left|k-1+xD_k-R_k(x)-\mathrm{Li}(x)\right|\leq C\sqrt{x}\log x
\qquad(x\geq x_0).
$$

The correction term must be controlled after accounting for its systematic bias, rather than assuming that $R_k(x)$ is centered around zero at the scale $k=\pi(\sqrt{x})$.

Proving this bound would suffice to establish the Riemann hypothesis. However, this reformulation does not, by itself, reduce the difficulty of the problem: it expresses an equivalent condition rather than a new proof.

## 6. Hypothesis Verification Scorecard

| ID | Hypothesis Focus | Established Results | Target Result | Status of the Exploratory Component |
| --- | --- | --- | --- | --- |
| H1 | Variable-base representation | Existence of alternative numeral systems | Measurable improvement in explanatory power or computational efficiency | To be tested |
| H2 | Prime-dimensional framework | Recursive construction and modular structure | Recursive invariants useful for local control | To be tested |
| H3 | Study of the composite complement | Sieving, periodicities, and global correlations | Quantitative law of local cancellation | To be proven |
| H4 | Integration of the three intuitions | Equivalent reformulation of the Riemann hypothesis | Uniform bound on the distribution error | To be proven |

## 7. Principles of Scientific Validation

The project distinguishes four levels of validation:

1. **Mathematical consistency:** Objects are precisely defined and identities are proven analytically.
2. **Computational validation:** The consequences of the hypotheses are tested over finite domains, using reproducible experiments and searches for counterexamples.
3. **Theoretical validation:** Quantitative conjectures are proven for every case covered by their statements.
4. **Independent validation:** Results and their originality are reviewed by specialists and, where appropriate, proofs are checked using a formal proof assistant.

The EMA validation report and experimental prototype provide resources for the first two levels. A test success rate, even of 100%, measures neither the probability that the Riemann hypothesis is true nor the proportion of its proof that has been completed.

Comparison with the literature on sieves, the Chinese remainder theorem, reduced residue systems, and the Nyman–Beurling and Báez-Duarte criteria is necessary before making any claim of originality.

## 8. Conclusion

EMA does not assume that conventional representations are incorrect. It proposes investigating whether a change of framework can make arithmetic structures more intelligible and lead to useful quantitative results.

The three initial hypotheses originate in human intuition: questioning numeral bases, rethinking the coordinate framework, and reversing the object of study. Artificial intelligence supports their formalization, exploration, and testing. Scientific authority remains grounded in mathematical proofs and reproducible results, regardless of the tools used to produce them.

**Human intuition as the premise, artificial intelligence as a lever, and mathematical proof as the criterion for validation.**
