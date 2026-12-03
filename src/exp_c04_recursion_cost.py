#!/usr/bin/env python3
"""EMA-CORE C04 (H2, coût de la récursion).

Compare deux façons de produire le masque des positions libres sur une
fenêtre [start,start+L) pour les premiers p_1..p_k :

  A. roue explicite    : matérialiser le motif libre/occupé sur TOUTE une
                          période P_k=prod(p_i), coût O(P_k) indépendant de L,
                          puis lire le motif par repliement (n mod P_k).
  B. calcul sur fenêtre : cribler directement les L positions par tranches
                          (comme sieve()), coût O(L), indépendant de P_k.

Objectif : trouver la taille (L, k) à partir de laquelle matérialiser P_k
coûte plus cher que traiter la fenêtre demandée. On ajoute aussi la
récurrence de comptage de Legendre comme référence indépendante pour le
cardinal C_k(x) (pas le masque complet).
"""
import argparse
import math
import time
from functools import lru_cache

from modular_research import first_primes


def free_mask_wheel_explicit(primes, start, length):
    """Lecture par repliement vectorisée (concaténation de tranches de la
    roue), pas une boucle Python élément par élément — sinon la comparaison
    à free_mask_window_direct (lui aussi vectorisé) serait biaisée."""
    P = math.prod(primes)
    t0 = time.perf_counter()
    wheel = bytearray(b'\x01')*P
    for p in primes:
        wheel[0::p] = b'\x00'*((P-1)//p+1)
    t_build = time.perf_counter()-t0

    t0 = time.perf_counter()
    out = bytearray()
    pos = start % P
    remaining = length
    while remaining:
        take = min(P-pos, remaining)
        out += wheel[pos:pos+take]
        remaining -= take
        pos = 0
    t_query = time.perf_counter()-t0
    return out, t_build, t_query, P  # P octets matérialisés (bytearray) ; out comparable par égalité de bytearray


def free_mask_window_direct(primes, start, length):
    t0 = time.perf_counter()
    mask = bytearray(b'\x01')*length
    for p in primes:
        first = (-start) % p
        if first < length:
            count = (length-first-1)//p + 1
            mask[first::p] = b'\x00'*count
    t_total = time.perf_counter()-t0
    return mask, t_total


def legendre_phi(primes):
    """phi(x,k) = #{1<=n<=x : n premier avec p_1..p_k}, récurrence de Legendre,
    référence indépendante de C_k(x)."""
    @lru_cache(maxsize=None)
    def phi(x, k):
        if k == 0 or x <= 0:
            return max(x, 0)
        return phi(x, k-1) - phi(x // primes[k-1], k-1)
    return phi


def cross_check_legendre(primes, xs):
    P = math.prod(primes)
    phi = legendre_phi(tuple(primes))
    for x in xs:
        direct = sum(1 for n in range(1, x+1) if math.gcd(n, P) == 1)
        ref = phi(x, len(primes))
        if direct != ref:
            raise ArithmeticError(f'Legendre désaccord à x={x}: {direct} != {ref}')
    return True


def run_crossover(ks, lengths, start):
    print('k;P_k;L;t_build_roue(s);t_query_roue(s);t_total_roue(s);t_fenetre(s);ratio_roue/fenetre;mem_roue(octets);mem_fenetre(octets)')
    for k in ks:
        primes = first_primes(k)
        P = math.prod(primes)
        for L in lengths:
            mask_a, t_build, t_query, mem_a = free_mask_wheel_explicit(primes, start, L)
            mask_b, t_b = free_mask_window_direct(primes, start, L)
            assert mask_a == mask_b, (k, L)
            t_a = t_build + t_query
            ratio = t_a / t_b if t_b > 0 else float('inf')
            print(f'{k};{P};{L};{t_build:.6f};{t_query:.6f};{t_a:.6f};{t_b:.6f};{ratio:.2f};{mem_a};{L}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--start', type=int, default=10**9+1)
    args = ap.parse_args()

    run_crossover(ks=[4, 5, 6, 7, 8], lengths=[100, 1_000, 10_000, 100_000, 1_000_000], start=args.start)

    ok = cross_check_legendre(first_primes(6), [100, 1000, 10000, 30029, 100000])
    print(f'\nRécurrence de Legendre : accord avec le comptage direct sur les x testés = {ok}.')
    print('Conclusion : reproduit exactement ; voir rapport pour le seuil de rentabilité de la roue explicite.')
