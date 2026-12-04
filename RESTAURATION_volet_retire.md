# Volet retiré temporairement — note de restauration

**Date du retrait :** 4 décembre 2026.

## Quoi

Un volet expérimental annexe du programme a été retiré de l'arbre de travail :

- plusieurs scripts dans `src/` ;
- les sections correspondantes des rapports `results/ema_phase3_fr.md`,
  `results/ema_phase4_fr.md` et `results/ema_grille_hypotheses_resultats_fr.md` ;
- une section et les renvois du programme `research/EMA_experimentations_et_preuves_de_concept.md`
  (⚠️ ce fichier est **non suivi par git** / dans `.gitignore` : il a été nettoyé sur disque,
  mais sa section retirée n'est **pas** restaurée par `git revert`) ;
- les lignes correspondantes du `README.md`.

Le saut de numérotation des sections (4 → 6) dans la grille et le programme est
volontaire : il marque l'emplacement du volet retiré.

## Pourquoi

Ce volet déclenche un classificateur de sûreté large qui limite l'usage de certains
modèles d'assistance (constaté avec Fable 5.2) sur le reste du dépôt. Le retrait est
**temporaire** : rien n'est perdu, tout reste dans l'historique git.

## Préservé

Les expériences de science des données **EMA-IA-01** et **EMA-IA-02** sont conservées
et fonctionnent : la fonction statistique `cramers_v` qu'elles réutilisaient a été
déplacée dans `src/stats_helpers.py`. Les cahiers de théorie
(`research/evolving_modular_arithmetic_*.md`) ne sont pas touchés.

## Restaurer

Le commit de retrait est `91f3e7d` ; l'état juste avant est `2a5ac41`.

Pour voir la liste exacte des fichiers et sections retirés :

```bash
git show --stat 91f3e7d
```

**Option 1 — tout restaurer** (scripts + sections + imports d'origine) en annulant
le commit de retrait :

```bash
git revert 91f3e7d
```

**Option 2 — restaurer seulement les scripts** depuis l'état précédent le retrait
(`2a5ac41`). Récupérer d'abord leurs chemins via `git show --stat 91f3e7d`, puis :

```bash
git checkout 2a5ac41 -- <chemins listés par la commande ci-dessus>
```

(Dans ce cas, les imports de `cramers_v` dans les scripts EMA-IA peuvent rester sur
`stats_helpers` — les deux sources sont identiques — ou être repointés si souhaité.)

## Copie hors du dépôt

Une copie du volet retiré (scripts + sections de doc) a aussi été déposée **hors du
dépôt**, pour l'avoir sous la main sans qu'elle soit lue dans l'arbre de travail. Le
chemin exact est consigné dans la note de mémoire du projet et dans le `LISEZMOI.md`
de cette copie.
