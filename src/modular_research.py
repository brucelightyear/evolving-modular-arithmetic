#!/usr/bin/env python3
"""Laboratoire modulaire — vérifications finies, pas une preuve de RH.
Python 3.10+, bibliothèque standard uniquement (CuPy optionnel pour `scan --backend gpu`).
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
        Ws = array('q', [0])*P
        # R(x) = x*D - C(x). Entiers exacts W = P*R(x).
        for x in range(P):
            if x and math.gcd(x, P) == 1:
                C += 1
            W = x*phi-P*C
            Ws[x] = W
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
        # Réflexion R_k(P-1-x) = -D-R_k(x), soit W(P-1-x)+W(x)+phi == 0 en entiers.
        for x in range(P):
            require(Ws[x]+Ws[P-1-x]+phi == 0, 'Réflexion')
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


def _checkpoints(n):
    checkpoints = {n}
    z = 10
    while z <= n:
        checkpoints.add(z)
        z *= 10
    return checkpoints


def _validate_mobius(get_mu, upto):
    # Contrôle indépendant, factorisation directe sur les premiers entiers.
    trial_primes = first_primes(11)
    for x in range(1, upto+1):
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
        require(get_mu(x) == sign, f'Mobius({x})')


def scan(n, eps):
    prime, ps, mu = sieve(n)
    _validate_mobius(lambda x: mu[x], min(n, 1000))
    print('x;pi(x);k;M(x);max_bloc_abs_M_sur_racine;max_bloc_abs_M_sur_x_puissance;Rk(x)_approx')
    checkpoints = _checkpoints(n)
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


def _gpu_available():
    try:
        import cupy as cp
        return cp.cuda.runtime.getDeviceCount() > 0
    except Exception:
        return False


# Un thread par entier x du bloc. Au plus un facteur premier de x peut
# dépasser sqrt(x) (deux facteurs > sqrt(x) donneraient un produit > x) :
# la boucle sur les petits premiers suffit donc à trancher primalité et
# facteur carré, et le reliquat rem>1 signale cet unique grand facteur.
_SIEVE_MOBIUS_KERNEL_SRC = r'''
extern "C" __global__
void sieve_mobius(const long long lo, const int size,
                   const long long* primes, const int nprimes,
                   unsigned char* is_prime, signed char* mu) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= size) return;
    long long x = lo + (long long)i;
    if (x < 2) {
        is_prime[i] = 0;
        mu[i] = (x == 1) ? 1 : 0;
        return;
    }
    long long rem = x;
    int flips = 0;
    bool zero = false;
    for (int j = 0; j < nprimes; j++) {
        long long p = primes[j];
        if (p * p > rem) break;
        if (rem % p == 0) {
            int count = 0;
            while (rem % p == 0) { rem /= p; count++; }
            if (count >= 2) { zero = true; break; }
            flips++;
        }
    }
    if (zero) {
        mu[i] = 0;
        is_prime[i] = 0;
        return;
    }
    bool had_small_factor = (flips > 0);
    if (rem > 1) flips++;
    mu[i] = (flips % 2 == 0) ? 1 : -1;
    is_prime[i] = had_small_factor ? 0 : 1;
}
'''


def scan_gpu(n, eps, block_size=1 << 24, threads=256):
    import cupy as cp
    import numpy as np

    block_size = max(block_size, 1000)  # couvre la validation Möbius ci-dessous
    kernel = cp.RawKernel(_SIEVE_MOBIUS_KERNEL_SRC, 'sieve_mobius')
    ps = sieve(math.isqrt(n))[1]
    ps_sq = [p*p for p in ps]
    primes_dev = cp.asarray(ps, dtype=cp.int64)
    nprimes = len(ps)

    checkpoints = sorted(_checkpoints(n))
    cp_idx = 0
    M_total = pi_total = k_total = 0
    D = 1.0
    window_start = 1
    cur_max_sqrt = cur_max_eps = 0.0
    first_mu_host = None

    print('x;pi(x);k;M(x);max_bloc_abs_M_sur_racine;max_bloc_abs_M_sur_x_puissance;Rk(x)_approx')
    lo = 1
    while lo <= n:
        hi = min(lo + block_size, n + 1)
        size = hi - lo

        is_prime = cp.empty(size, dtype=cp.uint8)
        mu = cp.empty(size, dtype=cp.int8)
        blocks = (size + threads - 1) // threads
        kernel((blocks,), (threads,),
               (np.int64(lo), np.int32(size), primes_dev, np.int32(nprimes), is_prime, mu))

        if first_mu_host is None:
            first_mu_host = cp.asnumpy(mu[:min(n, 1000)])
            _validate_mobius(lambda x: int(first_mu_host[x-1]), min(n, 1000))

        pi_global = pi_total + cp.cumsum(is_prime.astype(cp.int64))
        M_global = M_total + cp.cumsum(mu.astype(cp.int64))
        x_arr = cp.arange(lo, hi, dtype=cp.float64)
        absM = cp.abs(M_global).astype(cp.float64)
        vals_sqrt = absM / cp.sqrt(x_arr)
        vals_eps = absM / cp.power(x_arr, 0.5 + eps)

        pi_total = int(pi_global[-1].get())
        M_total = int(M_global[-1].get())

        seg_start = window_start
        while cp_idx < len(checkpoints) and checkpoints[cp_idx] < hi:
            xc = checkpoints[cp_idx]
            a, b = seg_start - lo, xc - lo + 1
            if b > a:
                cur_max_sqrt = max(cur_max_sqrt, float(cp.max(vals_sqrt[a:b]).get()))
                cur_max_eps = max(cur_max_eps, float(cp.max(vals_eps[a:b]).get()))
            while k_total < nprimes and ps_sq[k_total] <= xc:
                D *= 1 - 1/ps[k_total]
                k_total += 1
            Mx = int(M_global[xc - lo].get())
            pix = int(pi_global[xc - lo].get())
            R = xc*D - (pix - k_total + 1)
            print(f'{xc};{pix};{k_total};{Mx};{cur_max_sqrt:.9f};{cur_max_eps:.9f};{R:.9f}')
            cur_max_sqrt = cur_max_eps = 0.0
            seg_start = xc + 1
            cp_idx += 1

        if seg_start < hi:
            a = seg_start - lo
            cur_max_sqrt = max(cur_max_sqrt, float(cp.max(vals_sqrt[a:]).get()))
            cur_max_eps = max(cur_max_eps, float(cp.max(vals_eps[a:]).get()))
        window_start = hi
        lo = hi

    print(f'Exploration jusqu’à {n}; epsilon={eps}; backend=GPU (CuPy). '
          f'Les maxima finis ne prouvent aucune borne asymptotique.')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='mode',required=True)
    v = sub.add_parser('verify',help='Vérification exacte des identités sur les périodes')
    v.add_argument('--k',type=int,default=7,choices=range(1,9))
    s = sub.add_parser('scan',help='Exploration de la compensation de Möbius')
    s.add_argument('--limit',type=int,default=1_000_000)
    s.add_argument('--epsilon',type=float,default=.05)
    s.add_argument('--backend',choices=['auto','cpu','gpu'],default='auto',
                    help='auto: GPU (CuPy) si disponible, sinon CPU')
    s.add_argument('--gpu-block',type=int,default=1<<24,help='taille de bloc GPU (en entiers)')
    args = ap.parse_args()
    if args.mode == 'verify':
        verify(args.k)
    else:
        if args.limit < 2 or not math.isfinite(args.epsilon) or args.epsilon <= 0:
            ap.error('limit >= 2 et epsilon fini > 0 requis')
        backend = args.backend
        if backend == 'auto':
            backend = 'gpu' if _gpu_available() else 'cpu'
        elif backend == 'gpu' and not _gpu_available():
            ap.error('backend gpu demandé mais CuPy/CUDA indisponible')
        if backend == 'gpu':
            scan_gpu(args.limit,args.epsilon,args.gpu_block)
        else:
            scan(args.limit,args.epsilon)

if __name__ == '__main__':
    main()
