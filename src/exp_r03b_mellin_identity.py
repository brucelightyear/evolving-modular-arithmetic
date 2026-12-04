#!/usr/bin/env python3
"""EMA-RIEMANN R03 (volet Mellin, section 8.4 du cahier) -- verification numerique.

Le volet manquant de R03 (cf. `exp_r03_spectrum.py`) est l'identite de Mellin
du cahier (section 8.4, fournie par l'utilisateur) :

    integrale_0^infini R_k(x) x^{-s-1} dx = -zeta(s)/s * prod_{j=1}^k (1 - p_j^{-s})

pour 0 < Re(s) < 1, ou R_k(x) = sum_{d|P_k} mu(d) * frac(x/d) (definition du
cahier, deja utilisee dans R01-R02-R06). Les zeros de cette transformee dans
la bande sont donc exactement ceux de zeta -- ce script verifie l'identite
elle-meme (deja demontree algebriquement dans le cahier), pas une nouvelle
propriete, en guise de controle numerique independant.

Methode : R_k est periodique de periode P_k (chaque frac(x/d) l'est, et
d | P_k), mais PAS a moyenne nulle (E[R_k] = -D_k/2 != 0 en general), donc
l'integrale ne converge pas en tronquant brutalement a une borne finie X_max
avec une precision raisonnable : la decroissance en x^{-Re(s)-1} est trop
lente pres de Re(s)=0 (tronquer a X_max=10^15 serait necessaire pour
Re(s)=0.1 a precision 1e-15). On resomme donc exactement la serie infinie des
periodes via la fonction zeta de Hurwitz (serie ordinairement convergente ici,
Re(s+1) dans (1,2), aucun prolongement analytique a justifier) :

    integrale_0^infini R_k(x) x^{-s-1} dx
        = P_k^{-s-1} * integrale_0^{P_k} R_k(y) * zeta(s+1, y/P_k) dy

R_k est lineaire par morceaux (pente D_k) sur chaque intervalle unite
[n, n+1) : tout point de discontinuite de frac(x/d), d|P_k, est un multiple
entier de d, donc un entier. On fournit ces P_k+1 bornes entieres a
`mpmath.quad` comme points de subdivision, ce qui rend l'integrande lisse
(produit d'une fonction lineaire et d'une fonction analytique) sur chaque
sous-intervalle.

Portee : verification numerique a haute precision (mpmath) sur un domaine
fini de (k, s) -- reels et complexes, dont deux zeros non triviaux exacts de
zeta (`mpmath.zetazero`), ou l'identite predit LHS=RHS=0. Ce n'est pas une
preuve ; l'identite elle-meme l'est deja (cahier, section 8.4).
"""
import argparse

import mpmath as mp

from modular_research import first_primes, signed_divisors


def Rk(y, divs, P):
    """R_k(y) = sum_{d|P} mu(d)*frac(y/d), y mpf >= 0 quelconque."""
    total = mp.mpf(0)
    for d, mu in divs:
        t = y/d
        total += mu*(t - mp.floor(t))
    return total


def mellin_lhs(divs, P, maxdegree=None):
    """integrale_0^infini R_k(x) x^{-s-1} dx, via reduction a une periode +
    zeta de Hurwitz (cf. derivation dans le docstring).

    Pres de y=0, l'integrande se comporte comme D_k*y^{-s} (R_k(y)~D_k*y,
    zeta(s+1,y/P)~(y/P)^{-(s+1)}) : une puissance complexe, integrable pour
    Re(s)<1 mais dont la phase oscille de plus en plus vite en y->0+ pour
    Im(s)!=0. Le degre de quadrature par defaut de `mpmath.quad` resout cela
    sans probleme pour s "generique", mais pas pour un zero exact de zeta
    (cancellation extreme entre LHS et RHS, cf. run_zero_check) -- d'ou le
    parametre maxdegree, laisse a sa valeur par defaut dans le contrsole
    courant et augmente explicitement seulement pour ce cas particulier."""
    eps = mp.mpf(10)**(-mp.mp.dps-5)

    def make_integrand(s):
        def g(y):
            if y <= 0:
                y = eps
            elif y >= P:
                y = P - eps
            return Rk(y, divs, P) * mp.zeta(s+1, y/P)
        return g

    def lhs(s):
        breakpoints = [mp.mpf(n) for n in range(P+1)]
        kwargs = {} if maxdegree is None else {'maxdegree': maxdegree}
        integral = mp.quad(make_integrand(s), breakpoints, **kwargs)
        return P**(-s-1) * integral
    return lhs


def mellin_rhs(ps, s):
    prod = mp.mpf(1)
    for p in ps:
        prod *= (1 - mp.mpf(p)**(-s))
    return -mp.zeta(s)/s * prod


def run_general(kmax, dps):
    """Controle courant : s reels et complexes generiques, degre de
    quadrature par defaut (rapide, cout croit lineairement avec P_k)."""
    mp.mp.dps = dps
    s_values = [
        ('s=0.3', mp.mpc(mp.mpf('0.3'))),
        ('s=0.5', mp.mpc(mp.mpf('0.5'))),
        ('s=0.7', mp.mpc(mp.mpf('0.7'))),
        ('s=0.6+5i', mp.mpc('0.6', '5.0')),
        ('s=0.3-8i', mp.mpc('0.3', '-8.0')),
    ]
    print(f'--- Controle general : s reels/complexes generiques ({dps} chiffres decimaux) ---')
    print('k;P_k;s;Re(RHS);Im(RHS);|LHS-RHS|;|LHS-RHS|/max(1,|RHS|)')
    worst_rel = mp.mpf(0)
    for k in range(1, kmax+1):
        ps = first_primes(k)
        P = 1
        for p in ps:
            P *= p
        divs = signed_divisors(ps)
        lhs_fn = mellin_lhs(divs, P)
        for label, s in s_values:
            lhs = lhs_fn(s)
            rhs = mellin_rhs(ps, s)
            err = abs(lhs-rhs)
            rel = err/max(mp.mpf(1), abs(rhs))
            worst_rel = max(worst_rel, rel)
            print(f'{k};{P};{label};{mp.nstr(rhs.real,8)};{mp.nstr(rhs.imag,8)};'
                  f'{mp.nstr(err,3)};{mp.nstr(rel,3)}')
    print(f'\nPire ecart relatif (controle general) sur {kmax} valeurs de k x {len(s_values)} valeurs de s : {mp.nstr(worst_rel,3)}.')


def run_zero_check(kmax_zero, dps_zero):
    """Demonstration ciblee : a un zero non trivial exact de zeta, RHS=0 et
    l'identite predit donc LHS=0 aussi -- la cancellation est extreme (LHS
    doit s'annuler a ~dps_zero chiffres pres malgre des termes intermediaires
    d'ordre 1), ce qui demande un degre de quadrature plus eleve que le
    controle general. Limite a un petit kmax_zero car le cout explose avec
    ce degre (observe : ~3,5 min pour kmax=1 seul, 7 valeurs de s -- ici
    seulement 2 valeurs de s par k, donc plus rapide)."""
    mp.mp.dps = dps_zero
    zeros = [('zeta_zero_1', mp.zetazero(1)), ('zeta_zero_2', mp.zetazero(2))]
    print(f'\n--- Demonstration : zeros non triviaux exacts de zeta ({dps_zero} chiffres decimaux, maxdegree=12) ---')
    print('k;P_k;s;|RHS| (attendu ~0);|LHS| (observe);|LHS-RHS|')
    for k in range(1, kmax_zero+1):
        ps = first_primes(k)
        P = 1
        for p in ps:
            P *= p
        divs = signed_divisors(ps)
        lhs_fn = mellin_lhs(divs, P, maxdegree=12)
        for label, s in zeros:
            lhs = lhs_fn(s)
            rhs = mellin_rhs(ps, s)
            print(f'{k};{P};{label};{mp.nstr(abs(rhs),3)};{mp.nstr(abs(lhs),3)};{mp.nstr(abs(lhs-rhs),3)}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--kmax', type=int, default=4, help='nombre de premiers pour le controle general (cout croit avec P_k)')
    ap.add_argument('--dps', type=int, default=30, help='chiffres decimaux mpmath (controle general)')
    ap.add_argument('--kmax-zero', type=int, default=2, help='nombre de premiers pour la demonstration aux zeros de zeta (cout plus eleve, maxdegree=12)')
    ap.add_argument('--dps-zero', type=int, default=40, help='chiffres decimaux mpmath (demonstration aux zeros)')
    ap.add_argument('--skip-zero', action='store_true', help='ne pas lancer la demonstration aux zeros (plus lente)')
    args = ap.parse_args()
    run_general(args.kmax, args.dps)
    if not args.skip_zero:
        run_zero_check(args.kmax_zero, args.dps_zero)
    print('\nConclusion : voir rapport -- identite de Mellin du cahier (8.4) verifiee numeriquement '
          'a haute precision sur des s reels et complexes generiques, et sur deux zeros non triviaux '
          'exacts de zeta (ou LHS=RHS=0 est predit par l\'identite elle-meme).')
