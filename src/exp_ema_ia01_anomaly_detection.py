#!/usr/bin/env python3
"""EMA-IA-01 — les mesures de résidus EMA aident-elles un détecteur d'anomalie ?

Question (telle que proposée) : à taux de fausses alertes égal, un modèle
détecte-t-il mieux une anomalie de distribution quand on lui fournit les
mesures EMA (en plus des statistiques usuelles) ?

Cas d'étude : des « programmes » synthétiques qui répartissent des
identifiants numériques entre G groupes via group(id) = (a*id+b) mod G, a
étant un inverse (unité) mod G — donc exactement uniforme en espérance pour
une entrée uniforme. Certains programmes (« biaisés ») introduisent en plus
une règle cachée : pour id ≡ r (mod p), le groupe est redirigé vers une
cible fixe avec probabilité ε. G=13 est choisi premier et distinct de tout
p candidat (2,3,5,7,11) pour qu'aucune structure CRT triviale (G et p non
coprimes) ne crée une corrélation résiduelle déjà présente dans les
programmes NON biaisés — sans quoi la comparaison serait faussée dès le
départ.

Deux modèles (régression ridge, forme fermée, numpy — aucune nouvelle
dépendance), entraînés sur les mêmes lignes d'exécution et évalués sur des
programmes totalement inédits :
  A. statistiques usuelles (fréquences par groupe, test du chi² au carré
     contre l'uniforme, moyenne/écart-type des identifiants d'entrée).
  B. A + mesures de résidus EMA : V de Cramér (réutilisé sans modification
     depuis exp_mini01_03_toy_transform.py) entre (id mod q) et le groupe
     assigné, pour q dans {2,3,5,7,11} (candidats fixes, le modèle ne sait
     pas lequel, s'il y en a un, porte le biais).
Témoin simple (non appris) : chi² au carré contre l'uniforme sur les
comptages PAR PROGRAMME regroupés (pas par exécution), utilisé directement
comme score d'alerte.

Protocole (tel que proposé) :
1. Programmes scindés en train/validation/test AVANT de générer des
   exécutions ; toutes les exécutions d'un même programme restent dans le
   même lot (sinon le modèle pourrait reconnaître un programme déjà vu).
2. Seuil fixé sur validation pour un taux de fausses alertes cible de 5 %
   (centile 95 des scores des programmes NON biaisés de validation).
3. Taux de détection rapporté sur test (programmes inédits), avec
   intervalle de Wilson à 95 %, taux de fausses alertes réalisé sur test
   (contrôle que le seuil transfère correctement), et coût de calcul
   isolé des mesures EMA.
"""
import argparse
import math
import random
import time

import numpy as np

from exp_mini01_03_toy_transform import cramers_v

GROUPS = 13  # premier, distinct de tous les p candidats -> pas de structure CRT triviale
CANDIDATE_PRIMES = [2, 3, 5, 7, 11]
BIAS_PRIMES = [3, 5, 7, 11]  # p=2 exclu : 50% des id affectés, biais plus "franc" que "léger"
BIAS_EPS = 0.12
ID_RANGE = 10_000_000


def make_program(rng, biased):
    a = rng.randrange(1, GROUPS)  # GROUPS premier : tout a in [1,GROUPS) est une unité
    b = rng.randrange(GROUPS)
    prog = {'a': a, 'b': b, 'biased': biased}
    if biased:
        prog['p'] = rng.choice(BIAS_PRIMES)
        prog['r'] = rng.randrange(prog['p'])
        prog['target'] = rng.randrange(GROUPS)
        prog['eps'] = BIAS_EPS
    return prog


def run_program(prog, ids, rng):
    groups = [(prog['a']*n + prog['b']) % GROUPS for n in ids]
    if prog['biased']:
        p, r, target, eps = prog['p'], prog['r'], prog['target'], prog['eps']
        for i, n in enumerate(ids):
            if n % p == r and rng.random() < eps:
                groups[i] = target
    return groups


def execution_features(ids, groups):
    counts = [0]*GROUPS
    for g in groups:
        counts[g] += 1
    n = len(ids)
    expected = n/GROUPS
    freq = [c/n for c in counts]
    chi2 = sum((c-expected)**2/expected for c in counts)
    ema_feats = [cramers_v(list(zip((idv % q for idv in ids), groups)), range(q), range(GROUPS))
                 for q in CANDIDATE_PRIMES]
    mean_id = sum(ids)/n
    std_id = (sum((x-mean_id)**2 for x in ids)/n)**0.5
    usual = freq + [chi2, mean_id/ID_RANGE, std_id/ID_RANGE]
    return usual, ema_feats, counts


def make_dataset(n_fair, n_biased, n_exec, n_ids, rng):
    """Retourne (train_rows, programs) :
    - train_rows : une entree par EXECUTION (program_id, biased, usual, ema, counts)
      -- utilise pour l'entrainement (plus de lignes, granularite fine).
    - programs : dict program_id -> {biased, ids (toutes executions concatenees),
      groups (idem)} -- utilise pour l'evaluation (une decision par PROGRAMME,
      sur des donnees regroupees comme le ferait le temoin, et pas une moyenne
      de scores calcules separement sur des echantillons plus petits et plus
      bruites)."""
    train_rows = []
    programs = {}
    for prog_id in range(n_fair + n_biased):
        biased = prog_id >= n_fair
        prog = make_program(rng, biased)
        all_ids, all_groups = [], []
        for _ in range(n_exec):
            ids = [rng.randrange(ID_RANGE) for _ in range(n_ids)]
            groups = run_program(prog, ids, rng)
            usual, ema, counts = execution_features(ids, groups)
            train_rows.append({'program_id': prog_id, 'biased': biased, 'usual': usual, 'ema': ema, 'counts': counts})
            all_ids += ids
            all_groups += groups
        programs[prog_id] = {'biased': biased, 'ids': all_ids, 'groups': all_groups}
    return train_rows, programs


def ridge_fit(X, y, lam):
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    mu, sigma = X.mean(axis=0), X.std(axis=0)
    sigma[sigma == 0] = 1.0
    Xs = (X-mu)/sigma
    Xb = np.hstack([Xs, np.ones((len(Xs), 1))])
    n_feat = Xb.shape[1]
    reg = lam*np.eye(n_feat)
    reg[-1, -1] = 0.0  # pas de régularisation sur le biais
    w = np.linalg.solve(Xb.T@Xb + reg, Xb.T@y)
    return mu, sigma, w


def ridge_score(X, mu, sigma, w):
    X = np.asarray(X, dtype=float)
    Xs = (X-mu)/sigma
    Xb = np.hstack([Xs, np.ones((len(Xs), 1))])
    return Xb@w


def wilson_ci(successes, n, z=1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    phat = successes/n
    denom = 1+z*z/n
    center = (phat + z*z/(2*n))/denom
    half = z/denom*math.sqrt(phat*(1-phat)/n + z*z/(4*n*n))
    return phat, max(0.0, center-half), min(1.0, center+half)


def program_features(programs):
    """Une ligne (usual, ema) par programme, calculee sur ses executions
    REGROUPEES (memes id/groupes concatenes) -- comparable terme a terme au
    temoin, qui regroupe aussi avant de calculer son chi2."""
    out = {}
    for pid, d in programs.items():
        usual, ema, _ = execution_features(d['ids'], d['groups'])
        out[pid] = {'biased': d['biased'], 'usual': usual, 'ema': ema}
    return out


def witness_scores(programs):
    """Chi2 au carre sur les comptages regroupes par programme (meme donnees
    que program_features, score = la statistique chi2 directement)."""
    out = {}
    for pid, d in programs.items():
        counts = [0]*GROUPS
        for g in d['groups']:
            counts[g] += 1
        n = len(d['groups'])
        expected = n/GROUPS
        chi2 = sum((c-expected)**2/expected for c in counts)
        out[pid] = (d['biased'], chi2)
    return out


def detection_at_fpr(val_scores, test_scores, target_fpr):
    fair_val = sorted(s for biased, s in val_scores.values() if not biased)
    idx = min(len(fair_val)-1, max(0, int(round((1-target_fpr)*(len(fair_val)-1)))))
    threshold = fair_val[idx]

    fair_test = [s for biased, s in test_scores.values() if not biased]
    biased_test = [s for biased, s in test_scores.values() if biased]
    fpr_test = sum(1 for s in fair_test if s > threshold)/len(fair_test)
    detected = sum(1 for s in biased_test if s > threshold)
    rate, lo, hi = wilson_ci(detected, len(biased_test))
    return threshold, fpr_test, detected, len(biased_test), rate, lo, hi


def run(n_fair_train, n_biased_train, n_fair_val, n_biased_val, n_fair_test, n_biased_test,
        n_exec, n_ids, lam, target_fpr, seed):
    rng = random.Random(seed)
    print(f'Programmes : train={n_fair_train+n_biased_train} ({n_fair_train} loyaux/{n_biased_train} biaisés), '
          f'val={n_fair_val+n_biased_val}, test={n_fair_test+n_biased_test} — scindés AVANT génération des '
          f'exécutions ({n_exec} par programme, {n_ids} identifiants chacune). G={GROUPS} groupes, '
          f'primes candidats={CANDIDATE_PRIMES}, primes de biais possibles={BIAS_PRIMES}, eps={BIAS_EPS}.')

    train_rows, train_progs = make_dataset(n_fair_train, n_biased_train, n_exec, n_ids, rng)
    _, val_progs = make_dataset(n_fair_val, n_biased_val, n_exec, n_ids, rng)
    _, test_progs = make_dataset(n_fair_test, n_biased_test, n_exec, n_ids, rng)

    # Biais réalisé (transparence sur ce que "léger" signifie ici), sur données d'exécution individuelles :
    biased_rows = [r for r in train_rows if r['biased']]
    fair_rows = [r for r in train_rows if not r['biased']]
    max_dev_biased = [max(r['usual'][:GROUPS]) - 1/GROUPS for r in biased_rows]
    max_dev_fair = [max(r['usual'][:GROUPS]) - 1/GROUPS for r in fair_rows]
    print(f'\nBiais réalisé (écart max à 1/G sur une exécution) : biaisés moyenne={sum(max_dev_biased)/len(max_dev_biased):.4f} '
          f'vs loyaux moyenne={sum(max_dev_fair)/len(max_dev_fair):.4f} (G=1/{GROUPS}={1/GROUPS:.4f}).')

    # Entraînement sur les EXÉCUTIONS individuelles (plus de lignes, granularité fine).
    X_train_A = [r['usual'] for r in train_rows]
    X_train_B = [r['usual']+r['ema'] for r in train_rows]
    y_train = [1.0 if r['biased'] else 0.0 for r in train_rows]

    mu_A, sig_A, w_A = ridge_fit(X_train_A, y_train, lam)
    mu_B, sig_B, w_B = ridge_fit(X_train_B, y_train, lam)

    # Évaluation sur les PROGRAMMES, données regroupées (mêmes exécutions
    # concaténées) -- comparaison à armes égales avec le témoin, qui regroupe
    # aussi avant de calculer son chi2.
    def eval_set(programs):
        feats = program_features(programs)
        pids = list(feats.keys())
        XA = [feats[pid]['usual'] for pid in pids]
        XB = [feats[pid]['usual']+feats[pid]['ema'] for pid in pids]
        sA = ridge_score(XA, mu_A, sig_A, w_A)
        sB = ridge_score(XB, mu_B, sig_B, w_B)
        out_A = {pid: (feats[pid]['biased'], s) for pid, s in zip(pids, sA)}
        out_B = {pid: (feats[pid]['biased'], s) for pid, s in zip(pids, sB)}
        return out_A, out_B

    val_A, val_B = eval_set(val_progs)
    test_A, test_B = eval_set(test_progs)
    val_W, test_W = witness_scores(val_progs), witness_scores(test_progs)

    print('\nmodele;seuil(val,fpr_cible={:.0%});fpr_test_realise;detectes/biaises_test;taux_detection;IC95_bas;IC95_haut'.format(target_fpr))
    results = {}
    for name, (vs, ts) in (('A_statistiques_usuelles', (val_A, test_A)),
                            ('B_A+residus_EMA', (val_B, test_B)),
                            ('temoin_chi2_simple', (val_W, test_W))):
        thr, fpr_t, det, n_biased, rate, lo, hi = detection_at_fpr(vs, ts, target_fpr)
        results[name] = (rate, lo, hi)
        print(f'{name};{thr:.4f};{fpr_t:.4f};{det}/{n_biased};{rate:.4f};{lo:.4f};{hi:.4f}')

    print('\n--- Coût de calcul : mesures EMA isolées (5 V de Cramér vs statistiques usuelles) ---')
    sample_ids = [rng.randrange(ID_RANGE) for _ in range(n_ids)]
    prog0 = make_program(rng, False)
    groups0 = run_program(prog0, sample_ids, rng)
    t0 = time.perf_counter()
    for _ in range(20):
        counts = [0]*GROUPS
        for g in groups0:
            counts[g] += 1
        chi2 = sum((c-n_ids/GROUPS)**2/(n_ids/GROUPS) for c in counts)
    t_usual = (time.perf_counter()-t0)/20
    t0 = time.perf_counter()
    for _ in range(20):
        for q in CANDIDATE_PRIMES:
            cramers_v(list(zip((idv % q for idv in sample_ids), groups0)), range(q), range(GROUPS))
    t_ema = (time.perf_counter()-t0)/20
    print(f'statistiques_usuelles_s;{t_usual:.6f}')
    print(f'mesures_EMA_5primes_s;{t_ema:.6f}')
    print(f'surcout_EMA_x;{t_ema/t_usual:.2f}')

    print('\nConclusion : voir rapport.')
    rate_A, rate_B, rate_W = results['A_statistiques_usuelles'][0], results['B_A+residus_EMA'][0], results['temoin_chi2_simple'][0]
    if rate_B > rate_A + 0.03 and rate_B > rate_W + 0.03:
        verdict = ("Dans cette tâche, les mesures de résidus EMA permettent à un modèle de repérer davantage "
                   "d'anomalies pour le même taux de fausses alertes.")
    else:
        verdict = "Dans cette tâche, les statistiques usuelles suffisent (ajout d'EMA non décisif face au témoin)."
    print(verdict)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--n-train', type=int, default=300, help='programmes loyaux (et biaisés) en train, donc 2x ce nombre au total')
    ap.add_argument('--n-val', type=int, default=300)
    ap.add_argument('--n-test', type=int, default=400)
    ap.add_argument('--n-exec', type=int, default=4)
    ap.add_argument('--n-ids', type=int, default=600)
    ap.add_argument('--lam', type=float, default=1.0, help='regularisation ridge (valeur par defaut, pas de recherche d\'hyperparametres)')
    ap.add_argument('--target-fpr', type=float, default=0.05)
    ap.add_argument('--seed', type=int, default=20261204)
    args = ap.parse_args()
    run(args.n_train, args.n_train, args.n_val, args.n_val, args.n_test, args.n_test,
        args.n_exec, args.n_ids, args.lam, args.target_fpr, args.seed)
