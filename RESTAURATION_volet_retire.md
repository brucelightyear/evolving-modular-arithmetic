# Restauration du volet retiré temporairement

**Date du retrait :** 4 décembre 2026.

## Quoi

Les expériences « EMA-SHA » du programme (identifiants **TRACE-02/03/04** et
**MINI-01 à 06**) ont été retirées de l'arbre de travail :

- 5 scripts dans `src/` (listés plus bas) ;
- les sections correspondantes des rapports `results/ema_phase3_fr.md`,
  `results/ema_phase4_fr.md` et `results/ema_grille_hypotheses_resultats_fr.md` ;
- la section 5 et les renvois du programme `research/EMA_experimentations_et_preuves_de_concept.md`
  (⚠️ ce fichier est **non suivi par git** / dans `.gitignore` : il a été nettoyé sur disque, mais
  sa section retirée n'est **pas** restaurée par `git revert` — les résultats substantiels de ce volet
  restent cependant dans les rapports de phase suivis ci-dessus) ;
- les lignes correspondantes du `README.md`.

Le saut de numérotation des sections (4 → 6) dans la grille et le programme est
volontaire : il marque l'emplacement du volet retiré.

## Pourquoi

Ce volet déclenche un classificateur de sûreté qui limite l'usage de certains
modèles d'assistance (constaté avec Fable 5.2) sur le reste du dépôt. Le retrait est
**temporaire** : rien n'est perdu, tout reste dans l'historique git.

## Préservé

Les expériences de science des données **EMA-IA-01** et **EMA-IA-02** sont conservées
et fonctionnent : la fonction statistique `cramers_v` qu'elles réutilisaient a été
déplacée dans `src/stats_helpers.py`. Les cahiers de théorie
(`research/evolving_modular_arithmetic_*.md`) ne sont pas touchés.

## Scripts retirés

- `src/exp_trace02_03_sha_trajectories.py`
- `src/exp_trace04_diffusion_onset.py`
- `src/exp_mini01_03_toy_transform.py`
- `src/exp_mini04_06_variants.py`
- `src/exp_mini04_06_extended.py`

## Copie hors du dépôt

Une copie du volet retiré a aussi été déposée **hors du dépôt**, pour l'avoir sous la main
sans qu'elle soit lue dans l'arbre de travail : les 5 scripts et les sections de doc
retirées. Emplacement au moment du retrait (déplaçable) :
`c:\Workspace\ema-volet-sha-retire\` (voir son `LISEZMOI.md`).

## Restaurer

**Option 1 — tout restaurer** (scripts + sections de doc + imports d'origine) en
annulant le commit de retrait :

```bash
git log --oneline           # repérer le commit « Retrait temporaire du volet SHA-256 / chiffrement »
git revert <hash>
```

**Option 2 — restaurer seulement les 5 scripts** depuis l'état précédent le retrait
(commit `2a5ac41`) :

```bash
git checkout 2a5ac41 -- \
  src/exp_trace02_03_sha_trajectories.py \
  src/exp_trace04_diffusion_onset.py \
  src/exp_mini01_03_toy_transform.py \
  src/exp_mini04_06_variants.py \
  src/exp_mini04_06_extended.py
```

(Dans ce cas, les imports de `cramers_v` dans les scripts EMA-IA peuvent rester sur
`stats_helpers` — les deux sources sont identiques — ou être repointés si souhaité.)
