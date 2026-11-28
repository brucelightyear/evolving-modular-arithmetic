#!/usr/bin/env python3
"""Laboratoire modulaire — vérifications finies, pas une preuve de RH.
Python 3.10+, bibliothèque standard uniquement.
"""
import argparse
import math
from array import array
from fractions import Fraction


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


def first_primes(k):
    ps = []
    n = 2
    while len(ps) < k:
        if all(n % p for p in ps if p*p <= n):
            ps.append(n)
        n += 1
    return ps


def signed_divisors(ps):
    ds = [(1, 1)]
    for p in ps:
        ds += [(p*d, -s) for d, s in ds]
    return ds


def residue_sum(x, ds):
    return sum((s * ((x/d) % 1) for d, s in ds), Fraction(0))


def verify(kmax):
    print('k;primoriel;densite;variance_exacte;variance_decimale;statut')
    for k in range(1, kmax+1):
        ps = first_primes(k)
        P = math.prod(ps)
        phi = math.prod(p-1 for p in ps)
        D = Fraction(phi, P)
        ds = signed_divisors(ps)
        old = signed_divisors(ps[:-1])
        C = total = squares = 0
        # R(x) = x*D - C(x). Entiers exacts W = P*R(x).
        for x in range(P):
            if x and math.gcd(x, P) == 1:
                C += 1
            W = x*phi-P*C
            total += W
            squares += W*W
            # Inclusion-exclusion et récurrence: vérification indépendante
            # sur tous les points des petites périodes, puis échantillons.
            if k <= 4 or x < 128 or x in (P//2, P-1):
                direct = sum(s*(x%d)*(P//d) for d,s in ds)
                require(W == direct, 'Identité des restes')
                t = Fraction(x)
                require(Fraction(W,P) == residue_sum(t,old)-residue_sum(t/ps[-1],old), 'Récurrence')
        mean = Fraction(total,P**2)
        var = Fraction(squares,P**3)-mean**2
        require(C == phi, 'Cardinalité')
        require(mean == -D/2, 'Espérance')
        require(var == (2**k*D-D**2)/12, 'Variance')
        # Covariance pour toutes les paires de diviseurs via les classes
        # communes. Mesure directe pour toutes les paires si k <= 3.
        if k <= 3:
            for a,_ in ds:
                for b,_ in ds:
                    ea = Fraction(a-1,2*a)
                    eb = Fraction(b-1,2*b)
                    cov = Fraction(sum((x%a)*(x%b) for x in range(P)), P*a*b)-ea*eb
                    require(cov == Fraction(math.gcd(a,b)**2-1,12*a*b),'Covariance')
        print(f'{k};{P};{D};{var};{float(var):.9f};OK')
    print('OK : identités vérifiées sur des domaines finis; aucune preuve de RH.')


def sieve(n):
    prime = bytearray(b'\x01')*(n+1)
    prime[0:2] = b'\x00\x00'
    for p in range(2,math.isqrt(n)+1):
        if prime[p]:
            prime[p*p::p] = b'\x00'*((n-p*p)//p+1)
    ps = [p for p in range(2,n+1) if prime[p]]
    mu = array('b',[1])*(n+1)
    mu[0] = 0
    for p in ps:
        for j in range(p,n+1,p):
            mu[j] = -mu[j]
        for j in range(p*p,n+1,p*p):
            mu[j] = 0
    return prime, ps, mu


def scan(n, eps):
    prime, ps, mu = sieve(n)
    # Contrôles indépendants, factorisation directe sur les premiers entiers.
    trial_primes = first_primes(11)
    for x in range(1,min(n,1000)+1):
        t, sign = x, 1
        for p in trial_primes:
            if p*p > t:
                break
            if t%p == 0:
                t //= p
                if t%p == 0:
                    sign = 0
                    break
                sign = -sign
        if sign and t > 1:
            sign = -sign
        require(mu[x] == sign, f'Mobius({x})')
    print('x;pi(x);k;M(x);max_bloc_abs_M_sur_racine;max_bloc_abs_M_sur_x_puissance;Rk(x)_approx')
    checkpoints = {n}
    z = 10
    while z <= n:
        checkpoints.add(z)
        z *= 10
    M = pi = k = 0
    D = 1.0
    max_sqrt = max_eps = 0.0
    for x in range(1,n+1):
        M += mu[x]
        pi += prime[x]
        while k < len(ps) and ps[k]**2 <= x:
            D *= 1-1/ps[k]
            k += 1
        max_sqrt = max(max_sqrt,abs(M)/math.sqrt(x))
        max_eps = max(max_eps,abs(M)/x**(0.5+eps))
        if x in checkpoints:
            # R_k = x D_k - (pi(x)-k+1), exact sauf D flottant.
            R = x*D-(pi-k+1)
            print(f'{x};{pi};{k};{M};{max_sqrt:.9f};{max_eps:.9f};{R:.9f}')
            max_sqrt = max_eps = 0.0
    print(f'Exploration jusqu’à {n}; epsilon={eps}. Les maxima finis ne prouvent aucune borne asymptotique.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='mode',required=True)
    v = sub.add_parser('verify',help='Vérification exacte des identités sur les périodes')
    v.add_argument('--k',type=int,default=7,choices=range(1,9))
    s = sub.add_parser('scan',help='Exploration de la compensation de Möbius')
    s.add_argument('--limit',type=int,default=1_000_000)
    s.add_argument('--epsilon',type=float,default=.05)
    args = ap.parse_args()
    if args.mode == 'verify':
        verify(args.k)
    else:
        if args.limit < 2 or not math.isfinite(args.epsilon) or args.epsilon <= 0:
            ap.error('limit >= 2 et epsilon fini > 0 requis')
        scan(args.limit,args.epsilon)

if __name__ == '__main__':
    main()
