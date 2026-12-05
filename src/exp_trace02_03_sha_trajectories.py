#!/usr/bin/env python3
"""EMA-SHA TRACE-02/03 — trajectoires SHA-256 (modèle reconstruit).

Le CSV original n'étant pas dans le dépôt, on reconstruit une trajectoire
équivalente : implémentation de la fonction de compression SHA-256 qui
expose le registre de travail 'a' (32 bits) à chaque ronde, pour 3 entrées
distinctes, puis projection sur 44 modules (les 44 premiers nombres
premiers). Le nombre exact d'états (67) du CSV original n'est pas
reproduit à l'identique (ici : état initial + 64 rondes + état final
après rétroaction = 66) ; voir le rapport pour cette réserve.

TRACE-02 : couverture des résidus, répétitions, transitions par ronde.
TRACE-03 : pour chaque ronde, nombre de résidus distincts sur les 3
           entrées et nombre de modules à "pas constant" (r2-r1 == r3-r2
           mod p).
"""
import argparse
import hashlib

from modular_research import first_primes

K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]
H0 = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]
MASK = 0xFFFFFFFF


def rotr(x, n):
    return ((x >> n) | (x << (32-n))) & MASK


def message_schedule(block64):
    w = list(int.from_bytes(block64[i:i+4], 'big') for i in range(0, 64, 4))
    for t in range(16, 64):
        s0 = rotr(w[t-15], 7) ^ rotr(w[t-15], 18) ^ (w[t-15] >> 3)
        s1 = rotr(w[t-2], 17) ^ rotr(w[t-2], 19) ^ (w[t-2] >> 10)
        w.append((w[t-16] + s0 + w[t-7] + s1) & MASK)
    return w


def compress_with_trace(block64):
    """Retourne la liste des valeurs du registre 'a' : état initial (H0[0]),
    puis une par ronde (64), puis l'état final après rétroaction — 66 états."""
    a, b, c, d, e, f, g, h = H0
    w = message_schedule(block64)
    trace = [a]
    for t in range(64):
        s1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = (h + s1 + ch + K[t] + w[t]) & MASK
        s0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (s0 + maj) & MASK
        h, g, f, e = g, f, e, (d + t1) & MASK
        d, c, b, a = c, b, a, (t1 + t2) & MASK
        trace.append(a)
    trace.append((a + H0[0]) & MASK)  # rétroaction (registre a seulement, pour la trajectoire)
    return trace


def sha256_block(msg_bytes):
    """Un seul bloc de 64 octets, avec bourrage standard si msg_bytes < 56."""
    assert len(msg_bytes) <= 55
    bit_len = len(msg_bytes)*8
    block = msg_bytes + b'\x80' + b'\x00'*(55-len(msg_bytes)) + bit_len.to_bytes(8, 'big')
    assert len(block) == 64
    return block


def run(inputs, n_modules):
    primes = first_primes(n_modules)
    traces = [compress_with_trace(sha256_block(msg)) for msg in inputs]
    n_states = len(traces[0])

    # vérif indépendante : le dernier état (rétroaction incluse) doit
    # correspondre aux 32 premiers bits du vrai condensé SHA-256.
    for msg, tr in zip(inputs, traces):
        ref = int.from_bytes(hashlib.sha256(msg).digest()[:4], 'big')
        if tr[-1] != ref:
            raise ArithmeticError(f'désaccord avec hashlib pour {msg!r}: {tr[-1]:#x} != {ref:#x}')

    print(f'{len(inputs)} entrées, {n_states} états par entrée, {len(primes)} modules par état '
          f'= {len(inputs)*n_states*len(primes)} résidus (registre a seul, après vérification face à hashlib).')

    print('\n--- TRACE-02 : couverture des résidus par ronde (3 entrées, 44 modules) ---')
    print('ronde;residus_distincts_sur_3_moyen;modules_avec_3_residus_distincts;repetitions_totales')
    for t in range(n_states):
        distinct_counts = []
        n_distinct_modules = 0
        repeats = 0
        for p in primes:
            vals = [tr[t] % p for tr in traces]
            d = len(set(vals))
            distinct_counts.append(d)
            if d == len(inputs):
                n_distinct_modules += 1
            repeats += len(inputs) - d
        avg_d = sum(distinct_counts)/len(distinct_counts)
        print(f'{t};{avg_d:.3f};{n_distinct_modules}/{len(primes)};{repeats}')

    print('\n--- TRACE-03 : pas constant (r2-r1 == r3-r2 mod p), triplet des 3 entrées ---')
    print('ronde;modules_3_residus_distincts;modules_pas_constant_non_nul')
    for t in range(n_states):
        n_distinct = 0
        n_constant_step = 0
        for p in primes:
            r1, r2, r3 = (tr[t] % p for tr in traces)
            if len({r1, r2, r3}) == 3:
                n_distinct += 1
            step1, step2 = (r2-r1) % p, (r3-r2) % p
            if step1 == step2 and step1 != 0:
                n_constant_step += 1
        print(f'{t};{n_distinct}/{len(primes)};{n_constant_step}/{len(primes)}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--modules', type=int, default=44)
    args = ap.parse_args()
    inputs = [b'EMA-trajectoire-1', b'EMA-trajectoire-2', b'EMA-trajectoire-3']
    run(inputs, args.modules)
    print('\nConclusion : voir rapport — modèle reconstruit, vérifié face à hashlib.sha256 sur le dernier état.')
