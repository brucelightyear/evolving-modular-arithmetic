# Evolving Modular Arithmetic — Rethinking the Representation of Integers

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL%20v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

**[English](#english)** · **[Français](#français)**

---

## English

### Overview

An exploratory research project that studies the distribution of prime numbers by reversing the usual perspective: instead of looking at the primes directly, it first studies the composite numbers and then the gaps that their structures leave unoccupied.

Integers are organized in a modular framework whose dimensions evolve over time. Each prime defines a cyclic dimension. Its multiples occupy the positions where that coordinate is zero. A new dimension appears at the first position greater than 1 that no existing dimension occupies, so the framework builds itself recursively. The approach covers:

- a reformulation of the sieve of Eratosthenes and the Chinese remainder theorem;
- an exact counting formula and a modular correction term;
- a covariance law for division remainders and a closed-form variance over a full primorial period;
- an interpretation of primes as scaling operators, linked to the zeta function through the Mellin transform;
- two research directions related to the Riemann hypothesis: modular counting errors, and cancellation of Möbius function signatures.

> **Status:** working document, version 1.0 (November 27, 2026), not peer-reviewed. It does **not** claim a proof of the Riemann hypothesis, and it does not claim priority for the classical results it discusses. The Python prototype checks identities over finite domains only. Those checks do not prove any asymptotic bound.

### What the experimental program found

Beyond the notebook, a pre-registered program of 40 experiments (C, R, F, MINI, TRACE, ALG, LAB, REV, and two data-science experiments) was run and logged in the phase reports and in the [results grid](results/ema_grille_hypotheses_resultats_en.md). Its honest bottom line:

- **No new number-theory result.** Every identity that could be proved (reflection, recurrence, Ramanujan spectrum, the counting-error reduction, the polynomial CRT) is an exact **reformulation of a classical fact**, proved carefully here but not new (see the REV review).
- **What EMA is useful for:** systematic finite-domain verification with independent controls; a single "residues + covariance" framing that unifies several classical facts; a teaching tool (the C06 demonstrator); and a *circumscribed* data-science proof of concept — EMA-IA-01 shows residue measures can improve anomaly detection **when the anomaly carries genuine modular structure**, and EMA-IA-02 then maps the limit: the gain does not transfer once the baseline is fair and the defect has no residual structure.
- **What it does not do:** it makes no progress on the Riemann hypothesis (not its goal), gives no advantage over classical methods for factorization, and its residue measures add nothing when no modular structure is present.

The value of the work is this systematic, honest verification — exhaustive where possible, explicit about its limits — not a new theorem.

### Repository contents

| Path | Description |
| --- | --- |
| [`research/evolving_modular_arithmetic_en.md`](research/evolving_modular_arithmetic_en.md) | Full research notebook (English) |
| [`research/evolving_modular_arithmetic_fr.md`](research/evolving_modular_arithmetic_fr.md) | Full research notebook (French, original version) |
| [`src/modular_research.py`](src/modular_research.py) | Python prototype: exact verification of the identities (CPU) and a Möbius exploration (CPU or GPU via optional CuPy) |
| [`src/`](src/) | `exp_*.py`: the experiments from the program — number theory (C01–C06, R01–R07), the Mellin identity (R03b) and the Nyman–Beurling/Báez-Duarte study (R05), factorization (F01–F05), a reconstructed toy substitution–permutation model and its SHA-256 trajectory study (MINI-01–06, TRACE-02/03/04), and the two **data-science** experiments EMA-IA-01/02 (do EMA residue measures help anomaly detection, and does the gain transfer?); shared statistics in `src/stats_helpers.py`. One file per experiment, each documented with its SHA-256 in the phase report that covers it |
| [`src/lab.py`](src/lab.py) | Reproducible lab harness (section 6, "LAB"): one command replays a proven positive result, a counterexample search against R01's local bound, a CPU reference, and a GPU performance trial — exports versions/parameters/outputs to `results/lab_run.json`. Run: `python src/lab.py` |
| [`hypothesis/ema_research_hypotheses_en.md`](hypothesis/ema_research_hypotheses_en.md) | Research hypotheses H1–H4: statements, verification protocols, validation/refutation criteria and current status (English) |
| [`hypothesis/ema_research_hypotheses_fr.md`](hypothesis/ema_research_hypotheses_fr.md) | Research hypotheses H1–H4 (French) |
| [`results/ema_validation_results_en.md`](results/ema_validation_results_en.md) | Validation report (November 28, 2026): 2,381 computational checks, all passed, plus Möbius scan up to 10⁶ (English) |
| [`results/ema_phase1_en.md`](results/ema_phase1_en.md) | Phase 1 report (December 3, 2026): reflection identity, prime generation, local covariance (English) |
| [`results/ema_phase2_en.md`](results/ema_phase2_en.md) | Phase 2 report: extended local covariance, recursion identity between consecutive dimensions (English) |
| [`results/ema_phase3_en.md`](results/ema_phase3_en.md) | Phase 3 report: representations, recursion cost, complement signature, pedagogical demonstrator, factorization, toy SPN diffusion (English) |
| [`results/ema_phase4_en.md`](results/ema_phase4_en.md) | Phase 4 report: Nicolas's margin, Möbius truncation, SHA-256 trajectories, toy-model variants, Ramanujan spectrum, prime-counting bias, Nyman–Beurling/Báez-Duarte, algebraic generalization, literature cross-reference, and the reproducible lab harness (English) |
| [`results/lab_run.json`](results/lab_run.json) | Latest `src/lab.py` run: environment, parameters, raw outputs, SHA-256 of outputs, CPU/GPU timings |
| [`results/ema_grille_hypotheses_resultats_en.md`](results/ema_grille_hypotheses_resultats_en.md) | Grid of all 40 hypotheses/experiments (C01–C06, R01–R07, F01–F08, MINI-01–06, TRACE-02–04, LEAN/ALG/LAB/REV), one row each: question, result, status, source report (English) |
| [`CITATION.cff`](CITATION.cff) | Citation metadata |
| [`LICENSE`](LICENSE) | GNU AGPL-3.0 license text |

The two notebooks have the same content and the same 18-section structure. Mathematical notation uses LaTeX (`$…$`), which GitHub renders.

### Running the prototype

You need Python 3.10 or later. The prototype uses only the standard library, so there is nothing to install for `verify`.

```bash
# Exact verification of the modular identities over complete primorial periods (k = 1..8, default 7)
python src/modular_research.py verify --k 7

# Sieve, Möbius signatures and the cumulative sum M(x) up to a limit
python src/modular_research.py scan --limit 1000000 --epsilon 0.05
```

Output is semicolon-separated, so you can import it into a spreadsheet or a notebook. The program's messages are in French. Section 11 of the notebooks explains the results and reproduces them in tables. The full output of a reference run (Python 3.13.5), with the scorecard and the SHA-256 of the script, is in [`results/ema_validation_results_en.md`](results/ema_validation_results_en.md).

Note: `verify --k 8` runs through 9,699,690 integers and can take a long time. `verify` uses exact arbitrary-precision arithmetic (`Fraction`), so it stays on CPU.

#### Optional GPU acceleration for `scan`

`scan` (sieve, Möbius signatures, M(x)) is embarrassingly parallel and can run on an NVIDIA GPU via [CuPy](https://cupy.dev/), using one fused CUDA kernel per block of integers instead of per-element Python loops. On an RTX 5070 Ti this is roughly 30–40× faster than the pure-Python path at a limit of 10⁸, which is what makes limits of 10⁹–10¹⁰+ practical to explore.

```bash
pip install cupy-cuda12x   # pick the wheel matching your CUDA toolkit; see https://docs.cupy.dev/en/stable/install.html

python src/modular_research.py scan --limit 1000000000 --backend auto   # default: GPU if CuPy/CUDA is available, else CPU
python src/modular_research.py scan --limit 1000000000 --backend gpu    # force GPU, error out if unavailable
python src/modular_research.py scan --limit 1000000000 --backend cpu    # force the pure-Python path
```

`--gpu-block` (default 2²⁴ integers) controls the GPU block size; lower it if you run out of GPU memory at very large limits. The GPU path produces byte-identical integer columns and 9-decimal-identical float columns compared to the CPU path — it is not an approximation, just a faster computation of the same exact identities. CuPy is entirely optional: without it, `--backend auto` (the default) transparently falls back to CPU.

### License and attribution

This repository and all of its contents are licensed under the [GNU Affero General Public License v3.0 (AGPL-3.0)](https://www.gnu.org/licenses/agpl-3.0). See [`LICENSE`](LICENSE).

The AGPL-3.0 is a strong copyleft license. If you reuse, modify or distribute any part of this repository — including running a modified version as a network service — you must:

1. **Release your source code** under the same AGPL-3.0 license, modifications included, and make it available to every user who interacts with the work (including over a network).
2. **Preserve the copyright and license notices**, and state the changes you made.
3. **Give appropriate credit:** mention **Francis Couture** and link to this repository (<https://github.com/brucelightyear/evolving-modular-arithmetic>).

On GitHub, the **"Cite this repository"** button produces a citation from [`CITATION.cff`](CITATION.cff):

> Couture, F. (2026). *Evolving Modular Arithmetic* (Version 1.0.0). <https://github.com/brucelightyear/evolving-modular-arithmetic>

---

## Français

### Présentation

Projet de recherche exploratoire sur la distribution des nombres premiers, qui renverse la perspective habituelle : plutôt que d'étudier directement les nombres premiers, on étudie d'abord les nombres composés, puis les espaces que leurs structures laissent inoccupés.

Les entiers sont organisés dans un référentiel modulaire dont les dimensions évoluent. Chaque nombre premier définit une dimension cyclique. Ses multiples occupent les positions où cette coordonnée est nulle. Une nouvelle dimension apparaît à la première position supérieure à 1 qu'aucune dimension existante n'occupe : le référentiel se construit donc récursivement. L'approche couvre :

- une reformulation du crible d'Ératosthène et du théorème chinois des restes ;
- une formule de comptage exacte et un terme correctif modulaire ;
- une loi de covariance des restes de division et une variance exacte sur une période primorielle complète ;
- une interprétation des nombres premiers comme opérateurs de changement d'échelle, reliée à la fonction zêta par la transformation de Mellin ;
- deux pistes de recherche liées à l'hypothèse de Riemann : les erreurs de comptage modulaire et la compensation des signatures de la fonction de Möbius.

> **Statut :** document de travail, version 1.0 (27 novembre 2026), non évalué par les pairs. Il ne présente **pas** de preuve de l'hypothèse de Riemann et ne revendique pas l'antériorité des résultats classiques qu'il expose. Le prototype Python vérifie des identités sur des domaines finis seulement. Ces vérifications ne prouvent aucune borne asymptotique.

### Ce que le programme d'expérimentation a établi

Au-delà du cahier, un programme pré-enregistré de 40 expériences (C, R, F, MINI, TRACE, ALG, LAB, REV et deux expériences de science des données) a été mené et consigné dans les rapports de phase et dans la [grille des résultats](results/ema_grille_hypotheses_resultats_fr.md). Son bilan honnête :

- **Aucun résultat nouveau en théorie des nombres.** Chaque identité démontrable (réflexion, récurrence, spectre de Ramanujan, réduction de l'erreur de comptage, CRT polynomial) est une **reformulation exacte d'un fait classique**, démontrée ici avec soin mais non nouvelle (voir la revue REV).
- **Ce à quoi EMA est utile :** la vérification systématique sur domaine fini avec contrôles indépendants ; un cadre unique « résidus + covariance » qui unifie plusieurs faits classiques ; un outil pédagogique (le démonstrateur C06) ; et une preuve de concept *circonscrite* en science des données — EMA-IA-01 montre que les mesures de résidus peuvent améliorer la détection d'anomalie **quand l'anomalie porte une vraie structure modulaire**, et EMA-IA-02 en cartographie ensuite la limite : le gain ne se transfère pas dès que la base de comparaison est juste et que le défaut n'a aucune structure résiduelle.
- **Ce qu'il ne fait pas :** aucune avancée sur l'hypothèse de Riemann (ce n'est pas son objectif), aucun avantage sur les méthodes classiques de factorisation, et ses mesures de résidus n'apportent rien en l'absence de structure modulaire.

La valeur du travail réside dans cette vérification systématique et honnête — exhaustive quand c'est possible, explicite sur ses limites — et non dans un théorème nouveau.

### Contenu du dépôt

| Chemin | Description |
| --- | --- |
| [`research/evolving_modular_arithmetic_fr.md`](research/evolving_modular_arithmetic_fr.md) | Cahier de recherche complet (français, version originale) |
| [`research/evolving_modular_arithmetic_en.md`](research/evolving_modular_arithmetic_en.md) | Cahier de recherche complet (anglais) |
| [`src/modular_research.py`](src/modular_research.py) | Prototype Python : vérification exacte des identités (CPU) et exploration de Möbius (CPU ou GPU via CuPy optionnel) |
| [`src/`](src/) | `exp_*.py` : les expériences du programme — théorie des nombres (C01–C06, R01–R07), l'identité de Mellin (R03b) et l'étude Nyman–Beurling/Báez-Duarte (R05), factorisation (F01–F05), un modèle de substitution–permutation miniature reconstruit et son étude de trajectoires SHA-256 (MINI-01–06, TRACE-02/03/04), et les deux expériences de **science des données** EMA-IA-01/02 (les mesures de résidus EMA aident-elles la détection d'anomalie, et le gain se transfère-t-il ?) ; statistiques partagées dans `src/stats_helpers.py`. Un fichier par expérience, chacun documenté avec son SHA-256 dans le rapport de phase correspondant |
| [`src/lab.py`](src/lab.py) | Laboratoire reproductible (section 6, « LAB ») : une commande rejoue un résultat positif démontré, une recherche de contre-exemple sur la borne locale de R01, une référence CPU, puis un essai de performance GPU — export des versions/paramètres/sorties dans `results/lab_run.json`. Lancer : `python src/lab.py` |
| [`hypothesis/ema_research_hypotheses_fr.md`](hypothesis/ema_research_hypotheses_fr.md) | Hypothèses de recherche H1 à H4 : énoncés, protocoles de vérification, critères de validation ou de réfutation et statut actuel (français) |
| [`hypothesis/ema_research_hypotheses_en.md`](hypothesis/ema_research_hypotheses_en.md) | Hypothèses de recherche H1 à H4 (anglais) |
| [`results/ema_validation_results_fr.md`](results/ema_validation_results_fr.md) | Rapport de validation (28 novembre 2026) : 2 381 vérifications calculatoires, toutes réussies, et exploration de Möbius jusqu'à 10⁶ (français) |
| [`results/ema_phase1_fr.md`](results/ema_phase1_fr.md) | Rapport phase 1 (3 décembre 2026) : identité de réflexion, génération des premiers, covariance locale (français) |
| [`results/ema_phase2_fr.md`](results/ema_phase2_fr.md) | Rapport phase 2 : covariance locale étendue, identité de récurrence entre dimensions consécutives (français) |
| [`results/ema_phase3_fr.md`](results/ema_phase3_fr.md) | Rapport phase 3 : représentations, coût de récursion, signature du complément, démonstrateur pédagogique, factorisation, diffusion du modèle SPN miniature (français) |
| [`results/ema_phase4_fr.md`](results/ema_phase4_fr.md) | Rapport phase 4 : marge de Nicolas, troncature de Möbius, trajectoires SHA-256, variantes du modèle miniature, spectre de Ramanujan, biais de comptage, Nyman–Beurling/Báez-Duarte, généralisation algébrique, revue de littérature, et le laboratoire reproductible (français) |
| [`results/lab_run.json`](results/lab_run.json) | Dernière exécution de `src/lab.py` : environnement, paramètres, sorties brutes, SHA-256 des sorties, durées CPU/GPU |
| [`results/ema_grille_hypotheses_resultats_fr.md`](results/ema_grille_hypotheses_resultats_fr.md) | Grille des 40 hypothèses/expériences (C01–C06, R01–R07, F01–F08, MINI-01–06, TRACE-02–04, LEAN/ALG/LAB/REV), une ligne chacune : question, résultat, statut, rapport source (français) |
| [`CITATION.cff`](CITATION.cff) | Métadonnées de citation |
| [`LICENSE`](LICENSE) | Texte de la licence GNU AGPL-3.0 |

Les deux cahiers ont le même contenu et la même structure en 18 sections. La notation mathématique utilise LaTeX (`$…$`), que GitHub affiche correctement.

### Exécuter le prototype

Il faut Python 3.10 ou une version ultérieure. Le prototype n'utilise que la bibliothèque standard : il n'y a rien à installer pour `verify`.

```bash
# Vérification exacte des identités modulaires sur des périodes primorielles complètes (k = 1..8, 7 par défaut)
python src/modular_research.py verify --k 7

# Crible, signatures de Möbius et somme cumulée M(x) jusqu'à une limite
python src/modular_research.py scan --limit 1000000 --epsilon 0.05
```

Les résultats sont séparés par des points-virgules et s'importent facilement dans un tableur ou un notebook. La section 11 des cahiers explique les résultats et les reproduit sous forme de tableaux. La sortie complète d'une exécution de référence (Python 3.13.5), avec le tableau de vérification et l'empreinte SHA-256 du script, se trouve dans [`results/ema_validation_results_fr.md`](results/ema_validation_results_fr.md).

Remarque : `verify --k 8` parcourt 9 699 690 entiers et peut être long. `verify` repose sur l'arithmétique exacte à précision arbitraire (`Fraction`) et reste donc sur CPU.

#### Accélération GPU optionnelle pour `scan`

`scan` (crible, signatures de Möbius, M(x)) est massivement parallélisable et peut tourner sur un GPU NVIDIA via [CuPy](https://cupy.dev/), avec un seul noyau CUDA fusionné par bloc d'entiers plutôt que des boucles Python élément par élément. Sur une RTX 5070 Ti, c'est environ 30 à 40 fois plus rapide que le chemin Python pur à une limite de 10⁸, ce qui rend explorables des limites de 10⁹–10¹⁰ et plus.

```bash
pip install cupy-cuda12x   # choisissez le paquet correspondant à votre toolkit CUDA ; voir https://docs.cupy.dev/en/stable/install.html

python src/modular_research.py scan --limit 1000000000 --backend auto   # défaut : GPU si CuPy/CUDA est disponible, sinon CPU
python src/modular_research.py scan --limit 1000000000 --backend gpu    # force le GPU, erreur si indisponible
python src/modular_research.py scan --limit 1000000000 --backend cpu    # force le chemin Python pur
```

`--gpu-block` (2²⁴ entiers par défaut) règle la taille des blocs GPU ; réduisez-la si la mémoire GPU manque à très grande limite. Le chemin GPU produit des colonnes entières identiques au bit et des colonnes flottantes identiques à 9 décimales par rapport au chemin CPU : ce n'est pas une approximation, seulement un calcul plus rapide des mêmes identités exactes. CuPy est entièrement optionnel : sans lui, `--backend auto` (le défaut) retombe de façon transparente sur le CPU.

### Licence et attribution

Ce dépôt et l'ensemble de son contenu sont placés sous la licence [GNU Affero General Public License v3.0 (AGPL-3.0)](https://www.gnu.org/licenses/agpl-3.0.fr.html). Voir [`LICENSE`](LICENSE).

L'AGPL-3.0 est une licence copyleft forte. Si vous réutilisez, modifiez ou diffusez une partie de ce dépôt — y compris en exploitant une version modifiée comme service réseau — vous devez :

1. **Publier votre code source** sous cette même licence AGPL-3.0, modifications comprises, et le rendre accessible à tout utilisateur qui interagit avec l'œuvre (y compris à travers un réseau).
2. **Conserver les mentions de copyright et de licence**, et signaler les modifications apportées.
3. **Créditer l'auteur :** mentionner **Francis Couture** et fournir un lien vers ce dépôt (<https://github.com/brucelightyear/evolving-modular-arithmetic>).

Sur GitHub, le bouton **« Cite this repository »** produit une citation à partir de [`CITATION.cff`](CITATION.cff) :

> Couture, F. (2026). *Evolving Modular Arithmetic* (Version 1.0.0). <https://github.com/brucelightyear/evolving-modular-arithmetic>
