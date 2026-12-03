#!/usr/bin/env python3
"""EMA · LAB (section 6) — laboratoire reproductible en une commande.

Relie dans une seule exécution : un résultat positif démontré (`verify`),
une recherche de contre-exemple sur la borne locale de R01
(|cov-ref| <= 3*min(1,ppcm/L), cf. research/...md section 3), une
référence CPU, puis, seulement après cette référence, un essai de
performance GPU (CuPy) comparé terme à terme à la sortie CPU.

Exporte un rapport JSON (versions, paramètres, sorties brutes, durées)
pour que l'exécution soit rejouable et auditable indépendamment de cette
session.
"""
import argparse
import contextlib
import datetime
import hashlib
import io
import json
import math
import platform
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

import modular_research as mr
from exp_r01_covariance import sweep

DEFAULT_PAIRS = [(6, 10), (4, 9), (3, 8), (5, 6), (7, 9), (8, 9)]


def _git_commit():
    try:
        return subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=Path(__file__).resolve().parent,
            text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def get_environment():
    info = {
        'timestamp_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'python_version': sys.version.split()[0],
        'platform': platform.platform(),
        'git_commit': _git_commit(),
        'gpu_available': mr._gpu_available(),
    }
    for name in ('numpy', 'mpmath', 'cupy'):
        try:
            mod = __import__(name)
            info[name] = getattr(mod, '__version__', 'inconnue')
        except Exception:
            info[name] = None
    return info


def run_positive_result(kmax):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mr.verify(kmax)
    output = buf.getvalue()
    return {
        'command': f'verify(kmax={kmax})',
        'parameters': {'kmax': kmax},
        'status': 'OK' if output.rstrip().endswith('aucune preuve de RH.') else 'ECHEC',
        'output_sha256': hashlib.sha256(output.encode()).hexdigest(),
        'output': output,
    }


def run_counterexample_search(pairs):
    pairs_tested = []
    any_violation = False
    for d, e in pairs:
        lcm = d * e // math.gcd(d, e)
        _, rows = sweep(d, e, range(1, 2 * lcm + 1))
        violations = []
        for L, err in rows:
            bound = 3 * min(Fraction(1), Fraction(lcm, L))
            if err > bound:
                violations.append({'L': L, 'err': str(err), 'bound': str(bound)})
        any_violation = any_violation or bool(violations)
        pairs_tested.append({'d': d, 'e': e, 'ppcm': lcm, 'L_max': 2 * lcm, 'violations': violations})
    return {
        'description': 'Recherche de contre-exemple a la borne R01 : '
                        '|cov-ref| <= 3*min(1,ppcm/L), tous departs, L=1..2*ppcm.',
        'pairs_tested': pairs_tested,
        'counterexample_found': any_violation,
    }


def run_cpu_reference(n, eps):
    buf = io.StringIO()
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(buf):
        mr.scan(n, eps)
    duration = time.perf_counter() - t0
    output = buf.getvalue()
    return {
        'command': f'scan(n={n}, eps={eps}) backend=cpu',
        'duration_s': duration,
        'output_sha256': hashlib.sha256(output.encode()).hexdigest(),
        'output': output,
    }


def run_gpu_benchmark(n, eps, cpu_output):
    if not mr._gpu_available():
        return {'skipped': True, 'reason': 'CuPy/CUDA indisponible'}
    buf = io.StringIO()
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(buf):
        mr.scan_gpu(n, eps)
    duration = time.perf_counter() - t0
    output = buf.getvalue()
    # Les lignes de donnees doivent concorder ; seule la derniere ligne
    # (mention du backend) differe entre scan et scan_gpu par construction.
    identical = cpu_output.strip().splitlines()[:-1] == output.strip().splitlines()[:-1]
    return {
        'command': f'scan_gpu(n={n}, eps={eps})',
        'duration_s': duration,
        'output_sha256': hashlib.sha256(output.encode()).hexdigest(),
        'output': output,
        'identical_to_cpu_reference': identical,
        'skipped': False,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--kmax', type=int, default=7, help='parametre de verify()')
    ap.add_argument('--scan-n', type=int, default=10_000_000, help='limite de scan() / scan_gpu()')
    ap.add_argument('--epsilon', type=float, default=0.05)
    ap.add_argument('--skip-gpu', action='store_true', help="ne pas lancer l'essai de performance GPU")
    ap.add_argument('--out', default=None, help='chemin du rapport JSON (defaut: results/lab_run.json)')
    args = ap.parse_args()

    out_path = Path(args.out) if args.out else Path(__file__).resolve().parent.parent / 'results' / 'lab_run.json'

    report = {'environment': get_environment()}

    report['positive_result'] = run_positive_result(args.kmax)
    print(f"[1/4] Resultat positif (verify, kmax={args.kmax}) : {report['positive_result']['status']}")

    report['counterexample_search'] = run_counterexample_search(DEFAULT_PAIRS)
    found = report['counterexample_search']['counterexample_found']
    print(f"[2/4] Recherche de contre-exemple (borne R01, {len(DEFAULT_PAIRS)} paires) : "
          f"{'CONTRE-EXEMPLE TROUVE' if found else 'aucun trouve sur le domaine teste'}")

    cpu = run_cpu_reference(args.scan_n, args.epsilon)
    report['cpu_reference'] = cpu
    print(f"[3/4] Reference CPU (scan, n={args.scan_n}) : {cpu['duration_s']:.3f} s")

    if args.skip_gpu:
        report['gpu_benchmark'] = {'skipped': True, 'reason': '--skip-gpu'}
        print('[4/4] Essai de performance GPU : ignore (--skip-gpu)')
    else:
        gpu = run_gpu_benchmark(args.scan_n, args.epsilon, cpu['output'])
        report['gpu_benchmark'] = gpu
        if gpu.get('skipped'):
            print(f"[4/4] Essai de performance GPU : ignore ({gpu['reason']})")
        else:
            speedup = cpu['duration_s'] / gpu['duration_s']
            report['gpu_benchmark']['speedup_vs_cpu'] = speedup
            print(f"[4/4] Essai de performance GPU : {gpu['duration_s']:.3f} s (x{speedup:.1f} vs CPU), "
                  f"sorties identiques au CPU : {gpu['identical_to_cpu_reference']}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"\nRapport exporte : {out_path}")
    print('Portee : verifications sur domaine fini ; aucune preuve de RH, aucune borne asymptotique revendiquee.')


if __name__ == '__main__':
    main()
