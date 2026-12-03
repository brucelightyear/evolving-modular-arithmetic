#!/usr/bin/env python3
"""EMA-SHA MINI-01 à MINI-03 — transformation miniature à mots de 4 bits.

Modèle reconstruit depuis la description du programme (script non fourni) :
état de 8 bits = deux mots de 4 bits (nibble haut, nibble bas), 256 entrées
possibles. Une ronde applique une permutation S-box non linéaire à chaque
nibble puis les mélange (réseau SPN miniature, analogue en jouet à SHA).

MINI-01 : V de Cramér entre (n mod p) et (f_r(n) mod p) pour r=1,2,4,8 et
          p dans {2,3,5,7,11}, comparé aux quantiles de 500 permutations
          aléatoires témoins de même taille.
MINI-02 : même mesure pour des COUPLES de modules (classes jointes).
MINI-03 : même mesure en représentation binaire (bits individuels) plutôt
          que résidus, à information disponible comparable ; coordonnées
          redondantes entre les deux représentations.
"""
import argparse
import math
import random
from collections import Counter
from itertools import combinations

N_BITS = 8
N = 1 << N_BITS  # 256 états

# S-box 4 bits non linéaire fixe (permutation de 0..15, choisie arbitrairement
# mais fixée une fois pour toutes : pas de dépendance aux données testées).
SBOX = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]
assert sorted(SBOX) == list(range(16))  # bijection


def round_fn(state):
    hi, lo = state >> 4, state & 0xF
    s_hi, s_lo = SBOX[hi], SBOX[lo]
    new_lo = s_hi ^ s_lo
    new_hi = s_lo
    return (new_hi << 4) | new_lo


def iterate(state, rounds):
    for _ in range(rounds):
        state = round_fn(state)
    return state


def transform_table(rounds):
    return [iterate(n, rounds) for n in range(N)]


def cramers_v(pairs, r_classes, c_classes):
    """V de Cramér pour une liste de couples (ligne, colonne)."""
    table = Counter(pairs)
    n = len(pairs)
    row_tot = Counter(a for a, b in pairs)
    col_tot = Counter(b for a, b in pairs)
    chi2 = 0.0
    for a in r_classes:
        for b in c_classes:
            observed = table.get((a, b), 0)
            expected = row_tot.get(a, 0) * col_tot.get(b, 0) / n
            if expected > 0:
                chi2 += (observed-expected)**2 / expected
    k = min(len(r_classes), len(c_classes))
    if k <= 1 or n == 0:
        return 0.0
    return math.sqrt((chi2/n) / (k-1))


def random_permutation_controls(count, rng):
    perms = []
    base = list(range(N))
    for _ in range(count):
        p = base[:]
        rng.shuffle(p)
        perms.append(p)
    return perms


def quantile(sorted_vals, q):
    idx = min(len(sorted_vals)-1, max(0, int(round(q*(len(sorted_vals)-1)))))
    return sorted_vals[idx]


def run_mini01(rounds_list, primes, n_controls, seed):
    rng = random.Random(seed)
    controls = random_permutation_controls(n_controls, rng)
    print('--- MINI-01 : dimension isolée (V de Cramér, n mod p vs f_r(n) mod p) ---')
    print('r;p;V_transform;V_controles_q50;V_controles_q95;V_controles_max')
    for r in rounds_list:
        table = transform_table(r)
        for p in primes:
            classes = list(range(p))
            pairs = [(n % p, table[n] % p) for n in range(N)]
            v = cramers_v(pairs, classes, classes)
            cv = sorted(cramers_v([(n % p, perm[n] % p) for n in range(N)], classes, classes) for perm in controls)
            print(f'{r};{p};{v:.4f};{quantile(cv,0.5):.4f};{quantile(cv,0.95):.4f};{cv[-1]:.4f}')
    return controls


def run_mini02(rounds_list, primes, controls):
    print('\n--- MINI-02 : couples de dimensions (classes jointes) ---')
    print('r;p;q;V_transform;V_controles_q50;V_controles_q95')
    for r in rounds_list:
        table = transform_table(r)
        for p, q in combinations(primes, 2):
            joint_classes = [(i, j) for i in range(p) for j in range(q)]
            pairs = [((n % p, n % q), (table[n] % p, table[n] % q)) for n in range(N)]
            v = cramers_v(pairs, joint_classes, joint_classes)
            cv = sorted(
                cramers_v([((n % p, n % q), (perm[n] % p, perm[n] % q)) for n in range(N)], joint_classes, joint_classes)
                for perm in controls
            )
            print(f'{r};{p};{q};{v:.4f};{quantile(cv,0.5):.4f};{quantile(cv,0.95):.4f}')


def run_mini03(rounds_list, primes, controls):
    print('\n--- MINI-03 : représentation binaire (bits) vs résidus, même information ---')
    bit_positions = list(range(N_BITS))
    print('r;bit;V_transform;V_controles_q50;V_controles_q95')
    for r in rounds_list:
        table = transform_table(r)
        for b in bit_positions:
            classes = [0, 1]
            pairs = [((n >> b) & 1, (table[n] >> b) & 1) for n in range(N)]
            v = cramers_v(pairs, classes, classes)
            cv = sorted(
                cramers_v([((n >> b) & 1, (perm[n] >> b) & 1) for n in range(N)], classes, classes)
                for perm in controls
            )
            print(f'{r};bit{b};{v:.4f};{quantile(cv,0.5):.4f};{quantile(cv,0.95):.4f}')

    print('\nCoordonnées redondantes : le bit 0 (poids 1) et le résidu mod 2 portent exactement la même '
          "information (bit0 == n mod 2). Les résidus mod 3, 5, 7, 11 n'ont pas d'équivalent direct en "
          "bits isolés : ils combinent plusieurs bits de façon non triviale (information non redondante).")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rounds', type=int, nargs='+', default=[1, 2, 4, 8])
    ap.add_argument('--primes', type=int, nargs='+', default=[2, 3, 5, 7, 11])
    ap.add_argument('--controls', type=int, default=500)
    ap.add_argument('--seed', type=int, default=20261203)
    args = ap.parse_args()

    controls = run_mini01(args.rounds, args.primes, args.controls, args.seed)
    run_mini02(args.rounds, args.primes, controls)
    run_mini03(args.rounds, args.primes, controls)
    print('\nConclusion : voir rapport — comparaison de la dépendance résiduelle du modèle miniature aux '
          'quantiles de 500 permutations témoins, par ronde, par dimension isolée, par couple et par bit.')
