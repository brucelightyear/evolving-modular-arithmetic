#!/usr/bin/env python3
"""EMA-CORE C02 (H2, premier suivant) — génération récursive des premiers.

Règle testée : en partant de P=1, le plus petit entier n>1 avec gcd(n,P)==1
est toujours premier ; on l'ajoute au référentiel (P *= n) et on recommence.
Chaque premier découvert est comparé à un crible indépendant (sieve()).
"""
import argparse
import math

from modular_research import sieve, require


def discover_primes_via_wheel(count):
    """Reproduit la règle EMA : plus petit entier libre > 1, roue répliquée."""
    ps = []
    P = 1
    while len(ps) < count:
        n = 2
        while math.gcd(n, P) != 1:
            n += 1
        ps.append(n)
        P *= n
    return ps


def run(count):
    wheel_ps = discover_primes_via_wheel(count)
    bound = wheel_ps[-1]
    sieve_ps = sieve(bound)[1]

    require(wheel_ps == sieve_ps, 'Désaccord roue vs crible indépendant')

    # Traitement de 1 : jamais choisi (la boucle interne part de n=2).
    require(1 not in wheel_ps, "1 n'est pas un premier")

    # Traitement du premier introduit et de son carré : juste après
    # l'incorporation de p dans P, p et p^2 ne sont plus libres.
    P = 1
    for p in wheel_ps:
        require(math.gcd(p, P) == 1, f'{p} doit être libre avant son incorporation')
        P *= p
        require(math.gcd(p, P) != 1, f'{p} doit être éliminé juste après son incorporation')
        require(math.gcd(p*p, P) != 1, f'{p}^2 doit être éliminé juste après son incorporation')

    return wheel_ps


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--count', type=int, default=500, help='nombre de premiers à découvrir')
    args = ap.parse_args()

    ps = run(args.count)
    print(f'{len(ps)} premiers découverts par la roue, identiques au crible indépendant sieve().')
    print(f'Premier : {ps[0]} … dernier : {ps[-1]}.')
    print("Traitement de 1, du premier introduit et de son carré : conforme à chaque étape.")
    print('Conclusion : reproduit exactement sur ce domaine fini.')
