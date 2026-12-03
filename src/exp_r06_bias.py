#!/usr/bin/env python3
"""EMA-RIEMANN R06 (H4, biais et erreur de comptage) — premier essai.

À k=pi(sqrt(x)), l'identité de comptage donne pi(x)=k-1+x*D_k-R_k(x), donc
R_k(x)=k-1+x*D_k-pi(x). En posant E(x)=R_k(x)-[k-1+x*D_k-Li(x)], la
définition se simplifie EXACTEMENT en E(x)=Li(x)-pi(x) : l'erreur de
comptage modulaire R_k(x) se réduit algébriquement à l'erreur classique
du théorème des nombres premiers. On suit séparément R_k(x), le terme
dominant proposé (2e^{-gamma}-1)x/ln(x), et E(x), avec Li(x) calculé par
mpmath (dépendance optionnelle, nouvelle pour ce script).

Portée : aucune borne n'est revendiquée. |E(x)|<=C*sqrt(x)*ln(x) est la
cible classique liée à RH, pas un résultat établi ici.
"""
import argparse
import math

import mpmath

from modular_research import sieve, first_primes

EULER_GAMMA = 0.5772156649015329


def checkpoints(n):
    cps = {n}
    z = 10
    while z <= n:
        cps.add(z)
        z *= 10
    return sorted(cps)


def run(n):
    prime, ps, _ = sieve(n)
    pi_table = [0]*(n+1)
    c = 0
    for x in range(n+1):
        c += prime[x]
        pi_table[x] = c

    print('x;k=pi(sqrt(x));D_k;pi(x);R_k(x);terme_dominant;E(x)=Li(x)-pi(x);|E(x)|/sqrt(x);sqrt(x)*ln(x);ratio_E_sur_cible')
    for x in checkpoints(n):
        if x < 4:
            continue
        k = pi_table[math.isqrt(x)]
        Dk = math.prod(1-1/p for p in ps[:k])
        pix = pi_table[x]
        Rk = k-1 + x*Dk - pix
        dominant = (2*math.exp(-EULER_GAMMA)-1) * x/math.log(x)
        Li = float(mpmath.li(x, offset=True))
        E = Li - pix
        cible = math.sqrt(x)*math.log(x)
        print(f'{x};{k};{Dk:.6f};{pix};{Rk:.6f};{dominant:.6f};{E:.6f};{abs(E)/math.sqrt(x):.6f};{cible:.6f};{abs(E)/cible:.6f}')

    # Référence indépendante : identité R_k(x)=k-1+xD_k-pi(x) contre un calcul
    # direct de C_k(x) (nombres premiers avec P_k) par crible, pas via pi(x).
    print('\n--- Contrôle indépendant (crible direct de C_k(x), sans passer par pi(x)) ---')
    control_bound = min(n, 100_000)  # O(x) par point : plafonné pour rester rapide
    for x in checkpoints(n):
        if x < 4 or x > control_bound:
            continue
        k = pi_table[math.isqrt(x)]
        Pk = math.prod(ps[:k])
        Ck = sum(1 for m in range(1, x+1) if math.gcd(m, Pk) == 1)
        Dk = math.prod(1-1/p for p in ps[:k])
        Rk_direct = x*Dk - Ck
        pix = pi_table[x]
        Rk_formula = k-1 + x*Dk - pix
        ok = abs(Rk_direct - Rk_formula) < 1e-6
        print(f'x={x} : R_k direct (crible C_k)={Rk_direct:.6f}, via pi(x)={Rk_formula:.6f}, accord={ok}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--n', type=int, default=10_000_000)
    args = ap.parse_args()
    run(args.n)
    print('\nConclusion : E(x) se réduit exactement à Li(x)-pi(x) (identité, pas une approximation) ; '
          'aucune borne revendiquée au-delà du domaine fini testé.')
