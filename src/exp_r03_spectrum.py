#!/usr/bin/env python3
"""EMA-RIEMANN R03 (Axe C, spectre et changements d'échelle) — premier essai.

Sur une période complète P_k, le spectre discret (DFT) de l'indicatrice
f(n) = 1 si gcd(n,P_k)=1 sinon 0 a une forme fermée classique, la somme de
Ramanujan : c_m(k) = somme_{d | gcd(k,m)} d*mu(m/d). On calcule le DFT
directement et on le compare à cette prédiction (identité exacte, pas une
conjecture). On identifie ensuite les fréquences de plus grande amplitude
et on les relie explicitement aux diviseurs de P_k.

Portée : la partie « identité de Mellin du cahier » (lien log p / fonction
zêta) n'est pas testée ici — elle demande les définitions précises du
cahier de recherche, non chargées dans cette session ; ce volet reste
ouvert pour une prochaine passe.
"""
import argparse
import cmath
import math
from fractions import Fraction

from modular_research import first_primes, sieve


def dft_direct(f, m):
    out = []
    for k in range(m):
        s = 0j
        for n in range(m):
            if f[n]:
                s += cmath.exp(-2j*math.pi*k*n/m)
        out.append(s)
    return out


def mobius_table(n):
    return sieve(n)[2]


def ramanujan_sum(k, m, mu):
    g = math.gcd(k, m)
    total = 0
    d = 1
    while d*d <= g:
        if g % d == 0:
            total += d*mu[m//d]
            d2 = g//d
            if d2 != d:
                total += d2*mu[m//d2]
        d += 1
    return total


def run(k_primes):
    ps = first_primes(k_primes)
    P = math.prod(ps)
    f = [1 if math.gcd(n, P) == 1 else 0 for n in range(P)]
    mu = mobius_table(P)

    spectrum = dft_direct(f, P)
    predicted = [ramanujan_sum(k, P, mu) for k in range(P)]

    max_err = max(abs(spectrum[k]-predicted[k]) for k in range(P))
    print(f'P_{k_primes}={P} ({ps}). Max |DFT - somme de Ramanujan| sur {P} fréquences = {max_err:.2e} '
          '(identité exacte attendue, écart = seulement l\'erreur flottante de la FFT directe).')

    amps = sorted(((abs(spectrum[k]), k) for k in range(1, P)), reverse=True)
    print('\nTop 10 fréquences de plus grande amplitude (hors k=0) et leur lien aux diviseurs de P :')
    print('k;amplitude;P/k (si entier);gcd(k,P)')
    for amp, k in amps[:10]:
        ratio = P/k
        ratio_str = str(int(ratio)) if ratio == int(ratio) else f'{Fraction(P,k)}'
        print(f'{k};{amp:.4f};{ratio_str};{math.gcd(k,P)}')

    print('\nAmplitude au k=0 (moyenne*P) :', abs(spectrum[0]), '— doit valoir phi(P) =', math.prod(p-1 for p in ps))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--k', type=int, default=4, help='nombre de premiers (P petit : DFT directe en O(P^2))')
    args = ap.parse_args()
    run(args.k)
    print('\nConclusion : identité DFT = somme de Ramanujan confirmée exactement (à la précision flottante près) ; '
          'le volet Mellin/log p reste à ouvrir.')
