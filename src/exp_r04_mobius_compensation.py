#!/usr/bin/env python3
"""EMA-RIEMANN R04 (Axe D, compensation de Möbius).

Compare trois signaux sur [1,N] : la fonction de Möbius complète mu(n),
une signature TRONQUÉE mu_k(n) qui n'utilise que les k premiers premiers
(un facteur premier plus grand que p_k est simplement ignoré — jamais vu,
jamais compté, jamais annulé), et un témoin mélangé qui conserve exactement
les proportions de -1, 0, +1 de mu mais détruit toute structure positionnelle.

Pour chacun, publie par bloc (puissances de 10) les maxima de
|M(x)|/sqrt(x) et |M(x)|/x^(1/2+eps), avec position, et quantifie l'erreur
due aux facteurs manquants : fraction de n où mu_k(n) != mu(n).
"""
import argparse
import math
import random
from array import array

from modular_research import sieve, first_primes


def truncated_mobius(n, k_primes):
    mu_k = array('b', [1])*(n+1)
    mu_k[0] = 0
    for p in k_primes:
        for j in range(p, n+1, p):
            mu_k[j] = -mu_k[j]
        for j in range(p*p, n+1, p*p):
            mu_k[j] = 0
    return mu_k


def shuffled_control(mu, seed):
    rng = random.Random(seed)
    vals = list(mu[1:])
    rng.shuffle(vals)
    return [0] + vals


def checkpoints(n):
    cps = {n}
    z = 10
    while z <= n:
        cps.add(z)
        z *= 10
    return sorted(cps)


def block_maxima(signal, n, eps_list):
    cps = checkpoints(n)
    M = 0
    max_sqrt = 0.0
    pos_sqrt = 0
    max_eps = {e: 0.0 for e in eps_list}
    pos_eps = {e: 0 for e in eps_list}
    rows = []
    for x in range(1, n+1):
        M += signal[x]
        v_sqrt = abs(M)/math.sqrt(x)
        if v_sqrt > max_sqrt:
            max_sqrt, pos_sqrt = v_sqrt, x
        for e in eps_list:
            v_eps = abs(M)/x**(0.5+e)
            if v_eps > max_eps[e]:
                max_eps[e], pos_eps[e] = v_eps, x
        if x in cps:
            rows.append((x, M, max_sqrt, pos_sqrt, dict(max_eps), dict(pos_eps)))
            max_sqrt, pos_sqrt = 0.0, 0
            max_eps = {e: 0.0 for e in eps_list}
            pos_eps = {e: 0 for e in eps_list}
    return rows


def lag_autocorr(signal, n, lags):
    vals = signal[1:n+1]
    mean = sum(vals)/n
    var = sum((v-mean)**2 for v in vals)/n
    out = {}
    for L in lags:
        s = sum((vals[i]-mean)*(vals[i+L]-mean) for i in range(n-L))/(n-L)
        out[L] = s/var if var > 0 else 0.0
    return out


def missing_factor_error(mu, mu_k, n):
    cps = checkpoints(n)
    out = []
    diff = 0
    cp_i = 0
    for x in range(1, n+1):
        if mu[x] != mu_k[x]:
            diff += 1
        if cp_i < len(cps) and x == cps[cp_i]:
            out.append((x, diff, diff/x))
            cp_i += 1
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--n', type=int, default=1_000_000)
    ap.add_argument('--k', type=int, default=5, help="nombre de premiers conservés dans mu_k")
    ap.add_argument('--eps', type=float, nargs='+', default=[0.05, 0.1, 0.2])
    ap.add_argument('--lags', type=int, nargs='+', default=[1, 2, 3, 5, 10])
    ap.add_argument('--seed', type=int, default=20261203)
    args = ap.parse_args()

    _, _, mu = sieve(args.n)
    k_primes = first_primes(args.k)
    mu_k = truncated_mobius(args.n, k_primes)
    mu_shuf = shuffled_control(mu, args.seed)

    print(f'N={args.n}, mu_k tronquée aux {args.k} premiers premiers {k_primes}.\n')

    for name, signal in (('mu (complet)', mu), (f'mu_{args.k} (tronqué)', mu_k), ('témoin mélangé', mu_shuf)):
        print(f'--- {name} ---')
        rows = block_maxima(signal, args.n, args.eps)
        print('x;M(x);max|M|/sqrt(x);pos;' + ';'.join(f'max|M|/x^(0.5+{e})(pos)' for e in args.eps))
        for x, M, ms, ps, me, pe in rows:
            eps_str = ';'.join(f'{me[e]:.6f}({pe[e]})' for e in args.eps)
            print(f'{x};{M};{ms:.6f};{ps};{eps_str}')
        ac = lag_autocorr(signal, args.n, args.lags)
        print('Autocorrélation par décalage : ' + ', '.join(f'lag{L}={v:.5f}' for L, v in ac.items()))
        print()

    print('--- Erreur due aux facteurs manquants (mu_k vs mu complet) ---')
    print('x;desaccords_cumules;fraction')
    for x, d, f in missing_factor_error(mu, mu_k, args.n):
        print(f'{x};{d};{f:.6f}')

    print('\nConclusion : voir rapport pour la comparaison des trois signaux et la fraction de désaccord.')
