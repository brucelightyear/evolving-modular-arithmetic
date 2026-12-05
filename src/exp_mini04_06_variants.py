#!/usr/bin/env python3
"""EMA-SHA MINI-04 à MINI-06 — variantes du modèle miniature.

MINI-04 : fait varier la taille des mots (nibbles de w=3..6 bits, domaine
          exhaustif 2^(2w) à chaque fois) — domaine, coût, incertitude.
MINI-05 : compare trois familles — non linéaire (S-box, comme MINI-01-03),
          linéaire/affine (rotation+XOR, sans mélange non linéaire) et
          permutation aléatoire témoin.
MINI-06 : mesure le coût (temps) du partitionnement selon le module p et
          la taille du domaine N.
"""
import argparse
import math
import random
import time
from collections import Counter

from exp_mini01_03_toy_transform import cramers_v, quantile


def make_sbox(w, odd_mult, rot):
    """Permutation réversible sur Z/2^w : multiplication par un impair
    (toujours bijective mod 2^w) suivie d'une rotation de bits."""
    m = 1 << w
    table = [0]*m
    for x in range(m):
        y = (x*odd_mult) % m
        y = ((y << rot) | (y >> (w-rot))) & (m-1) if rot else y
        table[x] = y
    assert sorted(table) == list(range(m)), 'S-box non bijective'
    return table


def round_fn_nonlinear(state, w, sbox):
    mask = (1 << w) - 1
    hi, lo = (state >> w) & mask, state & mask
    s_hi, s_lo = sbox[hi], sbox[lo]
    new_lo = s_hi ^ s_lo
    new_hi = s_lo
    return (new_hi << w) | new_lo


def round_fn_linear(state, w, const):
    """Famille linéaire/affine : rotation + XOR, sans mélange non linéaire
    (pas de multiplication ni de table) — témoin de diffusion faible."""
    bits = 2*w
    mask = (1 << bits) - 1
    rotated = ((state << 1) | (state >> (bits-1))) & mask
    return rotated ^ const


def iterate(fn, state, rounds):
    for _ in range(rounds):
        state = fn(state)
    return state


def table_for_rounds(fn, domain, rounds):
    return [iterate(fn, n, rounds) for n in range(domain)]


def run_mini04(word_sizes, rounds_list, primes_for_V, n_controls, seed):
    print('--- MINI-04 : taille des mots (nibbles de w bits, domaine 2^(2w), exhaustif) ---')
    print('w;domaine;temps_construction_s;temps_V_s;r;p;V_transform;V_controles_q95')
    rng = random.Random(seed)
    for w in word_sizes:
        domain = 1 << (2*w)
        sbox = make_sbox(w, odd_mult=(1 << w)-1 if w > 1 else 1, rot=w//2)
        fn = lambda s, w=w, sbox=sbox: round_fn_nonlinear(s, w, sbox)
        t0 = time.perf_counter()
        base_table = table_for_rounds(fn, domain, 1)
        t_build = time.perf_counter()-t0

        controls = []
        base = list(range(domain))
        for _ in range(n_controls):
            p = base[:]
            rng.shuffle(p)
            controls.append(p)

        usable_primes = [p for p in primes_for_V if p <= domain]
        for r in rounds_list:
            table = table_for_rounds(fn, domain, r)
            for p in usable_primes:
                t0 = time.perf_counter()
                classes = list(range(p))
                pairs = [(n % p, table[n] % p) for n in range(domain)]
                v = cramers_v(pairs, classes, classes)
                t_v = time.perf_counter()-t0
                cv = sorted(cramers_v([(n % p, c[n] % p) for n in range(domain)], classes, classes) for c in controls)
                print(f'{w};{domain};{t_build:.6f};{t_v:.6f};{r};{p};{v:.4f};{quantile(cv,0.95):.4f}')


def run_mini05(domain_bits, rounds_list, primes_for_V, n_controls, seed):
    print('\n--- MINI-05 : familles de transformations (non linéaire / linéaire / aléatoire) ---')
    w = domain_bits
    domain = 1 << (2*w)
    sbox = make_sbox(w, odd_mult=(1 << w)-1, rot=w//2)
    fn_nl = lambda s: round_fn_nonlinear(s, w, sbox)
    fn_lin = lambda s: round_fn_linear(s, w, const=(1 << (2*w-1)))

    rng = random.Random(seed)
    base = list(range(domain))
    controls = []
    for _ in range(n_controls):
        p = base[:]
        rng.shuffle(p)
        controls.append(p)

    print('famille;r;p;V;V_controles_q95')
    for name, fn in (('non_lineaire', fn_nl), ('lineaire', fn_lin)):
        for r in rounds_list:
            table = table_for_rounds(fn, domain, r)
            for p in primes_for_V:
                if p > domain:
                    continue
                classes = list(range(p))
                pairs = [(n % p, table[n] % p) for n in range(domain)]
                v = cramers_v(pairs, classes, classes)
                cv = sorted(cramers_v([(n % p, c[n] % p) for n in range(domain)], classes, classes) for c in controls)
                print(f'{name};{r};{p};{v:.4f};{quantile(cv,0.95):.4f}')


def run_mini06(domains, primes_for_V):
    print('\n--- MINI-06 : coût du partitionnement (temps, selon module p et taille N) ---')
    print('N;p;temps_partition_s')
    for N in domains:
        vals = list(range(N))
        for p in primes_for_V:
            t0 = time.perf_counter()
            Counter(v % p for v in vals)
            dt = time.perf_counter()-t0
            print(f'{N};{p};{dt:.6f}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--word-sizes', type=int, nargs='+', default=[3, 4, 5, 6])
    ap.add_argument('--rounds', type=int, nargs='+', default=[1, 2, 4])
    ap.add_argument('--primes', type=int, nargs='+', default=[2, 3, 5, 7, 11])
    ap.add_argument('--controls', type=int, default=200)
    ap.add_argument('--seed', type=int, default=20261203)
    args = ap.parse_args()

    run_mini04(args.word_sizes, args.rounds, args.primes, args.controls, args.seed)
    run_mini05(domain_bits=4, rounds_list=args.rounds, primes_for_V=args.primes,
                n_controls=args.controls, seed=args.seed)
    run_mini06(domains=[256, 4096, 65536], primes_for_V=args.primes)
    print('\nConclusion : voir rapport pour la comparaison entre tailles de mots, familles de transformation, '
          'et le coût du partitionnement.')
