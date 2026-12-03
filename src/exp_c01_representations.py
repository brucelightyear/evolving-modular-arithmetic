#!/usr/bin/env python3
"""EMA-CORE C01 (H1, choix des coordonnées).

Tâche commune : produire le masque des positions libres (gcd(n,P_k)=1) sur
une fenêtre [start,start+L) inédite, avec trois représentations recevant les
mêmes premiers p_1..p_k et la même fenêtre :

  1. binaire/directe   : gcd(n, P_k) == 1 par l'arithmétique entière standard.
  2. vecteur de résidus : r_i = n mod p_i, maintenus par incrément (+1, retour
                           à 0 à p_i) ; libre ssi aucune coordonnée n'est nulle.
  3. base mixte primorielle : n = d_0 + p_0*(d_1 + p_1*(d_2 + ...)) (chiffres
                           positionnels, PAS des résidus individuels) ; pour
                           en tirer le statut libre il faut reconstruire n et
                           retester — aucun raccourci propre à cette écriture.

Les trois doivent produire le même masque exact. On mesure le temps par
méthode (construction incluse) et la taille de description par entier.
"""
import argparse
import math
import time

from modular_research import first_primes


def free_mask_binary(P, start, length):
    return [math.gcd(n, P) == 1 for n in range(start, start+length)]


def free_mask_residue_vector(primes, start, length):
    r = [start % p for p in primes]
    mask = [False]*length
    for i in range(length):
        mask[i] = all(ri != 0 for ri in r)
        for j, p in enumerate(primes):
            r[j] += 1
            if r[j] == p:
                r[j] = 0
    return mask


def free_mask_sieve_vectorized(primes, start, length):
    """Même idée que le vecteur de résidus (positions où une coordonnée est
    nulle), mais exploitée par tranches (comme sieve() du prototype) plutôt
    que par une boucle Python élément par élément."""
    mask = bytearray(b'\x01')*length
    for p in primes:
        first = (-start) % p
        if first < length:
            count = (length-first-1)//p + 1
            mask[first::p] = b'\x00'*count
    return [bool(b) for b in mask]


def mixed_radix_digits(primes, n):
    """Chiffres positionnels n = d_0 + p_0*(d_1 + p_1*(d_2 + ...)). Ce ne
    sont PAS les résidus (n mod p_i) individuels au-delà de d_0."""
    digits = []
    m = n
    for p in primes:
        digits.append(m % p)
        m //= p
    return digits


def free_mask_mixed_radix(primes, P, start, length):
    mask = [False]*length
    for i, n in enumerate(range(start, start+length)):
        digits = mixed_radix_digits(primes, n)
        # Reconstruction nécessaire : la représentation positionnelle ne
        # donne pas directement n mod p_i pour i>0.
        m = 0
        for d, p in zip(reversed(digits), reversed(primes)):
            m = m*p + d
        mask[i] = math.gcd(m, P) == 1
    return mask


def description_bits(primes, start, length):
    P = math.prod(primes)
    n_max = start+length-1
    bits_binary = n_max.bit_length()
    bits_vector = sum((p-1).bit_length() for p in primes)  # résidus 0..p_i-1
    bits_mixed = bits_vector  # mêmes radices, même cardinalité P = produit des p_i
    return bits_binary, bits_vector, bits_mixed


def run(k, start, length):
    primes = first_primes(k)
    P = math.prod(primes)
    print(f"k={k} premiers {primes}, P={P}, fenêtre [{start},{start+length}) (L={length}).")

    t0 = time.perf_counter()
    m1 = free_mask_binary(P, start, length)
    t1 = time.perf_counter()
    m2 = free_mask_residue_vector(primes, start, length)
    t2 = time.perf_counter()
    m3 = free_mask_mixed_radix(primes, P, start, length)
    t3 = time.perf_counter()
    m4 = free_mask_sieve_vectorized(primes, start, length)
    t4 = time.perf_counter()

    assert m1 == m2 == m3 == m4, 'désaccord entre représentations'

    bits_binary, bits_vector, bits_mixed = description_bits(primes, start, length)
    print(f"  Masques identiques sur les {length} positions (vérifié par assert).")
    print(f"  Temps : binaire/direct={t1-t0:.4f}s, "
          f"vecteur de résidus (boucle Python)={t2-t1:.4f}s, "
          f"base mixte+reconstruction={t3-t2:.4f}s, "
          f"résidus vectorisés par tranches={t4-t3:.4f}s")
    print(f"  Bits de description par entier : binaire={bits_binary}, "
          f"vecteur de résidus={bits_vector}, base mixte={bits_mixed} (mêmes radices)")
    print(f"  Gain du vecteur de résidus (boucle Python) sur le binaire/direct : "
          f"{(t1-t0)/(t2-t1):.2f}x (construction incluse)")
    print(f"  Gain des résidus vectorisés par tranches sur le binaire/direct : "
          f"{(t1-t0)/(t4-t3):.2f}x (construction incluse)")
    return (t1-t0, t2-t1, t3-t2, t4-t3), (bits_binary, bits_vector, bits_mixed)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--k', type=int, default=7)
    ap.add_argument('--start', type=int, default=10**9+1)  # fenêtre inédite
    ap.add_argument('--length', type=int, default=200_000)
    args = ap.parse_args()
    run(args.k, args.start, args.length)
    print('Conclusion : reproduit exactement (masques identiques) ; voir rapport pour le gain et son coût.')
