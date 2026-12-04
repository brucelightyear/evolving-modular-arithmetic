#!/usr/bin/env python3
"""EMA-RIEMANN R05 (Axe E, Nyman-Beurling / Báez-Duarte) — essai étendu.

Après le changement de variable u=1/t, approcher l'indicatrice de (0,1]
dans L^2 pondéré par du/u^2 sur [1,infini) équivaut à approcher la
fonction CONSTANTE 1 par des combinaisons de rho_n(u) = frac(u/n), pour n
dans l'ensemble des diviseurs de P_k (le même ensemble que les dimensions
EMA). On compare les coefficients « imposés » c_n = mu(n)/n aux
coefficients OPTIMISÉS, sur le même jeu de diviseurs, avec un second
maillage de quadrature indépendant pour vérifier la stabilité.

mu(n) pour un diviseur n de P_k est connu directement (n est sans
facteur carré par construction) : c'est le signe alterné déjà produit
par `signed_divisors`, sans passer par un crible — ce qui évite de
matérialiser un tableau de taille P_k (infaisable dès k~10).

Amélioration numérique par rapport au premier essai (kmax<=6, cf. rapport
Phase 4) : au lieu de résoudre les équations normales (G=A^T A, qui élève
le conditionnement au carré), on résout directement le problème de
moindres carrés sur la matrice de quadrature A (SVD via `numpy.linalg.
lstsq`), colonnes et cible pondérées par sqrt(densité * poids trapèze) —
ce qui transforme l'intégrale pondérée en produit scalaire euclidien
standard. La distance « imposée » est une simple évaluation ||A c - b||,
sans inversion. cond(A) (pas cond(G)=cond(A)^2) est rapporté.

Portée : aucune borne annoncée. Résultat purement numérique sur le
domaine testé ; un mauvais conditionnement n'est pas une preuve, juste
une limite de calcul en précision flottante.

Extension k=12 -> 14 (au-dela de 12 dimensions) : au-dela de cond(A) ~
1/eps_machine (~4.5e15 en double precision), le solveur SVD n'a plus
aucun chiffre significatif a offrir sur les plus petites valeurs
singulieres -- ce n'est pas un bug, c'est la limite physique de la
precision flottante. Pour rester honnete sur ce point, on rapporte en
plus du rang LAPACK (seuil rcond par defaut) un « rang effectif » a un
seuil relatif strict (1e-10 * plus grande valeur singuliere) : si les
deux rangs divergent nettement, la solution optimisee ne doit etre lue
que sur le sous-espace numeriquement resolu, pas comme un optimum global
exact.
"""
import argparse
import math

import numpy as np

from modular_research import signed_divisors, first_primes


def frac(x):
    return x - np.floor(x)


def quadrature_grid(u_max, points_per_unit):
    n_points = int(u_max*points_per_unit) + 1
    return np.linspace(1.0, u_max, n_points)


def trapezoid_weights(u):
    h = u[1]-u[0]
    w = np.full_like(u, h)
    w[0] = h/2
    w[-1] = h/2
    return w


def design_and_target(ns, u_max, points_per_unit):
    """Colonnes = rho_n(u_i)*scale_i, cible = 1*scale_i, avec
    scale_i = sqrt(densite_i * poids_trapeze_i). ||A c - b||_2 approxime
    alors exactement la norme L^2 ponderee ||sum c_n*rho_n - 1||."""
    u = quadrature_grid(u_max, points_per_unit)
    dens = 1.0/u**2
    scale = np.sqrt(dens*trapezoid_weights(u))
    A = np.stack([frac(u/n) for n in ns], axis=1) * scale[:, None]
    b = scale.copy()
    tail_bound = 1.0/u_max  # |rho|<=1 partout, donc toute entree a une queue <= 1/u_max
    return A, b, tail_bound


def mobius_coeffs(ns, mu_by_n):
    return np.array([mu_by_n[n]/n for n in ns])


def distances(A, b, c_imposed, strict_rel_tol=1e-10):
    d_imp = float(np.linalg.norm(A@c_imposed - b))
    c_opt, _, rank, sv = np.linalg.lstsq(A, b, rcond=None)
    d_opt = float(np.linalg.norm(A@c_opt - b))
    cond_A = sv[0]/sv[-1] if sv[-1] > 0 else math.inf
    effective_rank = int(np.sum(sv > strict_rel_tol*sv[0]))
    return d_imp, d_opt, c_opt, cond_A, rank, effective_rank


def run(kmax, u_max, points_per_unit, u_max2, points_per_unit2):
    eps = np.finfo(np.float64).eps
    precision_wall = 1.0/eps
    print('k;P_k;nb_diviseurs;dist_imposee;dist_optimisee;cond(A);rang_lapack;rang_effectif;tail_bound;dist_imposee_v2;dist_optimisee_v2')
    for k in range(2, kmax+1):
        ps = first_primes(k)
        P = math.prod(ps)
        divs = signed_divisors(ps)  # (n, mu(n)) exact : n sans facteur carre par construction
        mu_by_n = dict(divs)
        ns = sorted(mu_by_n)

        A, b, tail = design_and_target(ns, u_max, points_per_unit)
        c_imp = mobius_coeffs(ns, mu_by_n)
        d_imp, d_opt, c_opt, cond, rank, eff_rank = distances(A, b, c_imp)

        A2, b2, _ = design_and_target(ns, u_max2, points_per_unit2)
        d_imp2, d_opt2, _, _, _, _ = distances(A2, b2, c_imp)

        print(f'{k};{P};{len(ns)};{d_imp:.6f};{d_opt:.6f};{cond:.3e};{rank}/{len(ns)};{eff_rank}/{len(ns)};'
              f'{tail:.6f};{d_imp2:.6f};{d_opt2:.6f}')
        if cond > 0.01*precision_wall:
            print(f'  -> ATTENTION : cond(A)={cond:.2e} approche 1/eps_machine={precision_wall:.2e} ; '
                  f'rang effectif {eff_rank}/{len(ns)} < rang LAPACK {rank}/{len(ns)} possible -- '
                  'lire la solution optimisee comme valide seulement sur le sous-espace resolu.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--kmax', type=int, default=6)
    ap.add_argument('--u-max', type=float, default=400.0)
    ap.add_argument('--points-per-unit', type=float, default=40.0)
    ap.add_argument('--u-max2', type=float, default=800.0)
    ap.add_argument('--points-per-unit2', type=float, default=25.0)
    args = ap.parse_args()
    run(args.kmax, args.u_max, args.points_per_unit, args.u_max2, args.points_per_unit2)
    print('\nConclusion : voir rapport — comparaison coefficients imposes vs optimises, '
          'stabilite face a la seconde quadrature, et evolution avec le nombre de diviseurs.')
