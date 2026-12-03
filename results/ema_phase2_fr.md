# EMA · Phase 2 — Chercher le premier résultat nouveau

**Date d'exécution :** 3 décembre 2026 · Python 3.13.12 (Anaconda) · plateforme Windows 11.

Cette phase suit l'ordre proposé en section 7 : étendre R01, puis lancer R02 sur les fenêtres les plus favorables et les plus défavorables, et énoncer une première observation locale avec ses quantificateurs.

---

## R01 étendu · balayage des longueurs de fenêtre

**Question.** Au-delà de $L=\text{ppcm}\pm1$ (phase 1), comment l'erreur de covariance locale évolue-t-elle sur une plage plus large de longueurs, et quelles longueurs sont les plus favorables ou défavorables ?

**Méthode.** `src/exp_r01_covariance.py::run_length_sweep()` : pour $d=6$, $e=10$ (ppcm=30), balayage de $L=1$ à $90$ (trois périodes complètes), erreur max sur les 30 départs pour chaque $L$, en arithmétique rationnelle exacte.

```bash
python src/exp_r01_covariance.py
```

SHA-256 de `src/exp_r01_covariance.py` à cette exécution : `e40f852aa3138c4be6742f5670f4233a394b927414b3ebfbbacb68984d64a087`.

**Résultat.**
- Longueurs favorables (erreur nulle) : exactement $L\in\{30,60,90\}$, c'est-à-dire les multiples du ppcm — confirme que la nullité de l'erreur est liée précisément à la complétude de la période, pas à un effet de taille.
- Longueur la plus défavorable sur tout le balayage : $L=2$, erreur $=11/60\approx0{,}1833$ (fenêtre trop courte pour que l'échantillonnage soit représentatif — effet de bord trivial attendu, pas un phénomène nouveau).
- Maxima locaux entre deux multiples consécutifs du ppcm (hors $L=2$) : $L=16$ (0,0281), $L=18$ (0,0296), $L=36$ (0,0157), $L=42$ (0,0127), $L=48$ (0,0111), puis une décroissance régulière jusqu'à $L=84$ (0,0067). Ces maxima locaux décroissent globalement comme $L$ augmente, cohérent avec la borne $3\min(1,\text{ppcm}/L)$ du programme (qui tend vers 0).

**Conclusion.** **Reproduit** et quantifié : l'erreur de covariance locale s'annule exactement aux multiples du ppcm et décroît par ailleurs avec $L$, sans jamais dépasser la borne théorique testée en phase 1. Aucun contre-exemple à la borne sur ce balayage. La question ouverte (non traitée ici) : une borne plus serrée que $3\min(1,\text{ppcm}/L)$ existe-t-elle, par exemple en $O(\text{ppcm}/L)$ sans le facteur 3 ni le plafond à 1 ?

---

## R02 · Axe B, ajout d'une dimension

**Question.** L'identité $R_{k+1}(x)=R_k(x)-R_k(x/q)$ (où $q=p_{k+1}$ et $R_k$ est étendu aux rationnels par $R_k(t)=tD_k-C_k(\lfloor t\rfloor)$) tient-elle exactement pour tout entier $x$ sur une période complète de $R_{k+1}$ ? Quelles fenêtres relèvent de la compensation (les deux termes de signes opposés s'annulent largement) et quelles fenêtres relèvent du renforcement (ils s'additionnent) ?

**Dérivation préalable.** $C_{k+1}(x)=C_k(x)-C_k(\lfloor x/q\rfloor)$ par inclusion-exclusion (les entiers premiers avec $P_k$ et divisibles par $q$ sont en bijection $n=qm$ avec les entiers premiers avec $P_k$, puisque $q$ est coprime à $P_k$). On en déduit algébriquement $R_{k+1}(x)=R_k(x)-R_k(x/q)$ — ce n'est donc pas une conjecture mais une identité démontrable, de la même famille que la réflexion de C03. On observe en outre que $R_k$ est **exactement périodique** de période $P_k$ pour tout $x$ entier (pas seulement sur $[0,P_k)$), puisque $C_k$ croît d'exactement $\varphi(P_k)=P_kD_k$ par période complète — ce qui annule exactement le terme linéaire $xD_k$.

**Méthode.** `src/exp_r02_recursion.py` : pour $k=1$ à $6$ (donc $k{+}1=2$ à $7$), construction exacte (`Fraction`) de $R_k$ et $R_{k+1}$ sur une période complète, vérification exhaustive de l'identité pour tout $x\in[0,P_{k+1})$, classement de chaque $x$ par le ratio $\lvert R_{k+1}(x)\rvert/(\lvert R_k(x)\rvert+\lvert R_k(x/q)\rvert)$ — proche de 0 : compensation ; proche de 1 : renforcement (annulation totale ou addition totale des grandeurs lors de la soustraction).

```bash
python src/exp_r02_recursion.py --kmax 7
```

SHA-256 de `src/exp_r02_recursion.py` à cette exécution : `9e9ada9883f84883d6c0d0df494c6faabe2b819572bfd6b373deec4d7f8f9713`.

**Résultat.**

| k→k+1 | q | $P_{k+1}$ | $D_{k+1}$ | max\|R_{k+1}\| | x compensation | ratio | x renforcement | ratio |
|---|---|---|---|---|---|---|---|---|
| 1→2 | 3 | 6 | 0,3333 | 0,6667 | 3 | 0 (exact) | 1 | 1 |
| 2→3 | 5 | 30 | 0,2667 | 0,9333 | 4 | 0,1111 | 1 | 1 |
| 3→4 | 7 | 210 | 0,2286 | 1,5143 | 35 | 0 (exact) | 1 | 1 |
| 4→5 | 11 | 2310 | 0,2078 | 2,5195 | 154 | 0 (exact) | 1 | 1 |
| 5→6 | 13 | 30030 | 0,1918 | 3,5475 | 4541 | 0,000855 | 1 | 1 |
| 6→7 | 17 | 510510 | 0,1805 | 5,4388 | 17017 | 0 (exact) | 1 | 1 |

L'identité est vérifiée **sans exception** sur chacune des six périodes complètes testées (aucune `ArithmeticError`). Le renforcement maximal (ratio exactement 1) survient systématiquement en $x=1$ : à ce point, $R_k(1)$ et $R_k(1/q)$ sont de signes opposés, donc la soustraction $R_k(1)-R_k(1/q)$ additionne leurs grandeurs plutôt que de les annuler — c'est le pire cas prévu, et il est atteint exactement, pas seulement approché. La compensation quasi-totale ou totale apparaît souvent à $x=q$ ou à des multiples structurés de $q$ (3, 35=5·7, 154=11·14, 17017=7·11·13·17), sauf pour $k{=}2{\to}3$ et $k{=}5{\to}6$ où le minimum trouvé sur toute la période n'est pas exactement nul (0,1111 et 0,000855 respectivement) : la compensation existe mais n'atteint pas zéro sur ces deux domaines précis.

Le maximum $\max_x\lvert R_{k+1}(x)\rvert$ croît avec $k$ (0,667 → 0,933 → 1,514 → 2,520 → 3,547 → 5,439) ; le rapport entre valeurs successives (≈1,40 ; 1,62 ; 1,66 ; 1,41 ; 1,53) n'est pas constant sur cette plage finie, donc ces six valeurs ne suffisent ni à confirmer ni à écarter une loi de croissance simple (par exemple géométrique de raison fixe). Ce point reste une question ouverte pour une étude plus poussée (R06/R07), et n'est **pas** présenté ici comme une borne.

**Conclusion.** **Démontré** (par la dérivation algébrique) et **reproduit exhaustivement** (sans exception sur six périodes complètes) pour l'identité elle-même. Le renforcement maximal au pire cas prévu ($x=1$) est désormais archivé avec sa valeur exacte. La croissance de $\max_x\lvert R_{k+1}(x)\rvert$ avec $k$ est documentée empiriquement sans qu'aucune borne ne soit revendiquée — conformément au critère théorique du programme, une suite de maxima mesurés ne suffit pas à établir une borne uniforme.

---

## Synthèse et suite

- R01 étendu confirme, sur une plage de longueurs trois fois plus large que la phase 1, que l'erreur locale s'annule exactement aux multiples du ppcm et reste sous la borne théorique partout ailleurs sur le domaine testé.
- R02 établit une seconde identité exacte (prouvée, pas seulement vérifiée) reliant $R_{k+1}$ à $R_k$, archive ses cas extrêmes exacts de compensation et de renforcement sur six périodes complètes, et documente — sans la revendiquer comme théorème — une croissance empirique de $\max_x\lvert R_k(x)\rvert$ avec $k$.
- Aucun contre-exemple rencontré dans cette phase.

Prochaine étape proposée (phase 3 du programme) : C01 (comparaison des représentations), C04 (coût de la récursion — déjà amorcé par l'observation de C02 sur le coût croissant en bits), C05 (signature du complément), C06 (démonstrateur pédagogique), puis démarrage indépendant de F01–F05 et MINI-01–03.
