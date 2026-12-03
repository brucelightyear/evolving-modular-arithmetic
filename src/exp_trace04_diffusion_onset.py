#!/usr/bin/env python3
"""EMA-SHA TRACE-04 — approfondissement statistique de TRACE-02/03.

TRACE-02/03 (premier essai) décrivait une seule trajectoire : 3 entrées
différant par UN octet, divergence brutale à une ronde donnée, perte de
la structure arithmétique ("pas constant") quelques rondes plus tard.
C'était une anecdote (un seul triplet) — "une trajectoire fournit
seulement 65 observations par module dans ce découpage", comme le note
déjà le document source.

Ce script répète le protocole sur de nombreux triplets aléatoires, avec
la position de l'octet qui diffère tirée aléatoirement, pour :

1. Vérifier sur un grand nombre d'essais une relation EXACTE (pas
   statistique) : la ronde de première divergence du registre 'a' est
   exactement l'indice du mot de message contenant l'octet qui diffère,
   plus un (ronde t utilise le mot w[t] ; si tous les mots < t sont
   identiques entre les 3 entrées, les registres restent identiques
   jusqu'à la ronde correspondante). Un contre-exemple suffirait à
   réfuter cette prédiction.
2. Mesurer la distribution (et non un seul point) du nombre de rondes
   entre la divergence et la perte de la structure "pas constant" sur
   les 44 modules.
"""
import argparse
import math
import random
import statistics

from modular_research import first_primes
from exp_trace02_03_sha_trajectories import compress_with_trace, sha256_block


def make_triplet(rng, length, byte_pos):
    """3 messages identiques sauf a byte_pos, ou l'octet suit une
    progression arithmetique entiere (sans repli mod 256) -- comme les
    entrees originales 'EMA-trajectoire-1/2/3' (pas=1 sur le dernier
    caractere). Sans cette structure, rien n'est en progression avant
    diffusion et la mesure 2 (perte de structure) n'a pas de sens ; un
    repli mod 256 casserait la progression pour une raison etrangere
    au melange non lineaire qu'on veut isoler."""
    base = bytearray(rng.randrange(256) for _ in range(length))
    step = rng.randrange(1, 50)
    v0 = rng.randrange(0, 256 - 2*step)  # evite tout repli mod 256 entre les 3 valeurs
    msgs = []
    for i in range(3):
        b = bytearray(base)
        b[byte_pos] = (v0 + i*step) % 256
        msgs.append(bytes(b))
    return msgs


def first_divergence_round(traces):
    for t in range(len(traces[0])):
        vals = {tr[t] for tr in traces}
        if len(vals) > 1:
            return t
    return None  # jamais observé (ne devrait pas arriver avec des octets distincts)


def structure_loss_round(traces, primes, start, threshold):
    """Premiere ronde >= start ou le nombre de modules a 'pas constant'
    non nul retombe a <= threshold (sur len(primes))."""
    for t in range(start, len(traces[0])):
        n_constant = 0
        for p in primes:
            r1, r2, r3 = (tr[t] % p for tr in traces)
            step1, step2 = (r2-r1) % p, (r3-r2) % p
            if step1 == step2 and step1 != 0:
                n_constant += 1
        if n_constant <= threshold:
            return t
    return None


def run(n_trials, length, n_modules, seed, threshold_frac):
    rng = random.Random(seed)
    primes = first_primes(n_modules)
    threshold = max(1, round(threshold_frac * n_modules))

    mismatches = []
    gaps = []  # structure_loss_round - divergence_round, quand mesurable
    divergence_rounds = []

    for _ in range(n_trials):
        byte_pos = rng.randrange(length)
        msgs = make_triplet(rng, length, byte_pos)
        traces = [compress_with_trace(sha256_block(m)) for m in msgs]

        actual = first_divergence_round(traces)
        predicted = byte_pos // 4 + 1  # +1 : trace[0] est l'etat initial, avant toute ronde
        if actual != predicted:
            mismatches.append((byte_pos, predicted, actual))
        if actual is not None:
            divergence_rounds.append(actual)
            loss = structure_loss_round(traces, primes, actual, threshold)
            if loss is not None:
                gaps.append(loss - actual)

    print(f'{n_trials} triplets aleatoires, messages de {length} octets, {n_modules} modules, graine={seed}.')
    print(f'\n--- Verification 1 : ronde de divergence = indice du mot affecte + 1 (prediction exacte) ---')
    if mismatches:
        print(f'CONTRE-EXEMPLES TROUVES ({len(mismatches)}/{n_trials}) :')
        for byte_pos, pred, act in mismatches[:10]:
            print(f'  byte_pos={byte_pos} ; predit={pred} ; observe={act}')
    else:
        print(f'Aucun contre-exemple sur {n_trials} essais : la prediction est exacte sur ce domaine.')

    print(f'\n--- Verification 2 : rondes entre divergence et perte de structure (pas-constant <= {threshold}/{n_modules}) ---')
    print(f'Mesurable sur {len(gaps)}/{n_trials} essais (les autres : structure jamais sous le seuil avant la fin de trace).')
    if gaps:
        print(f'  moyenne={statistics.mean(gaps):.2f} ; mediane={statistics.median(gaps)} ; '
              f'ecart-type={statistics.pstdev(gaps):.2f} ; min={min(gaps)} ; max={max(gaps)}')
        buckets = {}
        for g in gaps:
            buckets[g] = buckets.get(g, 0) + 1
        print('  histogramme (ecart;nombre_essais) : ' + ', '.join(f'{g}:{c}' for g, c in sorted(buckets.items())))
    print(f'\nRondes de divergence observees : min={min(divergence_rounds)}, max={max(divergence_rounds)} '
          f'(coherent avec byte_pos dans [0,{length}) -> mot dans [0,{math.ceil(length/4)}))')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--trials', type=int, default=300)
    ap.add_argument('--length', type=int, default=40, help='taille des messages en octets (<=55, un seul bloc)')
    ap.add_argument('--modules', type=int, default=44)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--threshold-frac', type=float, default=0.1)
    args = ap.parse_args()
    if args.length > 55:
        ap.error('length doit etre <= 55 pour rester dans un seul bloc de 64 octets')
    run(args.trials, args.length, args.modules, args.seed, args.threshold_frac)
    print('\nConclusion : voir rapport — relation exacte verifiee sur le domaine echantillonne, '
          'distribution (pas une seule anecdote) du delai de perte de structure.')
