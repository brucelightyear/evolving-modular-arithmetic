# EMA · Phase 1 — Établir le point de comparaison

**Date d'exécution :** 3 décembre 2026 · Python 3.13.12 (Anaconda) · plateforme Windows 11.

Cette phase suit l'ordre proposé en section 7 du programme d'expérimentation : reproduire C03 et le balayage initial, exécuter C02, puis le petit essai R01 (d=6, e=10). Chaque expérience est consignée selon la fiche minimale du programme (Question, Données, Méthode, Résultat, Conclusion).

---

## C03 · H2, calcul exact — identité de réflexion

**Question.** Au-delà de la cardinalité, de la moyenne, de la variance et de la covariance déjà vérifiées par `verify()`, l'identité de réflexion $R_k(P_k-1-x)=-D_k-R_k(x)$ tient-elle exactement sur les sept (puis huit) périodes primorielles ?

**Dérivation.** En notant $W(x)=P_k\,R_k(x)=x\,\varphi(P_k)-P_k\,C_k(x)$ (entier exact), la symétrie $n\leftrightarrow P_k-n$ des résidus premiers avec $P_k$ donne $C_k(P_k-1-x)=\varphi(P_k)-C_k(x)$, d'où l'identité **entière** équivalente : $W(P_k-1-x)+W(x)+\varphi(P_k)=0$ pour tout $x\in[0,P_k-1]$.

**Méthode.** `src/modular_research.py::verify()`, modifié pour stocker $W(x)$ dans un tableau `array('q', …)` pendant la boucle principale, puis vérifier l'identité ci-dessus pour **tous** les $x$ (exhaustif, pas d'échantillonnage) avant d'imprimer la ligne de statut. Commande :

```bash
python src/modular_research.py verify --k 8
```

SHA-256 de `src/modular_research.py` à cette exécution : `0e7929278122c8b73a65d622ca9a982fc37f4310df3b9e4485278292c78296ec`.

**Résultat.** $k=1$ à $8$ ($P_k$ de 2 à 9 699 690), réflexion vérifiée exhaustivement sur chaque période, en plus des contrôles déjà en place (cardinalité, espérance, variance, identité des restes, récurrence, covariance pour $k\le3$). Temps : 0,40 s pour $k\le7$, 3,89 s pour $k=8$ (incluant la nouvelle vérification). Aucun échec.

**Conclusion.** **Reproduit et démontré** sur les huit périodes testées — et la dérivation ci-dessus est une preuve pour tout $k$, pas seulement un constat empirique : la symétrie $n\leftrightarrow P_k-n$ sur les résidus premiers avec $P_k$ est élémentaire et vraie par construction.

---

## Balayage initial (`scan`)

**Question.** Le balayage jusqu'à $10^6$ du rapport du 28 novembre (78 498 premiers, $M(10^6)=212$) se reproduit-il à l'identique, et jusqu'où peut-on l'étendre maintenant que `scan` dispose d'un backend GPU (voir session précédente) ?

**Méthode.** `python src/modular_research.py scan --limit <N> --epsilon 0.05`, backends CPU et GPU (CuPy) comparés terme à terme.

**Résultat.**
- $N=10^6$ : $\pi=78\,498$, $M=212$ — identique au rapport du 28 novembre, sur CPU et GPU.
- $N=10^9$ : $\pi=50\,847\,534$ (valeur publiée connue), $M=-222$ (table de Mertens connue).
- $N=2\times10^9$ : $\pi=98\,222\,287$ (valeur publiée connue), $M=6\,556$.

**Conclusion.** **Reproduit exactement**, et étendu de $10^6$ à $2\times10^9$ grâce au backend GPU, avec confirmation externe (valeurs de $\pi(x)$ publiées) au-delà du domaine qu'un calcul CPU de référence pouvait vérifier dans un temps raisonnable.

---

## C02 · H2, premier suivant — génération récursive par la roue

**Question.** La règle « plus petit entier libre supérieur à 1, roue répliquée, élimination des multiples » engendre-t-elle exactement la suite des nombres premiers, sans jamais diverger d'un crible indépendant ?

**Méthode.** `src/exp_c02_wheel.py` : partant de $P=1$, recherche à chaque étape du plus petit $n>1$ avec $\gcd(n,P)=1$, ajout aux premiers trouvés, $P\leftarrow P\cdot n$. Comparaison terme à terme avec `sieve()` (crible indépendant). Contrôles explicites : 1 n'est jamais choisi ; chaque premier $p$ nouvellement incorporé et son carré $p^2$ cessent d'être libres immédiatement après l'incorporation.

```bash
python src/exp_c02_wheel.py --count 500
python src/exp_c02_wheel.py --count 2000   # essai de bord, coût croissant
```

SHA-256 de `src/exp_c02_wheel.py` : `79b6079ac96648900e0d114bd3aab72c69c44e02ac50175d6ce91ac2d9eb183f`.

**Résultat.** 500 premiers (2 à 3571) : accord exact avec le crible, 0,37 s. 2000 premiers (2 à 17 389) : accord exact, mais 26 s — le coût croît avec la taille en bits de $P_k$ (primoriel), puisque chaque test de liberté est un `gcd` sur un entier qui grossit comme $e^{p_k}$ (Chebyshev). C'est exactement la question que pose C04 (coût de la récursion), laissée pour la phase 3. Traitement de 1, du premier introduit et de son carré : conforme à chaque étape testée.

**Conclusion.** **Reproduit exactement** sur les domaines testés (aucun désaccord). La règle EMA pour engendrer les premiers coïncide avec le crible d'Ératosthène, ce qui est attendu (c'est une reformulation, pas un nouvel algorithme) — mais la coïncidence exacte sur 2000 cas successifs sans aucune exception est le témoin recherché. Le coût croissant avec la taille de $P_k$ documente déjà, en creux, la question C04.

---

## R01 · Axe A, covariance locale — essai d=6, e=10

**Question.** La covariance de période complète $(gcd(d,e)^2-1)/(12de)$ se retrouve-t-elle exactement sur des fenêtres de longueur égale au ppcm, et que mesure-t-on sur des fenêtres légèrement plus courtes ou plus longues ?

**Méthode.** `src/exp_r01_covariance.py` : pour $d=6$, $e=10$ (ppcm=30), balayage des 30 départs possibles et des longueurs 29, 30, 31 ; covariance calculée en arithmétique rationnelle exacte (`Fraction`), comparée à la valeur de référence $1/240$ et à la borne $3\min(1,\text{ppcm}/L)$ mentionnée dans le programme. Extension : toutes les paires de diviseurs de $210=2\cdot3\cdot5\cdot7$ (16 diviseurs, 120 paires), fenêtre de longueur égale au ppcm de chaque paire (ppcm $\le2000$ pour garder l'essai rapide).

```bash
python src/exp_r01_covariance.py
```

SHA-256 de `src/exp_r01_covariance.py` : `420bca3aaf3f559442c1ceb9a54f87ee614a194f22e32d726b537d9581cd3706`.

**Résultat.**

| L | Erreur max sur les 30 départs | Borne $3\min(1,\text{ppcm}/L)$ |
|---|---|---|
| 29 | 1321/201840 ≈ 0,006545 | 3 |
| 30 | 0 (exact) | 3 |
| 31 | 1319/230640 ≈ 0,005719 | 2,903 |

Les 30 fenêtres de longueur 30 retrouvent $1/240$ **exactement** (vérifié par assertion sur chacune). Les fenêtres de longueur 29 et 31 montrent une erreur non nulle mais petite (moins de 0,007), largement sous la borne théorique $3\min(1,\text{ppcm}/L)$ — celle-ci est donc correcte mais très peu serrée sur ce cas. Extension à $210$ : les 120 paires de diviseurs testées (ppcm $\le2000$) retrouvent toutes exactement leur valeur de période complète sur une fenêtre de longueur ppcm ; erreur max = 0.

**Conclusion.** **Reproduit exactement** sur les fenêtres de période complète, comme attendu algébriquement. Le premier jeu de cas de bord (L=29, L=31) est désormais disponible et reproductible. Ce qui reste ouvert et reporté à la phase 2 (R02) : mesurer la compensation après sommation avec les signes de Möbius, et balayer des fenêtres dont la longueur n'est pas un multiple du ppcm sur une plage plus large (ici seulement $L=\text{ppcm}\pm1$).

---

## Synthèse et suite

Les quatre volets de la phase 1 sont **reproduits exactement**, sans aucun contre-exemple. Le point de comparaison est établi :

- C03 fournit en outre une **preuve** (pas seulement une vérification finie) de l'identité de réflexion, par un argument de symétrie élémentaire.
- Le balayage initial est maintenant étendu à $2\times10^9$ avec confirmation externe.
- C02 confirme la règle de génération récursive, en documentant son coût croissant (pont vers C04).
- R01 fournit le premier jeu de cas de bord locaux chiffré, avec comparaison explicite à la borne théorique du programme.

Prochaine étape proposée (phase 2 du programme) : étendre R01 à des longueurs de fenêtre plus variées et lancer R02 (ajout d'une dimension, $R_{k+1}(x)=R_k(x)-R_k(x/q)$) sur les fenêtres les plus favorables et les plus défavorables identifiées ici.
