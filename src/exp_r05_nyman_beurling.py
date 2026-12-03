#!/usr/bin/env python3
"""EMA-RIEMANN R05 (Axe E, Nyman-Beurling / Báez-Duarte) — premier essai.

Après le changement de variable u=1/t, approcher l'indicatrice de (0,1]
dans L^2 pondéré par du/u^2 sur [1,infini) équivaut à approcher la
fonction CONSTANTE 1 par des combinaisons de rho_n(u) = frac(u/n), pour n
dans l'ensemble des diviseurs de P_k (le même ensemble que les dimensions
EMA). On compare les coefficients « imposés » c_n = mu(n)/n aux
coefficients OPTIMISÉS (moindres carrés exacts via la matrice de Gram),
sur le même jeu de diviseurs, avec un second maillage de quadrature
indépendant pour vérifier la stabilité du résultat.

||1||^2 pondéré = intégrale_1^infini du/u^2 = 1 (exact, pas de quadrature
nécessaire pour ce terme).
"""
import argparse
import math

import numpy as np

from modular_research import signed_divisors, first_primes, sieve


def frac(x):
    return x - np.floor(x)


def quadrature_grid(u_max, points_per_unit):
    n_points = int(u_max*points_per_unit) + 1
    return np.linspace(1.0, u_max, n_points)


def gram_and_target(ns, u_max, points_per_unit):
    u = quadrature_grid(u_max, points_per_unit)
    w = 1.0/u**2
    rho = {n: frac(u/n) for n in ns}
    k = len(ns)
    G = np.zeros((k, k))
    b = np.zeros(k)
    for i, ni in enumerate(ns):
        b[i] = np.trapezoid(rho[ni]*w, u)
        for j, nj in enumerate(ns):
            if j < i:
                G[i, j] = G[j, i]
            else:
                G[i, j] = np.trapezoid(rho[ni]*rho[nj]*w, u)
    tail_bound = 1.0/u_max  # |rho|<=1 partout, donc toute entrée a une queue <= 1/u_max
    return G, b, tail_bound


def mobius_coeffs(ns, mu):
    return np.array([mu[n]/n for n in ns])


def distances(G, b, c_imposed):
    norm1_sq = 1.0  # intégrale_1^inf du/u^2, exact
    d2_imposed = norm1_sq - 2*c_imposed@b + c_imposed@G@c_imposed
    c_opt = np.linalg.solve(G + 1e-12*np.eye(len(b)), b)
    d2_opt = norm1_sq - b@c_opt
    return math.sqrt(max(d2_imposed, 0)), math.sqrt(max(d2_opt, 0)), c_opt, np.linalg.cond(G)


def run(kmax, u_max, points_per_unit, u_max2, points_per_unit2):
    mu = sieve(math.prod(first_primes(kmax)))[2]  # couvre tous les diviseurs jusqu'à P_kmax
    print('k;P_k;nb_diviseurs;dist_imposee;dist_optimisee;cond(G);tail_bound;dist_imposee_v2;dist_optimisee_v2')
    for k in range(2, kmax+1):
        ps = first_primes(k)
        P = math.prod(ps)
        ns = sorted(a for a, _ in signed_divisors(ps))

        G, b, tail = gram_and_target(ns, u_max, points_per_unit)
        c_imp = mobius_coeffs(ns, mu)
        d_imp, d_opt, c_opt, cond = distances(G, b, c_imp)

        G2, b2, _ = gram_and_target(ns, u_max2, points_per_unit2)
        d_imp2, d_opt2, _, _ = distances(G2, b2, c_imp)

        print(f'{k};{P};{len(ns)};{d_imp:.6f};{d_opt:.6f};{cond:.3e};{tail:.6f};{d_imp2:.6f};{d_opt2:.6f}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--kmax', type=int, default=6)
    ap.add_argument('--u-max', type=float, default=400.0)
    ap.add_argument('--points-per-unit', type=float, default=40.0)
    ap.add_argument('--u-max2', type=float, default=800.0)
    ap.add_argument('--points-per-unit2', type=float, default=25.0)
    args = ap.parse_args()
    run(args.kmax, args.u_max, args.points_per_unit, args.u_max2, args.points_per_unit2)
    print('\nConclusion : voir rapport — comparaison coefficients imposés vs optimisés, '
          'stabilité face à la seconde quadrature, et évolution avec le nombre de diviseurs.')
