#!/usr/bin/env python3
"""EMA-RIEMANN R01 (Axe A, covariance locale) — premier essai local.

Sur une fenêtre [start, start+L), mesure la covariance empirique de
(n mod d)/d et (n mod e)/e, et l'écart à la valeur de période complète
(gcd(d,e)^2-1)/(12*d*e). d=6, e=10 (ppcm=30) : balayer les 30 départs et
les longueurs 29, 30, 31. Puis étendre aux paires de diviseurs de 210.
"""
import argparse
import math
from fractions import Fraction

from modular_research import signed_divisors, first_primes


def window_covariance(d, e, start, length):
    """Covariance empirique de (n mod d)/d et (n mod e)/e sur [start, start+length)."""
    xs = range(start, start+length)
    ea = sum(Fraction(x % d, d) for x in xs) / length
    eb = sum(Fraction(x % e, e) for x in xs) / length
    cov = sum(Fraction(x % d, d) * Fraction(x % e, e) for x in xs) / length - ea*eb
    return cov


def full_period_value(d, e):
    return Fraction(math.gcd(d, e)**2 - 1, 12*d*e)


def sweep(d, e, lengths):
    lcm = d*e // math.gcd(d, e)
    ref = full_period_value(d, e)
    rows = []
    for L in lengths:
        max_err = Fraction(0)
        for start in range(lcm):
            cov = window_covariance(d, e, start, L)
            err = abs(cov - ref)
            max_err = max(max_err, err)
            if L == lcm:
                assert cov == ref, (d, e, start, L, cov, ref)
        rows.append((L, max_err))
    return ref, rows


def run_primary():
    d, e = 6, 10
    ref, rows = sweep(d, e, [29, 30, 31])
    print(f"d={d}, e={e}, ppcm={d*e//math.gcd(d,e)}, valeur pleine période = {ref} = {float(ref):.6f}")
    lcm = d*e//math.gcd(d, e)
    for L, max_err in rows:
        bound = 3*min(1, Fraction(lcm, L))
        print(f"  L={L:3d} : erreur max sur les {lcm} départs = {max_err} ({float(max_err):.6f}) "
              f"<= borne 3min(1,ppcm/L)={float(bound):.6f} : {max_err <= bound}")
    print("Les 30 fenêtres de longueur 30 retrouvent exactement la valeur pleine période (vérifié par assert).")


def run_length_sweep(d=6, e=10, span=90):
    """Balaie L=1..span (au lieu de ppcm+-1 seulement) pour situer les
    longueurs les plus favorables (erreur nulle, multiples du ppcm) et les
    plus défavorables (maxima locaux de l'erreur) entre deux multiples."""
    lcm = d*e // math.gcd(d, e)
    ref = full_period_value(d, e)
    _, rows = sweep(d, e, range(1, span+1))
    favorable = [L for L, err in rows if err == 0]
    worst = max(rows, key=lambda r: r[1])
    print(f"\nBalayage étendu L=1..{span} (d={d}, e={e}, ppcm={lcm}) :")
    print(f"  Longueurs favorables (erreur nulle) : {favorable}")
    print(f"  Longueur la plus défavorable : L={worst[0]}, erreur max = {worst[1]} ({float(worst[1]):.6f})")
    non_zero_errs = [(L, err) for L, err in rows if err > 0]
    worst_local_maxima = []
    for i in range(1, len(non_zero_errs)-1):
        L, err = non_zero_errs[i]
        if err >= non_zero_errs[i-1][1] and err >= non_zero_errs[i+1][1]:
            worst_local_maxima.append((L, err))
    print(f"  Maxima locaux entre deux multiples du ppcm : {[(L, float(e)) for L, e in worst_local_maxima]}")
    return favorable, worst, rows


def run_extension():
    ps = first_primes(4)  # 2,3,5,7 -> 210
    P = math.prod(ps)
    ds = [a for a, _ in signed_divisors(ps)]  # tous les diviseurs de 210
    print(f"\nExtension aux diviseurs de {P} ({len(ds)} diviseurs) : erreur max sur fenêtres L=ppcm(d,e).")
    worst = (Fraction(0), None, None)
    for i, d in enumerate(ds):
        for e in ds[i+1:]:
            lcm = d*e // math.gcd(d, e)
            if lcm > 2000:
                continue  # garder l'essai rapide ; les grands ppcm suivent le même calcul
            ref = full_period_value(d, e)
            cov = window_covariance(d, e, 0, lcm)
            err = abs(cov - ref)
            if err > worst[0]:
                worst = (err, d, e)
            assert err == 0, (d, e, cov, ref)
    print(f"Toutes les paires testées (ppcm<=2000) retrouvent exactement la valeur de période complète ; erreur max = {worst[0]}.")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.parse_args()
    run_primary()
    run_length_sweep()
    run_extension()
    print('\nConclusion : reproduit exactement sur domaine fini (période complète) ; voir rapport pour les écarts hors période.')
