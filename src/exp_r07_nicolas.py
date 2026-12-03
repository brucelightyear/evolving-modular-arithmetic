#!/usr/bin/env python3
"""EMA-RIEMANN R07 (piste primorielle de Nicolas).

Suit l'écart entre 1/D_k = P_k/phi(P_k) et e^gamma * log(log(P_k)), pour
k>=2, avec log(P_k) calculé par somme des logarithmes (pas de primoriel
matérialisé : flottant seulement, ce qui permet d'aller loin en k).
Nicolas (1983) relie l'hypothèse de Riemann à la validité de cette
inégalité pour TOUT k ; les marges mesurées ici ne prouvent rien au-delà
du domaine fini testé.
"""
import argparse
import math

from modular_research import first_primes

EULER_GAMMA = 0.5772156649015329


def run(kmax):
    rows = []
    log_P = 0.0
    inv_D = 1.0
    for k, p in enumerate(first_primes(kmax), start=1):
        log_P += math.log(p)
        inv_D *= p/(p-1)
        if k >= 2:
            pred = math.exp(EULER_GAMMA) * math.log(log_P)
            margin = inv_D - pred
            rows.append((k, p, log_P, inv_D, pred, margin))
    return rows


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--kmax', type=int, default=30)
    args = ap.parse_args()

    rows = run(args.kmax)
    print('k;p_k;log(P_k);1/D_k;e^gamma*loglog(P_k);marge')
    for k, p, logP, invD, pred, margin in rows:
        print(f'{k};{p};{logP:.6f};{invD:.6f};{pred:.6f};{margin:.6f}')

    margins = [m for *_, m in rows]
    print(f'\nMarge min = {min(margins):.6f} (k={rows[margins.index(min(margins))][0]}), '
          f'marge max = {max(margins):.6f} (k={rows[margins.index(max(margins))][0]}).')
    print('Toutes les marges sont-elles positives (inégalité de Nicolas respectée sur ce domaine) ? '
          f'{all(m > 0 for m in margins)}')
    print('Conclusion : reproduit sur le domaine fini testé ; aucune preuve de bornes au-delà de ce domaine.')
