#!/usr/bin/env python3
"""EMA-RIEMANN R02 (Axe B, ajout d'une dimension).

Identité testée, pour tout entier x >= 0 : R_{k+1}(x) = R_k(x) - R_k(x/q),
où q = p_{k+1} est le nouveau premier et R_k(t) = t*D_k - C_k(floor(t)) est
étendu aux rationnels t >= 0. R_k(x) est exactement périodique de période
P_k = prod(p_1..p_k) : C_k croît de exactement phi(P_k) = P_k*D_k par
période complète, donc x*D_k - C_k(x) retombe sur la même valeur.

Archive les fenêtres de compensation (signes opposés : quasi-annulation) et
de renforcement (signes identiques : quasi-addition) sur une période de
R_{k+1}.
"""
import argparse
import math
from fractions import Fraction

from modular_research import first_primes


def R_table(ps):
    """R_k(x) exact (Fraction) pour x = 0..P-1, avec P = prod(ps). R_k est
    périodique de période P au-delà de ce tableau (voir docstring du module)."""
    P = math.prod(ps)
    phi = math.prod(p-1 for p in ps)
    D = Fraction(phi, P)
    C = 0
    R = [Fraction(0)] * P
    for x in range(P):
        if x and math.gcd(x, P) == 1:
            C += 1
        R[x] = x*D - C
    return R, P, D


def Rk_int(R, P, x):
    """R_k(x) pour un entier x >= 0 quelconque, via la périodicité exacte."""
    return R[x % P]


def Rk_rational(R, D, P, t):
    """R_k(t) pour t rationnel >= 0, via l'extension R_k(t)=t*D-C_k(floor(t))."""
    ft = math.floor(t)
    Rk_floor = Rk_int(R, P, ft)
    Ck_floor = ft*D - Rk_floor
    return t*D - Ck_floor


def run(kmax):
    rows = []
    for k in range(1, kmax):
        ps_k = first_primes(k)
        ps_k1 = first_primes(k+1)
        q = ps_k1[-1]
        Rk, Pk, Dk = R_table(ps_k)
        Rk1, Pk1, Dk1 = R_table(ps_k1)

        comp_best = (None, None)          # (plus petit ratio |R_{k+1}|/(|a|+|b|), x)
        reinf_best = (Fraction(-1), None)  # (plus grand ratio, x)
        max_Rk1 = Fraction(0)

        for x in range(Pk1):
            a = Rk_int(Rk, Pk, x)
            b = Rk_rational(Rk, Dk, Pk, Fraction(x, q))
            lhs = a - b
            rhs = Rk1[x]
            if lhs != rhs:
                raise ArithmeticError(f'R02 violée en x={x}, k={k}: {lhs} != {rhs}')
            max_Rk1 = max(max_Rk1, abs(rhs))
            denom = abs(a) + abs(b)
            if denom > 0:
                ratio = abs(rhs) / denom
                if comp_best[0] is None or ratio < comp_best[0]:
                    comp_best = (ratio, x)
                if ratio > reinf_best[0]:
                    reinf_best = (ratio, x)

        rows.append((k, q, Pk1, Dk1, max_Rk1, comp_best, reinf_best))
    return rows


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--kmax', type=int, default=6, help='teste k=1..kmax-1 -> k+1')
    args = ap.parse_args()

    rows = run(args.kmax)
    print('k;q;P_(k+1);D_(k+1);max|R_(k+1)|;x_compensation;ratio_compensation;x_renforcement;ratio_renforcement')
    for k, q, Pk1, Dk1, max_Rk1, comp_best, reinf_best in rows:
        cr, cx = comp_best
        rr, rx = reinf_best
        print(f'{k};{q};{Pk1};{float(Dk1):.6f};{float(max_Rk1):.6f};{cx};{float(cr):.6f};{rx};{float(rr):.6f}')
    print("Identité R_(k+1)(x)=R_k(x)-R_k(x/q) vérifiée exhaustivement (ArithmeticError sinon).")
    print('Conclusion : reproduit exactement sur tous les domaines testés ; voir rapport pour les fenêtres extrêmes.')
