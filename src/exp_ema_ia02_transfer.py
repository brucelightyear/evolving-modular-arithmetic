#!/usr/bin/env python3
"""EMA-IA-02 — le gain des résidus (IA-01) se transfère-t-il à de nouveaux biais ?

Point de départ : IA-01 (commit baa26ff) a trouvé, à 5% de fausses alertes,
56% de détection avec les statistiques usuelles seules (M1 ici), 59,25% avec
un chi² marginal (M0 ici) et 67,75% avec les statistiques usuelles enrichies
des résidus EMA (M4 ici), sur un biais qui dépendait d'un résidu connu (une
seule famille). Trois questions distinctes, non confondues par IA-01 :

  1. Information : à modèle et données identiques, les résidus ajoutent-ils
     un gain par rapport aux statistiques usuelles enrichies d'une
     représentation générique de l'entrée (tranches id/temps) ?
  2. Apprentissage : un test direct (non appris) sur les résidus obtient-il
     déjà l'essentiel du résultat d'un modèle appris (M4) ?
  3. Transfert : le gain persiste-t-il sur une famille de défaut ENTIÈREMENT
     exclue de l'entraînement, notamment quand le défaut ne dépend pas d'un
     résidu (plage d'identifiants, épisode temporel) ?

Quatre familles de défaut (le défaut porte toujours sur l'association entre
une entrée -- identifiant ou position temporelle -- et le groupe assigné) :
  A. Résidu connu  -- injection IA-01 reprise à l'identique (redirection
     d'une fraction eps des événements id≡r mod p vers un groupe cible).
     Témoin positif, raccord avec IA-01. NE préserve PAS l'histogramme des
     groupes (par construction, comme dans IA-01).
  B. Période inédite -- préférence conditionnée par id mod 17 ou mod 19,
     deux modules réservés à l'injection et jamais vus en entrée (donc
     étrangers aux 5 modules candidats 2,3,5,7,11).
  C. Plage d'identifiants -- préférence pour les id dans un intervalle
     contigu de l'espace des identifiants, position tirée par programme.
  D. Épisode temporel -- préférence pendant une tranche contiguë de
     l'ordre des événements (l'ordre de tirage des id est indépendant du
     temps, puisque les id sont tirés i.i.d.).

B, C, D préservent EXACTEMENT l'histogramme des 13 groupes de chaque
programme : au lieu de rediriger des événements, on ÉCHANGE les groupes de
deux événements de strates opposées (un événement de la strate visée dont
le groupe n'est pas la cible, un événement hors strate dont le groupe EST
la cible), ce qui change seulement quels événements portent quel groupe,
jamais le décompte global. Un chi² marginal est donc, par construction,
incapable de distinguer la version saine et la version biaisée d'un même
programme pour B/C/D -- c'est un contrôle d'intégrité attendu, pas un échec.

Cinq méthodes comparées :
  M0 chi² marginal sur les 13 groupes (non appris).                  -- IA-01 témoin
  M1 ridge sur statistiques usuelles seules (fréquences+chi²+moments). -- IA-01 "A"
  M2 M1 + deux V de Cramér génériques : groupe × tranche d'identifiants
     (8 tranches fixes) et groupe × tranche temporelle relative (8 tranches
     fixes) -- un témoin appris capable d'exploiter une dépendance locale
     SANS savoir qu'elle est "résiduelle".
  M3 test direct (non appris) : V de Cramér(id mod q, groupe) pour chacun
     des 5 modules candidats, normalisé (moyenne/écart-type calculés sur les
     programmes sains d'entraînement) puis maximum des 5 scores normalisés.
  M4 M2 + les 5 V de Cramér résiduels d'IA-01 (mêmes modules candidats). -- IA-01 "B"

Chaque lineage (un programme sain de base) engendre, sur les MÊMES
exécutions (mêmes id, même ordre), une vue saine et les 4 vues biaisées
(A, B, C, D) -- ce qui permet un bootstrap appairé par lineage. Programmes
scindés en train/validation/test AVANT génération ; au sein d'un lot, toutes
les exécutions d'un lineage restent ensemble. Le seuil de décision de
chaque méthode est fixé sur les programmes SAINS de validation (5% de
fausses alertes cible), gelé, puis appliqué au test.

Cinq essais : "vu" (entraînement sur A+B+C+D) puis quatre essais à famille
exclue ("sans_A".."sans_D", cette famille absente de l'entraînement et de
la calibration, évaluée seulement au test). Le contraste principal
préspécifié est la moyenne des écarts de détection M4-M2 sur les essais
sans_C et sans_D, intensité principale, avec IC95% par bootstrap conjoint
(rééchantillonnage des lineages de test ET des programmes sains de
validation -- donc le seuil est recalculé à chaque réplication).

Contrôle de falsification : les mêmes lineages, mais le lien entre le
vecteur d'identifiants et les événements est permuté AU SEIN de chaque
programme avant de calculer les 5 V de Cramér résiduels (groupes et
statistiques usuelles inchangés) -- si l'avantage de M4 sur M2 survit à
cette permutation, c'est un signal de fuite et non d'information résiduelle.
"""
import argparse
import random
import time
import tracemalloc
from collections import Counter

import numpy as np

from exp_mini01_03_toy_transform import cramers_v
from exp_ema_ia01_anomaly_detection import ridge_fit, ridge_score, wilson_ci, detection_at_fpr

GROUPS = 13
CANDIDATE_PRIMES = [2, 3, 5, 7, 11]      # modules d'entrée (IA-01), jamais ceux de l'injection B
BIAS_PRIMES_A = [3, 5, 7, 11]
RESERVED_PERIODS_B = [17, 19]            # réservés à l'injection de B, jamais une caractéristique
EPS_A = {'faible': 0.06, 'principal': 0.12, 'fort': 0.25}
ID_RANGE = 10_000_000

N_BINS_RANGE = 8
N_BINS_TIME = 8
RANGE_WIDTH_FRAC_C = 0.20
TIME_WIDTH_FRAC_D = 0.20

# Intensités d'échange (fraction des événements d'une exécution visée par une
# tentative d'échange) pour B/C/D -- calibrées sur le pilote (balayage 0.015 a
# 0.20 a n=40-60 lineages : 0.015 proche du hasard, 0.035 ~50-60% de detection
# M2/M4 sans saturer, 0.08 quasi saturee ~98-100%), cf. rapport.
SWAP_INTENSITY = {'faible': 0.015, 'principal': 0.035, 'fort': 0.08}

N_EXEC = 4
N_IDS = 600
FAMILIES = ['A', 'B', 'C', 'D']

SEEDS = dict(pilote=20270001,
             train=20270101, val=20270102, test=20270103,
             extra_healthy_train=20270111, extra_healthy_val=20270112, extra_healthy_test=20270113,
             falsification=20270301, bootstrap=20270401,
             train2=20270501, val2=20270502, test2=20270503,
             extra_healthy_train2=20270511, extra_healthy_val2=20270512, extra_healthy_test2=20270513)


# ---------------------------------------------------------------------------
# Construction des lineages
# ---------------------------------------------------------------------------

def make_affine(rng):
    a = rng.randrange(1, GROUPS)   # GROUPS premier : tout a in [1,GROUPS) est une unité
    b = rng.randrange(GROUPS)
    return a, b


def fair_groups(ids, a, b):
    return [(a*n + b) % GROUPS for n in ids]


def gen_execution_ids(rng, n_ids, profile):
    if profile == 'standard':
        return [rng.randrange(ID_RANGE) for _ in range(n_ids)]
    # 'plage_reduite' : identifiants restreints a une sous-plage aleatoire
    # (largeur variable) -- teste que les methodes ne confondent pas une
    # heterogeneite naturelle d'entree avec un biais.
    width = int(rng.uniform(0.3, 1.0) * ID_RANGE)
    start = rng.randrange(0, ID_RANGE - width + 1)
    return [start + rng.randrange(width) for _ in range(n_ids)]


def apply_bias_A(ids, groups, rng, eps):
    p = rng.choice(BIAS_PRIMES_A)
    r = rng.randrange(p)
    target = rng.randrange(GROUPS)
    out = list(groups)
    for i, n in enumerate(ids):
        if n % p == r and rng.random() < eps:
            out[i] = target
    return out, {'p': p, 'r': r, 'target': target, 'eps': eps, 'n_swap': None, 'n_attempts': None}


def swap_bias(mask, groups, target, n_attempts, rng):
    """Echange les groupes de deux evenements de strates opposees (un dans
    la strate visee sans le groupe cible, un hors strate avec le groupe
    cible) pour creer une preference SANS changer l'histogramme global.
    Retourne (nouveaux_groupes, n_echanges_reellement_effectues)."""
    out = list(groups)
    in_wrong = [i for i, s in enumerate(mask) if s and out[i] != target]
    out_right = [i for i, s in enumerate(mask) if not s and out[i] == target]
    rng.shuffle(in_wrong)
    rng.shuffle(out_right)
    n_swap = min(n_attempts, len(in_wrong), len(out_right))
    for k in range(n_swap):
        i, j = in_wrong[k], out_right[k]
        out[i], out[j] = out[j], out[i]
    return out, n_swap


def apply_bias_B(ids, groups, rng, intensity_frac):
    period = rng.choice(RESERVED_PERIODS_B)
    r = rng.randrange(period)
    target = rng.randrange(GROUPS)
    mask = [(n % period == r) for n in ids]
    n_attempts = max(1, round(intensity_frac*len(ids)))
    out, n_swap = swap_bias(mask, groups, target, n_attempts, rng)
    return out, {'period': period, 'r': r, 'target': target, 'n_swap': n_swap, 'n_attempts': n_attempts}


def apply_bias_C(ids, groups, rng, intensity_frac):
    width = int(RANGE_WIDTH_FRAC_C * ID_RANGE)
    start = rng.randrange(0, ID_RANGE - width)
    target = rng.randrange(GROUPS)
    mask = [(start <= n < start+width) for n in ids]
    n_attempts = max(1, round(intensity_frac*len(ids)))
    out, n_swap = swap_bias(mask, groups, target, n_attempts, rng)
    return out, {'start': start, 'width': width, 'target': target, 'n_swap': n_swap, 'n_attempts': n_attempts}


def apply_bias_D(ids, groups, rng, intensity_frac):
    n = len(ids)
    width = max(1, int(TIME_WIDTH_FRAC_D * n))
    start = rng.randrange(0, max(1, n - width))
    target = rng.randrange(GROUPS)
    mask = [(start <= i < start+width) for i in range(n)]
    n_attempts = max(1, round(intensity_frac*n))
    out, n_swap = swap_bias(mask, groups, target, n_attempts, rng)
    return out, {'start': start, 'width': width, 'target': target, 'n_swap': n_swap, 'n_attempts': n_attempts}


BIAS_FN = {'B': apply_bias_B, 'C': apply_bias_C, 'D': apply_bias_D}


def make_paired_lineage(rng, lineage_id, eps_a, intensity_bcd):
    """Un lineage = une version saine + ses 4 variantes biaisees (A,B,C,D),
    sur les MEMES executions (memes id, meme ordre) -- partagent toutes le
    meme lineage_id, utilise pour le bootstrap apparie."""
    a, b = make_affine(rng)
    executions = []
    for _ in range(N_EXEC):
        ids = gen_execution_ids(rng, N_IDS, 'standard')
        base = fair_groups(ids, a, b)
        views = {'sain': list(base)}
        meta = {}
        views['A'], meta['A'] = apply_bias_A(ids, base, rng, eps_a)
        for fam in ('B', 'C', 'D'):
            views[fam], meta[fam] = BIAS_FN[fam](ids, base, rng, intensity_bcd)
        executions.append({'ids': ids, 'views': views, 'meta': meta})
    return {'lineage_id': lineage_id, 'executions': executions}


def make_healthy_extra_lineage(rng, lineage_id, profile):
    executions = []
    for _ in range(N_EXEC):
        a, b = make_affine(rng)
        n_ids = N_IDS if profile == 'standard' else max(50, int(N_IDS*rng.uniform(0.5, 1.5)))
        ids = gen_execution_ids(rng, n_ids, profile)
        groups = fair_groups(ids, a, b)
        executions.append({'ids': ids, 'views': {'sain': groups}, 'meta': {}})
    return {'lineage_id': lineage_id, 'executions': executions, 'profile': profile}


def check_histogram_preserved(lineage):
    """Controle d'integrite : B/C/D doivent preserver EXACTEMENT l'histogramme
    des groupes de la version saine, A ne doit PAS (par construction)."""
    for ex in lineage['executions']:
        base_hist = Counter(ex['views']['sain'])
        for fam in ('B', 'C', 'D'):
            if Counter(ex['views'][fam]) != base_hist:
                raise AssertionError(f"Histogramme non preserve pour la famille {fam} (lineage {lineage['lineage_id']})")
        if Counter(ex['views']['A']) == base_hist:
            pass  # A peut coincider par hasard a tres faible eps ; pas une erreur en soi


# ---------------------------------------------------------------------------
# Caracteristiques
# ---------------------------------------------------------------------------

def pool_program(lineage, view_key):
    ids, groups, rel_time = [], [], []
    for ex in lineage['executions']:
        n = len(ex['ids'])
        ids += ex['ids']
        groups += ex['views'][view_key]
        rel_time += [i/n for i in range(n)]
    return ids, groups, rel_time


def usual_features(ids, groups):
    n = len(ids)
    counts = [0]*GROUPS
    for g in groups:
        counts[g] += 1
    expected = n/GROUPS
    freq = [c/n for c in counts]
    chi2 = sum((c-expected)**2/expected for c in counts)
    mean_id = sum(ids)/n
    std_id = (sum((x-mean_id)**2 for x in ids)/n)**0.5
    return freq + [chi2, mean_id/ID_RANGE, std_id/ID_RANGE]


CHI2_IDX = GROUPS  # position du chi2 marginal dans usual_features -- c'est le score M0


def ema_features(ids, groups, scramble_rng=None):
    use_ids = ids
    if scramble_rng is not None:
        use_ids = list(ids)
        scramble_rng.shuffle(use_ids)  # casse l'association id<->evenement (controle de falsification)
    return [cramers_v(list(zip((idv % q for idv in use_ids), groups)), range(q), range(GROUPS))
            for q in CANDIDATE_PRIMES]


def local_features(ids, groups, rel_time):
    range_bucket = [min(N_BINS_RANGE-1, idv*N_BINS_RANGE//ID_RANGE) for idv in ids]
    time_bucket = [min(N_BINS_TIME-1, int(t*N_BINS_TIME)) for t in rel_time]
    v_range = cramers_v(list(zip(range_bucket, groups)), range(N_BINS_RANGE), range(GROUPS))
    v_time = cramers_v(list(zip(time_bucket, groups)), range(N_BINS_TIME), range(GROUPS))
    return [v_range, v_time]


def feature_bundle(ids, groups, rel_time, scramble_rng=None):
    return usual_features(ids, groups), local_features(ids, groups, rel_time), ema_features(ids, groups, scramble_rng)


def execution_rows(lineage, view_keys, scramble_rng=None):
    """Une ligne par (execution, vue incluse) -- granularite fine pour
    l'entrainement, comme IA-01. `view_keys` : liste de (label, cle_de_vue)."""
    rows = []
    for ex in lineage['executions']:
        n = len(ex['ids'])
        rel_time = [i/n for i in range(n)]
        for label, key in view_keys:
            groups = ex['views'][key]
            usual, local, ema = feature_bundle(ex['ids'], groups, rel_time, scramble_rng)
            rows.append({'label': label, 'biased': label != 'sain', 'usual': usual, 'local': local, 'ema': ema})
    return rows


# ---------------------------------------------------------------------------
# Modeles
# ---------------------------------------------------------------------------

def fit_methods(train_rows, lam):
    X1 = [r['usual'] for r in train_rows]
    X2 = [r['usual']+r['local'] for r in train_rows]
    X4 = [r['usual']+r['local']+r['ema'] for r in train_rows]
    y = [1.0 if r['biased'] else 0.0 for r in train_rows]
    models = {'M1': ridge_fit(X1, y, lam), 'M2': ridge_fit(X2, y, lam), 'M4': ridge_fit(X4, y, lam)}
    healthy_ema = np.array([r['ema'] for r in train_rows if not r['biased']])
    mu3, sig3 = healthy_ema.mean(axis=0), healthy_ema.std(axis=0)
    sig3[sig3 == 0] = 1.0
    models['M3'] = (mu3, sig3)
    return models


def score_bundle(bundle, models):
    usual, local, ema = bundle
    scores = {'M0': usual[CHI2_IDX]}
    scores['M1'] = float(ridge_score([usual], *models['M1'])[0])
    scores['M2'] = float(ridge_score([usual+local], *models['M2'])[0])
    scores['M4'] = float(ridge_score([usual+local+ema], *models['M4'])[0])
    mu3, sig3 = models['M3']
    scores['M3'] = max((e-m)/s for e, m, s in zip(ema, mu3, sig3))
    return scores


def score_pool(lineages, view_key, models, scramble_rng=None):
    out = {}
    for lin in lineages:
        ids, groups, rel_time = pool_program(lin, view_key)
        bundle = feature_bundle(ids, groups, rel_time, scramble_rng)
        out[lin['lineage_id']] = score_bundle(bundle, models)
    return out


# ---------------------------------------------------------------------------
# Caches de caracteristiques : le calcul des caracteristiques (usual/local/
# ema) ne depend QUE des donnees brutes (id, groupes, temps), jamais des
# modeles -- on le fait UNE SEULE FOIS par (lineage, execution, vue), puis on
# reutilise ce cache pour les 5 essais (vu + 4 sans_X), qui ne different que
# par la composition de l'entrainement et par le reajustement (rapide) des
# modeles. Sans ce cache, chaque essai recalculait les memes caracteristiques
# de validation/test depuis zero (observe : ~5-6x plus lent).
# ---------------------------------------------------------------------------

def precompute_train_rows(lineages, views):
    rows = []
    for lin in lineages:
        for ex in lin['executions']:
            n = len(ex['ids'])
            rel_time = [i/n for i in range(n)]
            for view in views:
                groups = ex['views'][view]
                usual, local, ema = feature_bundle(ex['ids'], groups, rel_time)
                rows.append({'view': view, 'biased': view != 'sain', 'usual': usual, 'local': local, 'ema': ema})
    return rows


def precompute_pooled(lineages, view_key, tag_fn=None):
    out = {}
    for lin in lineages:
        ids, groups, rel_time = pool_program(lin, view_key)
        bundle = feature_bundle(ids, groups, rel_time)
        out[lin['lineage_id']] = (bundle, tag_fn(lin) if tag_fn else None)
    return out


# ---------------------------------------------------------------------------
# Generation des lots (train/val/test), reutilises par tous les essais
# ---------------------------------------------------------------------------

def build_pools(n_paired_train, n_paired_val, n_paired_test, n_extra_healthy,
                 eps_a, intensity_bcd, seeds):
    rng_train = random.Random(seeds['train'])
    rng_val = random.Random(seeds['val'])
    rng_test = random.Random(seeds['test'])
    train_lineages = [make_paired_lineage(rng_train, f'tr{i}', eps_a, intensity_bcd) for i in range(n_paired_train)]
    val_lineages = [make_paired_lineage(rng_val, f'va{i}', eps_a, intensity_bcd) for i in range(n_paired_val)]
    test_lineages = [make_paired_lineage(rng_test, f'te{i}', eps_a, intensity_bcd) for i in range(n_paired_test)]
    for lin in train_lineages + val_lineages + test_lineages:
        check_histogram_preserved(lin)
    print(f'[controle] histogramme des 13 groupes verifie identique (sain vs B/C/D) sur '
          f'{len(train_lineages)+len(val_lineages)+len(test_lineages)} lineages x {N_EXEC} executions.')

    rng_eht = random.Random(seeds['extra_healthy_train'])
    rng_ehv = random.Random(seeds['extra_healthy_val'])
    rng_eht2 = random.Random(seeds['extra_healthy_test'])
    n_std = n_extra_healthy//2
    n_skew = n_extra_healthy - n_std
    extra_train = ([make_healthy_extra_lineage(rng_eht, f'xtr_s{i}', 'standard') for i in range(n_std)]
                    + [make_healthy_extra_lineage(rng_eht, f'xtr_p{i}', 'plage_reduite') for i in range(n_skew)])
    extra_val = ([make_healthy_extra_lineage(rng_ehv, f'xva_s{i}', 'standard') for i in range(n_std)]
                 + [make_healthy_extra_lineage(rng_ehv, f'xva_p{i}', 'plage_reduite') for i in range(n_skew)])
    extra_test = ([make_healthy_extra_lineage(rng_eht2, f'xte_s{i}', 'standard') for i in range(n_std)]
                  + [make_healthy_extra_lineage(rng_eht2, f'xte_p{i}', 'plage_reduite') for i in range(n_skew)])

    cache = dict(
        train_rows_sain=precompute_train_rows(train_lineages, ['sain']),
        train_rows_by_fam={fam: precompute_train_rows(train_lineages, [fam]) for fam in FAMILIES},
        extra_train_rows=precompute_train_rows(extra_train, ['sain']),
        val_bundles=precompute_pooled(val_lineages, 'sain'),
        extra_val_bundles=precompute_pooled(extra_val, 'sain', tag_fn=lambda lin: lin['profile']),
        test_healthy_bundles=precompute_pooled(test_lineages, 'sain'),
        test_biased_bundles={fam: precompute_pooled(test_lineages, fam) for fam in FAMILIES},
        extra_test_bundles=precompute_pooled(extra_test, 'sain', tag_fn=lambda lin: lin['profile']),
    )

    return dict(train=train_lineages, val=val_lineages, test=test_lineages,
                extra_train=extra_train, extra_val=extra_val, extra_test=extra_test,
                cache=cache)


# ---------------------------------------------------------------------------
# Un essai complet (une composition de familles en entrainement)
# ---------------------------------------------------------------------------

METHODS = ['M0', 'M1', 'M2', 'M3', 'M4']


def run_trial(pools, included_families, lam, target_fpr):
    """Version rapide : reutilise le cache de caracteristiques precalcule par
    build_pools (cf. section precedente). Utilisee pour les 5 essais
    principaux (vu + 4 sans_X), qui ne different que par la composition de
    l'entrainement -- jamais par le calcul des caracteristiques elles-memes."""
    cache = pools['cache']
    train_rows = list(cache['train_rows_sain']) + list(cache['extra_train_rows'])
    for fam in included_families:
        train_rows += cache['train_rows_by_fam'][fam]

    models = fit_methods(train_rows, lam)

    def scored(bundles):
        return {pid: score_bundle(b, models) for pid, (b, tag) in bundles.items()}

    val_scores = {pid: (False, s) for pid, s in scored(cache['val_bundles']).items()}
    val_scores.update({pid: (False, s) for pid, s in scored(cache['extra_val_bundles']).items()})

    test_healthy = {f'{pid}__sain': (False, s) for pid, s in scored(cache['test_healthy_bundles']).items()}
    test_biased_by_family = {fam: {f'{pid}__{fam}': (True, s) for pid, s in scored(cache['test_biased_bundles'][fam]).items()}
                              for fam in FAMILIES}

    extra_test_scored = {pid: (tag, score_bundle(b, models)) for pid, (b, tag) in cache['extra_test_bundles'].items()}

    results = {}
    for fam in FAMILIES:
        results[fam] = {}
        for m in METHODS:
            vs = {pid: (b, s[m]) for pid, (b, s) in val_scores.items()}
            ts = {pid: (b, s[m]) for pid, (b, s) in list(test_healthy.items()) + list(test_biased_by_family[fam].items())}
            results[fam][m] = detection_at_fpr(vs, ts, target_fpr)

    fpr_by_profile = {}
    for prof in ('standard', 'plage_reduite'):
        for m in METHODS:
            vs = {pid: (b, s[m]) for pid, (b, s) in val_scores.items()}
            fair_val = sorted(s for b, s in vs.values() if not b)
            idx = min(len(fair_val)-1, max(0, int(round((1-target_fpr)*(len(fair_val)-1)))))
            thr = fair_val[idx]
            vals = [s[m] for pid, (p, s) in extra_test_scored.items() if p == prof]
            if vals:
                fpr_by_profile[(prof, m)] = sum(1 for v in vals if v > thr)/len(vals)

    return dict(models=models, val_scores=val_scores, test_healthy=test_healthy,
                test_biased_by_family=test_biased_by_family, results=results,
                fpr_by_profile=fpr_by_profile)


def run_trial_raw(pools, included_families, lam, target_fpr, scramble_ema=False, scramble_seed=0):
    """Version non mise en cache, qui recalcule les caracteristiques depuis
    les id/groupes bruts -- necessaire pour le controle de falsification
    puisqu'il modifie le calcul des caracteristiques elles-memes (association
    id<->evenement permutee avant le V de Cramer residuel), donc ne peut pas
    reutiliser le cache (qui suppose des caracteristiques non permutees)."""
    scramble_rng_factory = (lambda: random.Random(scramble_seed)) if scramble_ema else (lambda: None)

    train_rows = []
    for lin in pools['train']:
        view_keys = [('sain', 'sain')] + [(f, f) for f in included_families]
        train_rows += execution_rows(lin, view_keys, scramble_rng_factory())
    for lin in pools['extra_train']:
        train_rows += execution_rows(lin, [('sain', 'sain')], scramble_rng_factory())

    models = fit_methods(train_rows, lam)

    val_scores = {}
    for lin in pools['val']:
        ids, groups, rel_time = pool_program(lin, 'sain')
        val_scores[lin['lineage_id']] = (False, score_bundle(feature_bundle(ids, groups, rel_time, scramble_rng_factory()), models))
    for lin in pools['extra_val']:
        ids, groups, rel_time = pool_program(lin, 'sain')
        val_scores[lin['lineage_id']] = (False, score_bundle(feature_bundle(ids, groups, rel_time, scramble_rng_factory()), models))

    # Cles namespacees : les vues saine/biaisee d'un meme lineage partagent
    # le meme lineage_id, donc une cle brute entrerait en collision au
    # moment de fusionner les dicts sain+biaise pour detection_at_fpr.
    test_healthy = {}
    for lin in pools['test']:
        ids, groups, rel_time = pool_program(lin, 'sain')
        test_healthy[f"{lin['lineage_id']}__sain"] = (False, score_bundle(feature_bundle(ids, groups, rel_time, scramble_rng_factory()), models))
    test_healthy_profiles = {}
    for lin in pools['extra_test']:
        ids, groups, rel_time = pool_program(lin, 'sain')
        test_healthy_profiles[lin['lineage_id']] = (lin['profile'], score_bundle(feature_bundle(ids, groups, rel_time, scramble_rng_factory()), models))

    test_biased_by_family = {fam: {} for fam in FAMILIES}
    for lin in pools['test']:
        for fam in FAMILIES:
            ids, groups, rel_time = pool_program(lin, fam)
            test_biased_by_family[fam][f"{lin['lineage_id']}__{fam}"] = (True, score_bundle(feature_bundle(ids, groups, rel_time, scramble_rng_factory()), models))

    results = {}  # results[family][method] = (threshold, fpr_test, det, n_biased, rate, lo, hi)
    for fam in FAMILIES:
        results[fam] = {}
        for m in METHODS:
            vs = {pid: (b, s[m]) for pid, (b, s) in val_scores.items()}
            ts = {pid: (b, s[m]) for pid, (b, s) in list(test_healthy.items()) + list(test_biased_by_family[fam].items())}
            results[fam][m] = detection_at_fpr(vs, ts, target_fpr)

    fpr_by_profile = {}
    for prof in ('standard', 'plage_reduite'):
        for m in METHODS:
            vs = {pid: (b, s[m]) for pid, (b, s) in val_scores.items()}
            fair_val = sorted(s for b, s in vs.values() if not b)
            idx = min(len(fair_val)-1, max(0, int(round((1-target_fpr)*(len(fair_val)-1)))))
            thr = fair_val[idx]
            vals = [s[m] for pid, (p, s) in test_healthy_profiles.items() if p == prof]
            if vals:
                fpr = sum(1 for v in vals if v > thr)/len(vals)
                fpr_by_profile[(prof, m)] = fpr

    return dict(models=models, val_scores=val_scores, test_healthy=test_healthy,
                test_biased_by_family=test_biased_by_family, results=results,
                fpr_by_profile=fpr_by_profile)


# ---------------------------------------------------------------------------
# Bootstrap du contraste principal (M4-M2, familles C et D exclues)
# ---------------------------------------------------------------------------

def bootstrap_gap(val_scores, test_healthy, test_biased, method_a, method_b, target_fpr, n_boot, rng):
    """Rendu : moyenne, IC95 bas, IC95 haut de (detection(method_b)-detection(method_a)),
    en rechantillonnant les lineages sains de validation (seuil recalcule a
    chaque replication) ET les lineages biaises de test."""
    val_items = list(val_scores.items())
    bio_items = list(test_biased.items())
    gaps = []
    for _ in range(n_boot):
        bv = [val_items[rng.randrange(len(val_items))] for _ in range(len(val_items))]
        bt = [bio_items[rng.randrange(len(bio_items))] for _ in range(len(bio_items))]
        row = {}
        for m in (method_a, method_b):
            fair_val = sorted(s[m] for pid, (b, s) in bv)
            idx = min(len(fair_val)-1, max(0, int(round((1-target_fpr)*(len(fair_val)-1)))))
            thr = fair_val[idx]
            det = sum(1 for pid, (b, s) in bt if s[m] > thr)/len(bt)
            row[m] = det
        gaps.append(row[method_b]-row[method_a])
    gaps.sort()
    lo = gaps[int(0.025*n_boot)]
    hi = gaps[min(n_boot-1, int(0.975*n_boot))]
    return sum(gaps)/n_boot, lo, hi


# ---------------------------------------------------------------------------
# Cout de calcul (reprend la methode d'IA-01, phases separees)
# ---------------------------------------------------------------------------

def _time_repeats(fn, n_reps=5):
    fn()
    times = []
    for _ in range(n_reps):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter()-t0)
    times.sort()
    med = times[n_reps//2]
    return med, max(times)-min(times)


def measure_cost(n_ids=N_IDS):
    rng = random.Random(1)
    ids = gen_execution_ids(rng, n_ids, 'standard')
    a, b = make_affine(rng)
    groups = fair_groups(ids, a, b)
    rel_time = [i/n_ids for i in range(n_ids)]

    t_usual, _ = _time_repeats(lambda: usual_features(ids, groups))
    t_local, _ = _time_repeats(lambda: local_features(ids, groups, rel_time))
    t_ema, _ = _time_repeats(lambda: ema_features(ids, groups))

    tracemalloc.start()
    usual, local, ema = feature_bundle(ids, groups, rel_time)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return dict(t_usual=t_usual, t_local=t_local, t_ema=t_ema, peak_bytes=peak)


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def run_campaign(n_paired_train, n_paired_val, n_paired_test, n_extra_healthy,
                  eps_a, intensity_bcd, lam, target_fpr, n_boot, seeds, label):
    t0 = time.perf_counter()
    pools = build_pools(n_paired_train, n_paired_val, n_paired_test, n_extra_healthy, eps_a, intensity_bcd, seeds)
    print(f'[{label}] lineages : train={len(pools["train"])}+{len(pools["extra_train"])}xsain, '
          f'val={len(pools["val"])}+{len(pools["extra_val"])}xsain, test={len(pools["test"])}+{len(pools["extra_test"])}xsain '
          f'(eps_A={eps_a}, intensite_BCD={intensity_bcd})')

    print('\n--- Echanges B/C/D reellement obtenus (sur train+val+test, par execution) ---')
    all_paired = pools['train'] + pools['val'] + pools['test']
    for fam in ('B', 'C', 'D'):
        swaps = [ex['meta'][fam]['n_swap'] for lin in all_paired for ex in lin['executions']]
        attempts = [ex['meta'][fam]['n_attempts'] for lin in all_paired for ex in lin['executions']]
        tot_swap, tot_att = sum(swaps), sum(attempts)
        print(f'{fam};tentatives_totales={tot_att};echanges_reels={tot_swap};'
              f'taux={tot_swap/tot_att:.3f};min_echanges={min(swaps)};max_echanges={max(swaps)}')

    trials = {}
    trials['vu'] = run_trial(pools, FAMILIES, lam, target_fpr)
    for excl in FAMILIES:
        included = [f for f in FAMILIES if f != excl]
        trials[f'sans_{excl}'] = run_trial(pools, included, lam, target_fpr)

    # controle de falsification : seulement sur l'essai 'vu' et M4 (c'est la
    # seule methode qui utilise les residus EMA appris)
    falsification = run_trial_raw(pools, FAMILIES, lam, target_fpr, scramble_ema=True, scramble_seed=seeds['falsification'])

    print(f'\nessai;famille;methode;seuil;fpr_test_realise;detectes/biaises;taux_detection;IC95_bas;IC95_haut')
    for trial_name, tr in trials.items():
        for fam in FAMILIES:
            for m in METHODS:
                thr, fpr_t, det, n_b, rate, lo, hi = tr['results'][fam][m]
                print(f'{trial_name};{fam};{m};{thr:.4f};{fpr_t:.4f};{det}/{n_b};{rate:.4f};{lo:.4f};{hi:.4f}')

    print('\n--- Controle de falsification (M4, residus permutes, essai vu) ---')
    for fam in FAMILIES:
        thr, fpr_t, det, n_b, rate, lo, hi = falsification['results'][fam]['M4']
        rate_real = trials['vu']['results'][fam]['M4'][4]
        print(f'{fam};M4_vrai={rate_real:.4f};M4_permute={rate:.4f};IC95_permute=[{lo:.4f},{hi:.4f}]')

    print('\n--- Faux positifs par profil sain (val, meme seuil) ---')
    for (prof, m), fpr in trials['vu']['fpr_by_profile'].items():
        print(f'{prof};{m};{fpr:.4f}')

    rng_boot = random.Random(seeds['bootstrap'])
    gaps = {}
    print('\n--- Contraste principal (M4-M2), familles exclues C et D, intensite principale ---')
    for fam, trial_name in (('C', 'sans_C'), ('D', 'sans_D')):
        tr = trials[trial_name]
        mean_g, lo_g, hi_g = bootstrap_gap(tr['val_scores'], tr['test_healthy'], tr['test_biased_by_family'][fam],
                                            'M2', 'M4', target_fpr, n_boot, rng_boot)
        gaps[fam] = (mean_g, lo_g, hi_g)
        print(f'{fam} (essai {trial_name}) ; ecart_moyen={mean_g:+.4f} ; IC95=[{lo_g:+.4f},{hi_g:+.4f}]')
    contraste_principal = (gaps['C'][0]+gaps['D'][0])/2
    print(f'Moyenne (C,D) poids egaux : {contraste_principal:+.4f}')

    print('\n--- Verification de comparabilite (seuil preregistre : ecart a la cible <1.5pt, ecart M2/M4 <1pt) ---')
    comparable = True
    for fam, trial_name in (('C', 'sans_C'), ('D', 'sans_D')):
        fpr2 = trials[trial_name]['results'][fam]['M2'][1]
        fpr4 = trials[trial_name]['results'][fam]['M4'][1]
        off2, off4, diff = abs(fpr2-target_fpr), abs(fpr4-target_fpr), abs(fpr2-fpr4)
        ok = off2 < 0.015 and off4 < 0.015 and diff < 0.01
        comparable = comparable and ok
        print(f'{fam};fpr_M2={fpr2:.4f};fpr_M4={fpr4:.4f};ecart_cible_M2={off2:.4f};ecart_cible_M4={off4:.4f};ecart_M2_M4={diff:.4f};comparable={ok}')
    if not comparable:
        verdict = 'NON CONCLUANT (verification de comparabilite echouee : FPR hors tolerance preregistree)'
    elif contraste_principal > 0.05 and gaps['C'][1] > 0 and gaps['D'][1] > 0:
        verdict = 'CONCLUANT POSITIF (seuil +5pt atteint, bornes basses des IC95 au-dessus de zero)'
    else:
        verdict = 'CONCLUANT NEGATIF/NUL (comparable, mais seuil +5pt non atteint)'
    print(f'Verdict du contraste principal : {verdict}')

    cost = measure_cost()
    print(f'\n--- Cout (une execution, {N_IDS} evenements) ---')
    print(f"usuelles_s;{cost['t_usual']:.6f}")
    print(f"locales_s;{cost['t_local']:.6f}")
    print(f"ema_5primes_s;{cost['t_ema']:.6f}")
    print(f"surcout_local+ema_x;{(cost['t_local']+cost['t_ema'])/cost['t_usual']:.2f}")
    print(f"pic_memoire_octets;{cost['peak_bytes']}")

    print(f'\nDuree totale campagne "{label}" : {time.perf_counter()-t0:.1f}s')
    return dict(trials=trials, falsification=falsification, gaps=gaps,
                contraste_principal=contraste_principal, cost=cost)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--n-train', type=int, default=250, help='lineages pairees en entrainement')
    ap.add_argument('--n-val', type=int, default=250)
    ap.add_argument('--n-test', type=int, default=300)
    ap.add_argument('--n-extra-healthy', type=int, default=100, help='lineages SAINES supplementaires par lot (moitie profil standard, moitie plage reduite)')
    ap.add_argument('--eps-a', type=float, default=EPS_A['principal'])
    ap.add_argument('--intensity-bcd', type=float, default=SWAP_INTENSITY['principal'])
    ap.add_argument('--lam', type=float, default=1.0)
    ap.add_argument('--target-fpr', type=float, default=0.05)
    ap.add_argument('--n-boot', type=int, default=1000)
    ap.add_argument('--seed-suffix', type=str, default='', help="'2' pour utiliser le second jeu de graines (reproduction independante)")
    ap.add_argument('--label', type=str, default='confirmatoire')
    args = ap.parse_args()

    sfx = args.seed_suffix
    seeds = dict(SEEDS)
    if sfx:
        seeds = {k: SEEDS.get(k+sfx, v) for k, v in SEEDS.items() if not k.endswith(sfx)}
        seeds.update(train=SEEDS['train'+sfx], val=SEEDS['val'+sfx], test=SEEDS['test'+sfx],
                     extra_healthy_train=SEEDS['extra_healthy_train'+sfx],
                     extra_healthy_val=SEEDS['extra_healthy_val'+sfx],
                     extra_healthy_test=SEEDS['extra_healthy_test'+sfx])

    run_campaign(args.n_train, args.n_val, args.n_test, args.n_extra_healthy,
                 args.eps_a, args.intensity_bcd, args.lam, args.target_fpr, args.n_boot, seeds, args.label)
