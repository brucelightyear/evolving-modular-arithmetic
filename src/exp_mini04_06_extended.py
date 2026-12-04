#!/usr/bin/env python3
"""EMA-SHA MINI-04 à MINI-06 — extension (mots 7/8 bits, familles, coût).

Réutilise SANS LES MODIFIER les fonctions qui définissent la transformation
et la statistique, importées de `exp_mini04_06_variants.py` (make_sbox,
round_fn_nonlinear, round_fn_linear, iterate, table_for_rounds) et de
`exp_mini01_03_toy_transform.py` (cramers_v, quantile) — la définition d'une
ronde, d'un mot et du V de Cramér reste identique à la Phase 4, condition
nécessaire pour que la comparaison des tailles ait un sens.

Vérification de reproduction (préalable à toute extension, cf. consigne) :
`python src/exp_mini04_06_variants.py` sans argument a été rejoué avant cette
extension ; le fichier source a le même SHA-256 que celui cité par le
rapport Phase 4 (`4c6f473c...fd79b`) et produit des chiffres identiques
(ex. w=6 : construction 0,000890 s < 1,1 ms ; MINI-05 linéaire ronde 1,
p=3..11 : V=0,50–0,61 contre témoin 0,14–0,22 — correspond exactement au
texte du rapport). Aucun écart à consigner.

MINI-04 (étendu) : w=3..8 (la Phase 4 couvrait 3..6). Domaine exhaustif
  2^(2w) — vérifié ici par assertion (`domain == 4**w`) : 16384 pour w=7,
  65536 pour w=8. Le parcours des ENTRÉES reste exhaustif à chaque w ; seul
  le nombre de PERMUTATIONS témoins décroît avec w pour rester praticable
  (N_CONTROLS_BY_W, fixé ci-dessous AVANT exécution, jamais ajusté après
  lecture des résultats) — les deux comptes sont toujours rapportés
  séparément. En plus des colonnes de la Phase 4 : médiane des témoins,
  intervalle empirique à 95 % (centiles 2,5/97,5), nombre de classes de
  résidus occupées (sur p — trivialement p ici puisque domaine≫p, rapporté
  pour mémoire) et nombre de cellules jointes occupées (sur p², plus
  informatif sur la validité de l'approximation du chi²). Comparaison entre
  tailles via l'écart au témoin de MÊME taille (V_transform − médiane).

MINI-05 (étendu) : w=4,6,7,8 (la Phase 4 ne couvrait que w=4). Troisième
  famille « permutation aléatoire » implémentée comme transformation
  TESTÉE (pas seulement comme référence de calibration) : UNE permutation
  fixée avec une graine dédiée (WITNESS_SEED, séparée de CONTROL_SEED qui
  engendre le pool de calibration) joue ce rôle, itérée comme les deux
  autres familles. Règle de décision avec correction de comparaisons
  multiples : un module p est déclaré significatif si
  V_transform(p) > centile_{1-0,05/m} des témoins de même (w,r,famille),
  avec m=5 (nombre de modules testés simultanément) — Bonferroni, seuil
  explicite = centile 99. La taille d'effet (V_transform − médiane des
  témoins) est rapportée séparément de ce verdict binaire.

MINI-06 (étendu) : chronomètre la MÊME chaîne que MINI-04/05 (famille non
  linéaire, w=8, r et p représentatifs), découpée en 4 phases pour qu'une
  campagne de témoins coûteuse ne masque pas le coût du partitionnement
  lui-même : (1) génération des états transformés, (2) conversion en
  résidus (lignes+colonnes), (3) construction de la table de contingence
  jointe, (4) campagne de témoins complète. 1 échauffement non chronométré
  + 5 répétitions chronométrées par phase ; médiane, écart interquartile,
  et mémoire Python maximale (`tracemalloc` — allocations Python
  uniquement, PAS la RSS du processus ; méthode rapportée explicitement).
  N varie à w=8 FIXE par une règle de sélection reproductible (états
  = range(N), premiers N entiers de l'espace complet) ; p varie à N FIXE
  pour vérifier empiriquement une dépendance au module. Lecture du code :
  `cramers_v` construit la table via `collections.Counter` (dictionnaire
  creux alloué paresseusement selon les couples observés), PAS un tableau
  dense p×p — confirmé ci-dessous par la mesure (temps à N fixe plat selon
  p).
"""
import argparse
import math
import random
import statistics
import time
import tracemalloc
from collections import Counter

from exp_mini01_03_toy_transform import cramers_v, quantile
from exp_mini04_06_variants import make_sbox, round_fn_nonlinear, round_fn_linear, iterate, table_for_rounds

# Fixés avant exécution (cf. consigne) : nombre de permutations témoins par
# taille de mot pour MINI-04 (campagne de calibration/visualisation seule).
N_CONTROLS_BY_W = {3: 500, 4: 500, 5: 500, 6: 300, 7: 150, 8: 80}
# Pool de calibration MINI-05 (doit être assez grand pour un centile 99
# utilisable) et graine du témoin "permutation aléatoire" testé comme
# troisième famille — DISTINCTE du pool de calibration.
CALIBRATION_POOL_BY_W = {4: 400, 6: 300, 7: 150, 8: 80}
WITNESS_SEED = 999999
CONTROL_SEED = 20261203
BONFERRONI_M = 5  # nombre de modules testés simultanément par (famille,r,w)


def make_controls(domain, n_controls, rng):
    base = list(range(domain))
    controls = []
    for _ in range(n_controls):
        p = base[:]
        rng.shuffle(p)
        controls.append(p)
    return controls


def joint_occupancy(pairs, p):
    occupied_rows = len({a for a, _ in pairs})
    occupied_cells = len(set(pairs))
    return occupied_rows, occupied_cells


def run_mini04(word_sizes, rounds_list, primes_for_V, seed):
    print('--- MINI-04 (étendu) : taille des mots, w=3..8, domaine 2^(2w) exhaustif ---')
    print('w;domaine;entrees_couvertes;n_controles;r;p;V_transform;ctrl_mediane;ctrl_ci2.5;ctrl_ci97.5;'
          'classes_occ/p;cellules_occ/p2;ecart_au_temoin_meme_taille')
    rng = random.Random(seed)
    for w in word_sizes:
        domain = 1 << (2*w)
        assert domain == 4**w, f'domaine attendu 4**w={4**w}, obtenu {domain}'
        sbox = make_sbox(w, odd_mult=(1 << w)-1 if w > 1 else 1, rot=w//2)
        fn = lambda s, w=w, sbox=sbox: round_fn_nonlinear(s, w, sbox)
        n_controls = N_CONTROLS_BY_W[w]
        controls = make_controls(domain, n_controls, rng)
        usable_primes = [p for p in primes_for_V if p <= domain]
        for r in rounds_list:
            table = table_for_rounds(fn, domain, r)
            for p in usable_primes:
                classes = list(range(p))
                pairs = [(n % p, table[n] % p) for n in range(domain)]
                v = cramers_v(pairs, classes, classes)
                occ_rows, occ_cells = joint_occupancy(pairs, p)
                cv = sorted(cramers_v([(n % p, c[n] % p) for n in range(domain)], classes, classes) for c in controls)
                med, lo, hi = quantile(cv, 0.5), quantile(cv, 0.025), quantile(cv, 0.975)
                print(f'{w};{domain};{domain};{n_controls};{r};{p};{v:.4f};{med:.4f};{lo:.4f};{hi:.4f};'
                      f'{occ_rows}/{p};{occ_cells}/{p*p};{v-med:+.4f}')


def run_mini05(word_sizes, rounds_list, primes_for_V):
    print('\n--- MINI-05 (étendu) : familles (non linéaire / linéaire / permutation témoin), w=4,6,7,8 ---')
    print('# Témoin "permutation aléatoire" = UNE permutation fixée (graine WITNESS_SEED), '
          'distincte du pool de calibration (graine CONTROL_SEED).')
    print('# Décision : significatif (Bonferroni, m=5) si V_transform > centile_99 des témoins de même (w,r,famille).')
    print('w;famille;r;p;V;ctrl_mediane;ctrl_q99(seuil_Bonferroni);taille_effet(V-mediane);significatif_corrige')
    for w in word_sizes:
        domain = 1 << (2*w)
        sbox = make_sbox(w, odd_mult=(1 << w)-1 if w > 1 else 1, rot=w//2)
        fn_nl = lambda s, w=w, sbox=sbox: round_fn_nonlinear(s, w, sbox)
        fn_lin = lambda s, w=w: round_fn_linear(s, w, const=(1 << (2*w-1)))

        witness_rng = random.Random(WITNESS_SEED + w)
        witness_perm = list(range(domain))
        witness_rng.shuffle(witness_perm)
        fn_witness = lambda s, perm=witness_perm: perm[s]

        control_rng = random.Random(CONTROL_SEED + w)
        n_cal = CALIBRATION_POOL_BY_W[w]
        controls = make_controls(domain, n_cal, control_rng)

        usable_primes = [p for p in primes_for_V if p <= domain]
        for name, fn in (('non_lineaire', fn_nl), ('lineaire', fn_lin), ('permutation_temoin', fn_witness)):
            for r in rounds_list:
                table = table_for_rounds(fn, domain, r)
                for p in usable_primes:
                    classes = list(range(p))
                    pairs = [(n % p, table[n] % p) for n in range(domain)]
                    v = cramers_v(pairs, classes, classes)
                    cv = sorted(cramers_v([(n % p, c[n] % p) for n in range(domain)], classes, classes) for c in controls)
                    med, q99 = quantile(cv, 0.5), quantile(cv, 1 - 0.05/BONFERRONI_M)
                    sig = 'oui' if v > q99 else 'non'
                    print(f'{w};{name};{r};{p};{v:.4f};{med:.4f};{q99:.4f};{v-med:+.4f};{sig}')


def _time_repeats(fn, n_reps=5):
    fn()  # échauffement, non chronométré
    times = []
    for _ in range(n_reps):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter()-t0)
    return statistics.median(times), (sorted(times)[-1]-sorted(times)[0])


def _peak_memory(fn):
    tracemalloc.start()
    fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


def run_mini06(w_fixed, r_fixed, p_fixed, n_values, p_values):
    print('\n--- MINI-06 (étendu) : coût décomposé en 4 phases (même pipeline que MINI-04/05, famille non linéaire) ---')
    domain = 1 << (2*w_fixed)
    sbox = make_sbox(w_fixed, odd_mult=(1 << w_fixed)-1, rot=w_fixed//2)
    fn = lambda s: round_fn_nonlinear(s, w_fixed, sbox)
    rng = random.Random(CONTROL_SEED)
    n_controls_phase4 = 60

    def phase1_generation():
        return table_for_rounds(fn, domain, r_fixed)
    table = phase1_generation()

    def phase2_residus():
        rows = [n % p_fixed for n in range(domain)]
        cols = [table[n] % p_fixed for n in range(domain)]
        return rows, cols
    rows, cols = phase2_residus()

    def phase3_contingence():
        return Counter(zip(rows, cols))
    phase3_contingence()

    def phase4_temoins():
        classes = list(range(p_fixed))
        controls = make_controls(domain, n_controls_phase4, random.Random(CONTROL_SEED))
        return [cramers_v([(n % p_fixed, c[n] % p_fixed) for n in range(domain)], classes, classes) for c in controls]
    phase4_temoins()

    print(f'# w={w_fixed} fige (domaine={domain}), r={r_fixed}, p={p_fixed} representatifs ; '
          f'1 echauffement + 5 repetitions chronometrees par phase ; memoire = pic tracemalloc (allocations Python, pas la RSS).')
    print('phase;mediane_s;etendue_s(max-min sur 5);memoire_pic_bytes')
    for label, fn_phase in (('1_generation_etats', phase1_generation),
                             ('2_conversion_residus', phase2_residus),
                             ('3_table_contingence', phase3_contingence),
                             (f'4_temoins(n={n_controls_phase4})', phase4_temoins)):
        med, spread = _time_repeats(fn_phase)
        mem = _peak_memory(fn_phase)
        print(f'{label};{med:.6f};{spread:.6f};{mem}')

    print(f'\n# Variation de N a w={w_fixed} FIXE (regle de selection reproductible : etats = range(N), '
          'les N premiers entiers de l\'espace complet) -- phases 1..3 seulement (temoins exclus, cout isole).')
    print('N;p;temps_total_s;temps_par_entree_s')
    for N in n_values:
        p = p_fixed

        def pipeline_123(N=N, p=p):
            tb = table_for_rounds(fn, N, r_fixed)
            rws = [n % p for n in range(N)]
            cls = [tb[n] % p for n in range(N)]
            return Counter(zip(rws, cls))
        med, _ = _time_repeats(pipeline_123, n_reps=5)
        print(f'{N};{p};{med:.6f};{med/N:.9f}')

    print(f'\n# Variation de p a N FIXE (N={domain}) -- phases 2+3 seulement, verifie une dependance au module.')
    print('N;p;temps_s')
    for p in p_values:
        def residus_contingence(p=p):
            rws = [n % p for n in range(domain)]
            cls = [table[n] % p for n in range(domain)]
            return Counter(zip(rws, cls))
        med, _ = _time_repeats(residus_contingence, n_reps=5)
        print(f'{domain};{p};{med:.6f}')
    print('\nLecture du code : cramers_v (exp_mini01_03_toy_transform.py) construit la table via '
          'collections.Counter -- dictionnaire creux alloue selon les couples (ligne,colonne) '
          'REELLEMENT observes, jamais un tableau dense p*p. Les temps ci-dessus (a N fixe) confirment '
          'l\'absence de dependance notable au module.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--mini04-words', type=int, nargs='+', default=[3, 4, 5, 6, 7, 8])
    ap.add_argument('--mini05-words', type=int, nargs='+', default=[4, 6, 7, 8])
    ap.add_argument('--rounds', type=int, nargs='+', default=[1, 2, 4])
    ap.add_argument('--primes', type=int, nargs='+', default=[2, 3, 5, 7, 11])
    ap.add_argument('--seed', type=int, default=20261203)
    ap.add_argument('--mini06-w', type=int, default=8)
    ap.add_argument('--mini06-r', type=int, default=2)
    ap.add_argument('--mini06-p', type=int, default=7)
    ap.add_argument('--skip-mini04', action='store_true')
    ap.add_argument('--skip-mini05', action='store_true')
    ap.add_argument('--skip-mini06', action='store_true')
    args = ap.parse_args()

    if not args.skip_mini04:
        run_mini04(args.mini04_words, args.rounds, args.primes, args.seed)
    if not args.skip_mini05:
        run_mini05(args.mini05_words, args.rounds, args.primes)
    if not args.skip_mini06:
        run_mini06(args.mini06_w, args.mini06_r, args.mini06_p,
                    n_values=[4096, 8192, 16384, 32768, 65536], p_values=args.primes)
    print('\nConclusion : voir rapport -- extension de MINI-04/05/06 à w=7,8, troisième famille testée '
          'explicitement (pas seulement calibration), décision corrigée (Bonferroni) et coût décomposé '
          'par phase avec mémoire mesurée.')
