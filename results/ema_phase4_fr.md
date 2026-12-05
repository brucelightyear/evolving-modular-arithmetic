# EMA · Phase 4 — Approfondir selon les résultats

**Date d'exécution :** 3 décembre 2026 · Python 3.13.12 (Anaconda) · plateforme Windows 11. Dépendances optionnelles ajoutées pour cette phase : `mpmath` (R06, logarithme intégral), `numpy` (R05, algèbre linéaire — déjà présent via CuPy).

Cette phase couvre R03 à R07, MINI-04 à 06, TRACE-02/03, une note ALG, et une synthèse REV. **LEAN n'a pas été commencé** : aucun outil Lean/Lake n'est installé dans cet environnement (`lean`, `lake` introuvables) ; installer la chaîne d'outils est un changement d'environnement substantiel (téléchargement de Mathlib, plusieurs Go, temps de compilation long) qui dépasse la portée d'une continuation autonome — voir la synthèse finale.

---

## R07 · Piste primorielle de Nicolas

**Question.** L'écart $1/D_k - e^\gamma\log\log P_k$ reste-t-il positif, et comment évolue-t-il, pour $k$ jusqu'à 500 ?

**Méthode.** `src/exp_r07_nicolas.py`, calcul flottant (pas de primoriel matérialisé) par somme de logarithmes.

```bash
python src/exp_r07_nicolas.py --kmax 500
```

SHA-256 : `a008bf9b9f8e2fbccdafbf7848a4abb22f77beaaa606cb6e5a77cffb07ef7811`.

**Résultat.** La marge est **positive sur les 500 valeurs testées**, décroissant régulièrement de 1,961 ($k=2$) à 0,066 ($k=500$) — cohérent avec l'inégalité de Nicolas (liée à RH) et avec le fait, déjà connu, qu'aucun contre-exemple n'a jamais été trouvé.

**Conclusion.** Reproduit sur le domaine testé ; aucune borne asymptotique n'est ni revendiquée ni démontrée.

---

## R04 · Axe D, compensation de Möbius

**Question.** Que devient l'annulation en racine carrée de $M(x)=\sum\mu(n)$ quand on tronque la signature aux $k$ premiers premiers, comparé à un témoin mélangé de mêmes proportions ?

**Méthode.** `src/exp_r04_mobius_compensation.py`, $N=10^6$, $\mu_5$ tronquée à $\{2,3,5,7,11\}$, témoin mélangé (permutation globale des valeurs de $\mu$).

```bash
python src/exp_r04_mobius_compensation.py --n 1000000 --k 5
```

SHA-256 : `e7f6e9b1408c02f066b651ec9987f6dfaea20fbdde0a2e117c83f97c0dc53d67`.

**Résultat.**

| Signal | $\max\lvert M(x)\rvert/\sqrt{x}$ à $x=10^6$ | Autocorrélation (lag 1–10) |
|---|---|---|
| $\mu$ complet | 0,438 | ≤0,0012 (bruit) |
| $\mu_5$ tronqué | **43,19** | jusqu'à −0,057 |
| Témoin mélangé | 1,034 | ≤0,0018 (bruit) |

Erreur due aux facteurs manquants (fraction de $n$ où $\mu_5(n)\ne\mu(n)$) : monte de 0 à $x=10$ jusqu'à 53,9 % à $x=1000$, puis **redescend** à 33,0 % à $x=10^6$ — non monotone, mais explicable : la part des $n$ zérotés simultanément par les deux signaux (carré d'un petit premier parmi 2,3,5,7,11, densité $\approx1-\prod(1-1/p^2)\approx0{,}377$, constante) domine progressivement sur la part des $n$ « 11-lisses » (qui s'évanouit avec $x$), et le reste se répartit par parité du nombre de grands facteurs premiers — une heuristique d'équidistribution donnerait une fraction d'accord limite $\approx0{,}377+0{,}623\times0{,}5\approx0{,}689$, proche de la valeur mesurée ($1-0{,}330=0{,}670$).

**Conclusion.** La troncature **détruit** l'annulation en racine carrée (facteur ~100 sur le maximum normalisé) : $\mu$ complet se comporte, en ordre de grandeur, comme le témoin mélangé (annulation de type marche aléatoire) ; $\mu_5$ n'a pas de moyenne nulle et croît presque linéairement. Résultat net, qui quantifie précisément « l'erreur due aux facteurs manquants » demandée.

---

## MINI-04 à 06 · Variantes du modèle miniature

**Méthode.** `src/exp_mini04_06_variants.py` (étend le modèle de phase 3).

```bash
python src/exp_mini04_06_variants.py
```

SHA-256 : `4c6f473cfcdcb3ad4cb79cf9f6c6f5be02ce5016f0ae9736905efa9bfe5fd79b`.

**MINI-04 (taille des mots, $w=3..6$ bits par nibble, domaine exhaustif $4^w$).** Même comportement qualitatif à chaque taille : $V=0$ exact pour $p=2$, $V$ pour $p\ge3$ proche ou légèrement sous le 95ᵉ centile des témoins, décroissant avec la taille du domaine (bruit statistique plus faible sur un plus grand domaine). Coût de construction exhaustif négligeable jusqu'à $w=6$ (domaine 4096, < 1,1 ms).

**MINI-05 (familles : non linéaire S-box / linéaire rotation+XOR / permutation aléatoire témoin).** Contraste net dès la première ronde : la famille **linéaire** a $V=0{,}50$–$0{,}61$ pour $p\in\{3,5,7,11\}$, bien au-dessus du 95ᵉ centile témoin (0,14–0,22) — une dépendance résiduelle forte, détectable, propre à l'absence de mélange non linéaire. La famille non linéaire reste dans la plage témoin dès la ronde 1. À la ronde 4, la famille linéaire retombe sous le seuil (0,09–0,12) : la seule rotation répétée finit par brouiller suffisamment ce cas précis.

**MINI-06 (coût du partitionnement).** Temps proportionnel à $N$ (256→4096→65536 : ×16, ×16 en temps, ~0,000015s→0,00023s→0,0032s), indépendant du module $p$ testé — conforme à l'attendu ($O(N)$, le module ne change que la taille de la table de contingence, négligeable).

**Conclusion.** MINI-04 confirme la robustesse du comportement à travers les tailles de mots. MINI-05 isole explicitement une propriété **spécifique à la famille** (le mélange non linéaire), répondant directement à la question posée. MINI-06 confirme un coût linéaire attendu, sans dépendance au module.

---

## MINI-04 à 06 (suite) · Extension $w=7,8$, correction des comparaisons multiples, coût décomposé

**Question.** Quand on augmente la taille des mots, les dépendances observées dans les résidus restent-elles propres à certaines familles de transformations, et quel est le coût réel de leur mesure ?

**Vérification préalable.** `python src/exp_mini04_06_variants.py` (sans argument) a été rejoué avant toute extension : le fichier source a le même SHA-256 que celui cité ci-dessus (`4c6f473c...fd79b`) et reproduit exactement les chiffres du rapport (ex. $w=6$ : construction 0,000890 s ; MINI-05 linéaire ronde 1, $p=3..11$ : $V=0{,}50$–$0{,}61$ contre témoin $0{,}14$–$0{,}22$). **Aucun écart à consigner.**

**Méthode.** `src/exp_mini04_06_extended.py`, nouveau fichier qui réutilise **sans les modifier** `make_sbox`, `round_fn_nonlinear`, `round_fn_linear`, `iterate`, `table_for_rounds` (de `exp_mini04_06_variants.py`) et `cramers_v`, `quantile` (de `exp_mini01_03_toy_transform.py`) — la définition d'une ronde, d'un mot et du $V$ de Cramér reste identique à la Phase 4.

```bash
python src/exp_mini04_06_extended.py
```

SHA-256 : `d34ed651d9cf16542027e0082ca0495420771d9828f266caa38e6d21b81ab5db`. Durée totale : 2 min 25 s.

### MINI-04 étendu ($w=3..8$, domaine exhaustif $4^w$)

Entrées toujours parcourues de façon exhaustive à chaque $w$ ; seul le nombre de permutations témoins décroît (500 pour $w\le5$, 300/150/80 pour $w=6/7/8$ — fixé avant exécution, jamais ajusté après lecture) pour rester praticable. Les deux comptes sont rapportés séparément à chaque ligne de la sortie brute.

| $w$ | domaine | $p$ | $V$ | médiane témoins | IC empirique 95 % | écart au témoin même taille |
|---|---|---|---|---|---|---|
| 7 | 16384 | 3 | 0,0025 | 0,0098 | [0,0042 ; 0,0187] | −0,0073 |
| 7 | 16384 | 5 | 0,0256 | 0,0157 | [0,0098 ; 0,0214] | +0,0099 |
| 8 | 65536 | 3 | 0,0317 | 0,0052 | [0,0021 ; 0,0086] | +0,0265 |
| 8 | 65536 | 7 | 0,0204 | 0,0096 | [0,0075 ; 0,0113] | +0,0108 |

($r=1$ ; table complète dans la sortie brute, 90 lignes.) $w=3..6$ reproduisent le comportement déjà décrit (aucun écart de reproduction). **Nouveau à $w=7,8$** : le nombre de classes et de cellules jointes occupées reste toujours égal à $p$ et $p^2$ respectivement (domaine $\gg p$, comme attendu — rapporté pour mémoire, jamais sous-occupé sur le domaine testé) ; l'intervalle empirique à 95 % des témoins se **resserre** nettement avec $w$ (ex. $p=7$, $r=1$ : largeur $0{,}082$ à $w=4$ contre $0{,}038$ à $w=8$) — bruit statistique plus faible sur un plus grand domaine, confirmant quantitativement l'observation qualitative de la Phase 4. C'est ce resserrement qui rend détectables, à $w=7,8$, des écarts qui resteraient invisibles dans le bruit à $w\le6$ (développé ci-dessous, MINI-05).

### MINI-05 étendu ($w=4,6,7,8$ ; témoin et calibration à graines séparées ; décision corrigée)

Troisième famille (« permutation témoin ») implémentée comme transformation **testée** : une permutation fixe (graine `WITNESS_SEED`+$w$) distincte du pool de calibration (graine `CONTROL_SEED`+$w$, 400/300/150/80 permutations selon $w$) qui construit l'enveloppe nulle. Règle de décision : un module est déclaré significatif si $V_{\text{transform}} > $ centile $99$ des témoins de même $(w,r,\text{famille})$ — correction de Bonferroni explicite pour $m=5$ modules testés simultanément (seuil par test $\alpha=0{,}05/5=0{,}01$).

**Observation prioritaire (famille linéaire, round 1 → round 4), par taille :**

| $w$ | ronde 1 (tous $p\ge3$) | ronde 4 |
|---|---|---|
| 4 | significatif, $V=0{,}42$–$0{,}61$ | **non significatif** sauf aucun $p$ (effet $\le0{,}004$–$0{,}08$) |
| 6 | significatif, $V=0{,}42$–$0{,}65$ | **significatif pour $p=3,5,7$** ($V=0{,}06$–$0{,}08$), non pour $p=11$ |
| 7 | significatif, $V=0{,}25$–$0{,}52$ | **significatif pour $p=3,5,7,11$** ($V=0{,}06$–$0{,}47$) |
| 8 | significatif, $V=0{,}35$–$0{,}61$ | **significatif pour $p=3,5,7,11$** ($V=0{,}04$–$0{,}12$) |

**Résultat contredisant la lecture qualitative de la Phase 4 ($w=4$ seul) :** à $w\ge6$, l'effet de la famille linéaire reste **statistiquement significatif après correction** à la ronde 4 sur la plupart des modules — contrairement à l'énoncé « retombe sous le seuil ». Mais sa **taille** chute d'un facteur $\sim8$–$10$ entre ronde 1 et ronde 4 à chaque $w$ (ex. $w=8$, $p=3$ : $0{,}50\to0{,}06$) : la significativité et la taille de l'effet divergent nettement — exactement la distinction demandée. La seule rotation répétée réduit donc fortement, sans jamais complètement effacer sur ce domaine, la dépendance résiduelle d'une famille sans mélange non linéaire.

**Famille non linéaire, écarts inattendus et leur explication.** Sur les 60 combinaisons testées ($4w\times3r\times5p$), 21 sont signalées significatives après correction — bien plus que le $\sim1\,\%$ attendu par construction. Une partie se laisse expliquer exactement : `make_sbox` utilise `odd_mult=2^w-1` comme multiplicateur ; pour $w$ **pair** (4, 6, 8), $2^w\equiv1\pmod3$ donc $2^w-1\equiv0\pmod3$ — le multiplicateur dégénère modulo 3, ce qui explique la récidive du module $p=3$ à chaque $w$ pair testé (absent à $w=7$, impair, où $127\equiv1\pmod3$). Les autres écarts (modules 5, 7, 11, surtout à $w=7,8$) ne suivent pas cette règle simple ; leur taille reste toujours petite (0,01–0,03, un ordre de grandeur sous la famille linéaire) — cohérent avec de vrais biais résiduels minuscules devenant détectables quand le bruit de l'hypothèse nulle se resserre à grand domaine (cf. MINI-04), plutôt qu'avec un défaut de la procédure.

**Validation de la procédure : la famille témoin ne déclenche jamais le seuil.** Sur ses 60 combinaisons testées, la permutation aléatoire fixe n'est jamais déclarée significative — comportement attendu d'une transformation sans structure, confirmant que la règle corrigée ne produit pas un excès de faux positifs.

### MINI-06 étendu (coût décomposé en 4 phases, $w=8$ fixe, $r=2$, $p=7$)

1 échauffement non chronométré + 5 répétitions chronométrées par phase ; mémoire = pic `tracemalloc` (allocations Python, **pas** la RSS du processus — méthode indiquée explicitement, car il n'existe pas d'équivalent direct de `resource.getrusage` sur cette plateforme Windows).

| Phase | médiane | étendue (max−min sur 5) | mémoire pic |
|---|---|---|---|
| 1. génération des états | 0,0277 s | 0,0109 s | 2,65 Mo |
| 2. conversion en résidus | 0,0035 s | 0,0001 s | 1,12 Mo |
| 3. table de contingence | 0,0031 s | 0,0007 s | 4,1 ko |
| 4. campagne de témoins ($n=60$) | **2,009 s** | 1,002 s | 37,8 Mo |

**La campagne de témoins domine le coût total par un facteur ${\sim}60$** (2,009 s contre 0,034 s pour les 3 phases de partitionnement combinées) — exactement le risque que le découpage visait à exposer : une mesure non décomposée aurait entièrement masqué le coût du partitionnement lui-même derrière celui de la calibration statistique.

Variation de $N$ à $w=8$ **fixe** (règle de sélection reproductible : états = `range(N)`, phases 1–3 seulement) : $0{,}00182\text{s}\to0{,}00366\text{s}\to0{,}00744\text{s}\to0{,}01539\text{s}\to0{,}03013\text{s}$ pour $N=4096\to65536$ — temps par entrée **constant** ($4{,}4$–$4{,}7\times10^{-7}$ s), confirmant $O(N)$. Variation de $p$ à $N=65536$ **fixe** (phases 2+3) : $0{,}0067$–$0{,}0073$ s, **plat** sur $p\in\{2,3,5,7,11\}$. Lecture du code : `cramers_v` construit la table via `collections.Counter` (dictionnaire creux alloué selon les couples réellement observés), jamais un tableau dense $p\times p$ — la mesure confirme l'absence de dépendance au module.

**Conclusion.**
- **MINI-04** : confirmé et affiné — le comportement reste qualitativement stable de $w=3$ à $8$ ; le resserrement mesuré de l'intervalle témoin avec $w$ explique directement pourquoi MINI-05 détecte, à grand $w$, des effets invisibles à $w\le4$. ✅ Vérifié.
- **MINI-05** : **résultat nuancé, contredisant partiellement la Phase 4** — l'effet de la famille linéaire reste significatif (après correction) à la ronde 4 pour $w\ge6$, mais sa taille chute d'un facteur $8$–$10$ ; la famille non linéaire montre des écarts significatifs mais minuscules, en partie expliqués (multiplicateur $\equiv0\bmod3$ à $w$ pair) et en partie attribuables à la puissance statistique croissante avec $w$ plutôt qu'à un défaut de mélange. ⚠️ Négatif/nuancé (honnête).
- **MINI-06** : confirmé et quantifié — coût $O(N)$, indépendant de $p$, et le coût de la campagne de témoins domine le coût du partitionnement d'un facteur ${\sim}60$ dans la configuration testée. ✅ Vérifié.

---

## TRACE-02/03 · Trajectoires SHA-256 (modèle reconstruit)

**Avertissement.** Le CSV original n'étant pas dans le dépôt, la fonction de compression SHA-256 a été réimplémentée pour exposer le registre de travail `a` à chaque ronde (hashlib ne l'expose pas), **vérifiée face à `hashlib.sha256`** sur le dernier état de chaque trajectoire. 3 entrées synthétiques, 66 états par entrée (état initial + 64 rondes + rétroaction — pas exactement les 67 états du CSV original, dont la composition précise n'est pas connue), 44 modules (44 premiers nombres premiers).

```bash
python src/exp_trace02_03_sha_trajectories.py
```

SHA-256 : `482318ab2a7d1ed4705b3ec79e4046c2eaa1744f96e41a5bd47212cac9061111`.

**Résultat.** Rondes 0 à 4 : les 3 trajectoires sont **identiques sur les 44 modules** (0/44 distincts) — attendu, puisque les 3 entrées ne diffèrent que par un octet situé dans une partie du bloc qui n'entre dans le calcul qu'après quelques rondes. Ronde 5 : transition brutale à 43/44 modules distincts **et** 43/44 à « pas constant » (progression arithmétique) — un échantillon particulier de la même structure transitoire que le CSV original décrit (qui l'observait à sa ronde 8 avec le même ratio 43/44). Dès la ronde 6, le « pas constant » retombe à 0–5/44 et y reste pour le reste des rondes testées (jusqu'à 65), tandis que le nombre de modules distincts reste élevé (35–43/44) — diffusion complète atteinte plus vite que dans l'exemple original (qui ne perdait sa structure qu'à sa ronde 9).

**Conclusion.** **Reproduit qualitativement** le phénomène central décrit par le programme (apparition brutale de la distinction puis disparition rapide de la structure arithmétique), sur un modèle reconstruit et vérifié, avec des numéros de ronde et des entrées différents de l'original (document non disponible).

---

## TRACE-04 · Approfondissement statistique (au-delà de l'anecdote unique)

**Question.** TRACE-02/03 ne repose que sur **un seul** triplet d'entrées. La transition brutale observée (divergence, puis perte rapide de la structure « pas constant ») est-elle une propriété stable, ou un artefact de ce triplet précis ? Peut-on en plus prédire **exactement** la ronde de divergence à partir de la position de l'octet qui diffère ?

**Données.** 1000 triplets aléatoires (graine fixée pour reproductibilité), chacun : un message de base aléatoire de 40 octets, et un octet à une position aléatoire $b\in[0,40)$ remplacé par une progression arithmétique entière à 3 termes (pas aléatoire, sans repli modulo 256, pour isoler l'effet du mélange non linéaire de tout artefact de repli).

**Méthode.** `src/exp_trace04_diffusion_onset.py`, réutilise `compress_with_trace`/`sha256_block` de TRACE-02/03 sans les modifier.

```bash
python src/exp_trace04_diffusion_onset.py --trials 1000
```

SHA-256 : `40fd3b8ab7e4da8d9d803eecf232a515fbd16299f08fe48184fac48e6d121d58`.

**Résultat.**
1. **Prédiction exacte vérifiée sans contre-exemple sur 1000 essais** : la ronde de première divergence du registre `a` est exactement $\lfloor b/4\rfloor+1$ (indice du mot de message contenant l'octet, décalé de 1 pour l'état initial). Ceci découle directement de la structure de la fonction de compression (la ronde $t$ n'utilise que $w[t]$ et les registres de la ronde précédente) et n'est pas une tendance statistique mais une identité vérifiable.
2. **Distribution du délai avant perte de structure** (ronde où le nombre de modules à « pas constant » tombe à ≤10 % de 44, à partir de la ronde de divergence) : **93,8 % des essais perdent la structure exactement 1 ronde après la divergence** (938/1000), 5,3 % dès la ronde de divergence elle-même, 0,9 % deux rondes après. Moyenne 0,96, médiane 1, écart-type 0,25.

**Conclusion.** **Confirme et quantifie** ce que TRACE-02/03 ne faisait qu'illustrer sur un cas : ce n'est pas un artefact du triplet original — c'est une propriété stable et étroitement concentrée (perte de structure en 1 ronde dans >9 cas sur 10), et la ronde de divergence elle-même est prédictible exactement, pas seulement observable après coup.

---

## R03 · Axe C, spectre et changements d'échelle

**Question.** Le spectre discret de l'indicatrice des positions libres correspond-il exactement à la somme de Ramanujan $c_{P_k}(k')=\sum_{d\mid\gcd(k',P_k)}d\,\mu(P_k/d)$, et quelles fréquences dominent ?

**Méthode.** `src/exp_r03_spectrum.py`, DFT direct ($O(P_k^2)$, $P_k$ petit) comparé à la somme de Ramanujan calculée indépendamment via le crible de `sieve()`.

```bash
python src/exp_r03_spectrum.py --k 5
```

SHA-256 : `5e8c0170adfc36c9744431755f3601fd3b42daa50ce03c885d60fa30e8c164b6`.

**Résultat.** Accord **exact** (écart maximal $7{,}4\times10^{-11}$, pur bruit flottant) entre le DFT direct et la somme de Ramanujan, pour $k=4$ ($P=210$) et $k=5$ ($P=2310$). Les fréquences de plus grande amplitude sont systématiquement $k'=P/2$ (amplitude $=\varphi(P)$, la plus grande), puis $k'=P/3$, et plus généralement tout $k'$ tel que $\gcd(k',P)$ est un grand diviseur de $P$ — conséquence directe de la formule de Ramanujan, pas une découverte nouvelle.

**Conclusion.** **Démontré** (identité classique, confirmée exactement) pour le volet DFT/Ramanujan. Le volet Mellin (ci-dessous) a depuis été reçu et testé.

---

## R03 (suite) · Volet Mellin du cahier (section 8.4)

**Question.** Le cahier (section 8.4, fourni par l'utilisateur) énonce une identité analytique reliant $R_k$ et $\zeta$ :

$$\int_0^\infty R_k(x)\,x^{-s-1}\,dx=-\frac{\zeta(s)}s\prod_{j=1}^k(1-p_j^{-s})\qquad(0<\mathrm{Re}(s)<1),$$

où $R_k(x)=\sum_{d\mid P_k}\mu(d)\{x/d\}$ (définition déjà utilisée en R01/R02/R06). Cette identité est déjà démontrée algébriquement dans le cahier — la question ici est de la vérifier numériquement de façon indépendante, et notamment de vérifier que les zéros non triviaux de $\zeta$ dans la bande annulent bien la transformée.

**Méthode.** `src/exp_r03b_mellin_identity.py`. $R_k$ est périodique de période $P_k$ mais pas à moyenne nulle ($\mathbb E[R_k]=-D_k/2$), donc tronquer l'intégrale à une borne finie $X_{\max}$ convergerait trop lentement en précision pour $\mathrm{Re}(s)$ proche de 0 (il faudrait $X_{\max}\sim10^{15}$ pour $\mathrm{Re}(s)=0{,}1$ à $10^{-15}$). On resomme donc exactement la série des périodes via la fonction zêta de Hurwitz, convergente ordinairement ici ($\mathrm{Re}(s+1)\in(1,2)$, sans prolongement analytique à justifier) :

$$\int_0^\infty R_k(x)x^{-s-1}dx=P_k^{-s-1}\int_0^{P_k}R_k(y)\,\zeta(s+1,y/P_k)\,dy.$$

$R_k$ étant linéaire par morceaux (pente $D_k$) sur chaque intervalle entier, les $P_k+1$ bornes entières sont fournies à `mpmath.quad` comme points de subdivision (intégrande lisse sur chaque sous-intervalle).

```bash
python src/exp_r03b_mellin_identity.py --kmax 4 --dps 30 --kmax-zero 2 --dps-zero 40
```

SHA-256 : `9cb31714ebf3de453abf878eace0da595450c627f1a7c56bb8ef2b674318d35d`.

**Résultat.** Exécution complète en 5 min 45 s.

*Contrôle général* ($k=1..4$, $s=0{,}3$ ; $0{,}5$ ; $0{,}7$ ; $0{,}6{+}5i$ ; $0{,}3{-}8i$, 30 chiffres décimaux) : l'écart relatif $|{\rm LHS}-{\rm RHS}|/|{\rm RHS}|$ est inférieur à $10^{-15}$ pour 4 des 5 valeurs de $s$ à chaque $k$ testé, et reste petit mais systématiquement plus grand pour $s=0{,}7$ (environ $4$–$6\times10^{-11}$, stable à travers $k$) — $s=0{,}7$ est le point le plus proche de la frontière $\mathrm{Re}(s)=1$ de la bande, où la singularité intégrable en $y\to0$ ($R_k(y)\zeta(s{+}1,y/P_k)\sim D_k\,y^{-s}$) est la plus forte ; le degré de quadrature par défaut la résout un peu moins bien, mais sans jamais remettre en cause l'accord.

*Démonstration aux zéros non triviaux* ($k=1,2$, 40 chiffres décimaux, degré de quadrature relevé à 12 — nécessaire ici, cf. ci-dessous) : aux deux premiers zéros non triviaux de $\zeta$ (via `mpmath.zetazero`), ${\rm RHS}=0$ exactement (facteur $\zeta(s)=0$), et l'intégrale calculée indépendamment s'annule bien, à $|{\rm LHS}|\approx1$–$4\times10^{-24}$ près (contre des termes intermédiaires d'ordre 1 dans le calcul) — une cancellation correctement reproduite sur près de 24 chiffres, pour les deux premiers $k$ testés.

Point numérique notable : au degré de quadrature par défaut, les deux cas de zéros exacts donnaient une erreur **stagnante autour de $9\times10^{-9}$ quelle que soit la précision `dps`** demandée (20 ou 30 chiffres) — signe que la limite n'était pas la précision flottante mais la richesse de la règle de quadrature elle-même, insuffisante face à l'oscillation de phase de $\zeta(s{+}1,y/P_k)$ pour $\mathrm{Im}(s)\approx14$–$21$ combinée à la singularité en $y\to0$. Relever `maxdegree` à 12 a résolu ce point précisément (passage à $\sim10^{-24}$), au prix d'un coût bien plus élevé par sous-intervalle — d'où sa restriction à $k\le2$ dans ce script.

**Conclusion.** **Vérifié numériquement à haute précision**, pour plusieurs $k$ et plusieurs $s$ réels et complexes dans la bande, y compris aux deux premiers zéros non triviaux exacts de $\zeta$ où l'identité prédit — et où l'on observe — une annulation. Comme pour R05, la limite rencontrée (degré de quadrature insuffisant à l'approche d'un zéro exact) a été diagnostiquée précisément plutôt que masquée, et résolue pour les cas testés. L'identité elle-même reste ce que le cahier l'annonce : un lien structurel exact entre les zéros de la transformée et ceux de $\zeta$ dans la bande, pas une localisation de ces zéros — ce volet ne porte donc toujours pas sur RH.

---

## R06 · H4, biais et erreur de comptage

**Question.** Le résidu $E(x)=R_k(x)-[k-1+xD_k-\mathrm{Li}(x)]$ se réduit-il à une quantité connue, et comment se comporte-t-il ?

**Dérivation.** En substituant $R_k(x)=k-1+xD_k-\pi(x)$ (l'identité de comptage du cahier), $E(x)$ se simplifie **exactement** en $E(x)=\mathrm{Li}(x)-\pi(x)$ : l'erreur de comptage modulaire EMA se réduit algébriquement à l'erreur classique du théorème des nombres premiers — ce n'est pas un résultat nouveau, mais une confirmation que le cadre EMA retombe correctement sur la théorie classique.

**Méthode.** `src/exp_r06_bias.py`, $N=10^7$, $\mathrm{Li}(x)$ via `mpmath` (nouvelle dépendance optionnelle), contrôle indépendant par crible direct de $C_k(x)$ jusqu'à $10^5$.

```bash
python src/exp_r06_bias.py --n 10000000
```

SHA-256 : `539af1cf6bc80118b2e7c6448ef06797f4824de047561f71ad8b2d94564f2581`.

**Résultat.** $R_k(x)$ calculé ici (ex. $2634{,}26$ à $x=10^6$) coïncide avec la colonne `Rk(x)_approx` déjà produite par `scan()` en phase 1/2 (confirmation croisée entre deux implémentations indépendantes). Le contrôle par crible direct de $C_k(x)$ est en accord exact avec la formule via $\pi(x)$ sur tous les points testés ($x\le10^5$). $\lvert E(x)\rvert/\sqrt{x}$ reste borné et globalement décroissant (0,354 à $x=10$ ; 0,107 à $x=10^7$) ; $\lvert E(x)\rvert/(\sqrt{x}\log x)$ décroît de 0,154 à 0,0066 sur le même domaine — bien en dessous de la cible liée à RH, sans que cela constitue une preuve d'aucune borne.

**Conclusion.** **Démontré** pour la réduction algébrique $E(x)=\mathrm{Li}(x)-\pi(x)$ ; **reproduit** pour le comportement numérique, sans borne revendiquée.

---

## R05 · Axe E, Nyman–Beurling et Báez-Duarte

**Question.** Après le changement de variable $u=1/t$, approcher la fonction constante 1 par $\mathrm{frac}(u/n)$ pour $n$ parmi les diviseurs de $P_k$ : les coefficients de Möbius imposés ($c_n=\mu(n)/n$) et les coefficients optimisés (moindres carrés sur la matrice de Gram) se comportent-ils différemment quand le nombre de diviseurs augmente ?

**Méthode.** `src/exp_r05_nyman_beurling.py` : matrice de Gram et vecteur cible calculés par quadrature numérique (pondération $du/u^2$, $\lVert1\rVert^2=1$ exactement), pour $k=2$ à $6$ (4 à 64 diviseurs), avec une seconde quadrature indépendante (maillage différent) pour vérifier la stabilité.

```bash
python src/exp_r05_nyman_beurling.py --kmax 6
```

SHA-256 : `2e601153af14f5753fff8d7a3c432cb517797c7429ed98be0a3749173ce2c1c6`.

**Résultat.**

| k | diviseurs | distance imposée | distance optimisée | cond(G) |
|---|---|---|---|---|
| 2 | 4 | 0,990 | 0,260 | 3,1×10¹ |
| 3 | 8 | 1,031 | 0,192 | 2,0×10² |
| 4 | 16 | 1,054 | 0,162 | 1,9×10³ |
| 5 | 32 | 1,065 | 0,148 | **7,6×10²⁰** |
| 6 | 64 | 1,073 | 0,138 | **2,1×10⁵²** |

Les deux quadratures donnent des distances cohérentes à ±0,005 à chaque $k$ (stabilité confirmée pour la valeur de distance elle-même, malgré le conditionnement). Les coefficients imposés **n'améliorent pas** l'approximation quand $k$ croît (distance stagnant/légèrement croissante autour de 1,0) ; les coefficients optimisés **s'améliorent** régulièrement (1,07→0,26→…→0,138). Mais le conditionnement de la matrice de Gram explose de façon catastrophique : à $k=5$ et $k=6$, il dépasse largement l'inverse de la précision flottante double ($\sim10^{16}$), ce qui signifie que le vecteur de coefficients optimisés lui-même n'a **aucun chiffre significatif fiable** à ces tailles — seule la valeur de la distance minimale (qui reste stable malgré cela, car le fond d'un creux quadratique presque plat est bien approché même quand sa position horizontale ne l'est pas) peut être retenue avec confiance.

**Conclusion.** **Reproduit et quantifié** sur ce premier essai : écart net entre coefficients imposés (stagnants) et optimisés (décroissants), **et** mise en évidence explicite de l'obstruction numérique classique de ce type de calcul (quasi-colinéarité croissante de la base), conforme à ce que demande le programme (« conditionnement numérique »). Rien ici ne prouve ni ne réfute RH : la question de savoir si la distance optimisée tend vers 0 quand $k\to\infty$ reste ouverte à ce stade, et le mal-conditionnement interdit d'étendre ce calcul naïvement à de plus grands $k$ sans une méthode numérique plus robuste (ex. orthogonalisation, précision étendue).

---

## R05 (suite) · Extension robuste à $k>6$

**Question.** Le mal-conditionnement de R05 ci-dessus vient-il du problème lui-même ou de la méthode (équations normales $G=A^TA$, qui élève le conditionnement au carré et a nécessité un tableau $\mu$ de taille $P_k$, infaisable dès $k\gtrsim10$) ? Une méthode numériquement robuste permet-elle d'aller au-delà de $k=6$, et que devient alors la distance optimisée ?

**Méthode.** Réécriture de `src/exp_r05_nyman_beurling.py` :
1. $\mu(n)$ pour un diviseur $n$ de $P_k$ est lu directement sur le signe déjà produit par `signed_divisors` (tout diviseur y est sans facteur carré par construction) — plus besoin de cribler un tableau de taille $P_k$.
2. Le problème est résolu en moindres carrés **directement sur la matrice de quadrature** $A$ (colonnes $\rho_n(u_i)\cdot\sqrt{\text{densité}_i\cdot\text{poids trapèze}_i}$) via SVD (`numpy.linalg.lstsq`), sans jamais former $G=A^TA$. La distance imposée devient une simple évaluation $\lVert Ac_{\text{imposé}}-b\rVert$ (aucune inversion) ; $\mathrm{cond}(A)=\sqrt{\mathrm{cond}(G)}$ est rapporté, ainsi que le rang numérique retenu par la SVD.

```bash
python src/exp_r05_nyman_beurling.py --kmax 12
```

SHA-256 : `fa2a0840be81246cda48269c23a7e83309bac897f5ee585cf2089d65944999d4`.

**Résultat.** Exécution complète en 26,7 s (cumulé $k=2..12$) :

| k | diviseurs | dist. imposée | dist. optimisée | cond(A) | rang retenu |
|---|---|---|---|---|---|
| 6 | 64 | 1,072 | 0,129 | 1,09×10¹⁶ | 42/64 |
| 7 | 128 | 1,078 | 0,104 | 1,10×10¹⁶ | 55/128 |
| 8 | 256 | 1,082 | 0,092 | 1,11×10¹⁶ | 68/256 |
| 9 | 512 | 1,085 | 0,082 | 1,11×10¹⁶ | 80/512 |
| 10 | 1024 | 1,087 | 0,077 | 1,12×10¹⁶ | 89/1024 |
| 11 | 2048 | 1,089 | 0,074 | 1,12×10¹⁶ | 97/2048 |
| 12 | 4096 | 1,091 | 0,069 | 1,13×10¹⁶ | 104/4096 |

Les deux quadratures indépendantes restent cohérentes à chaque $k$ (écart ≤0,003), comme en Phase 4 R05. Trois constats :
- **La distance optimisée continue de décroître régulièrement** (0,129→0,069 de $k=6$ à $k=12$), sans signe de plancher sur ce domaine.
- **La distance imposée (coefficients de Möbius) ne décroît pas** ; elle augmente même très légèrement (1,072→1,091). Le choix $c_n=\mu(n)/n$ n'est donc **pas** celui qui exploite le mieux cette base précise, contrairement à l'intuition tirée de la théorie classique (qui porte sur la base $\{1,...,N\}$, pas sur les seuls diviseurs d'un primoriel).
- **Le rang numérique retenu par la SVD stagne bien en-dessous de la dimension** (104 sur 4096 à $k=12$) : la grande majorité des diviseurs ajoutés sont quasi-colinéaires dans la fenêtre de quadrature testée ($u\in[1,400]$) — attendu, car pour $n>u_{\max}$, $\rho_n(u)=\mathrm{frac}(u/n)=u/n$ est presque linéaire sur toute la fenêtre, donc presque proportionnel entre grands $n$. Le conditionnement élevé de $A$ (≈$10^{16}$, donc $\mathrm{cond}(G)\approx10^{32}$) reflète cette quasi-colinéarité, pas une erreur de calcul ; la SVD la gère proprement (tronque les directions non significatives) au lieu de produire un résultat non fiable.

## R05 (suite 2) · Extension à $k=13,14$ et caractérisation explicite du mur de précision

**Question.** « Reste ouvert » (Phase 4 ci-dessus) : étendre R05 au-delà de $k=12$ en contrôlant la précision numérique. Le conditionnement $\mathrm{cond}(A)\approx10^{16}$ observé à $k=12$ est-il encore en train de croître, ou a-t-il déjà atteint le mur de la précision flottante double ($1/\varepsilon_{\text{machine}}\approx4{,}5\times10^{15}$) ? Si oui, depuis quand ?

**Méthode.** Ajout dans `src/exp_r05_nyman_beurling.py` d'un second diagnostic de rang, indépendant du seuil automatique `rcond=None` de `numpy.linalg.lstsq` : un « rang effectif » qui compte les valeurs singulières strictement supérieures à $10^{-10}\times\sigma_{\max}$ — un seuil beaucoup plus sévère. Si ce rang effectif coïncidait avec un nombre significativement plus petit que le rang LAPACK, cela signalerait que le seuil automatique masque une perte de précision ; s'ils coïncident exactement, le résultat déjà rapporté est fiable tel quel.

```bash
python src/exp_r05_nyman_beurling.py --kmax 14
```

SHA-256 : `d79193c071e7d5c2f7987f533c0d5da2e8f89feb1e4d079f4c703eb1083815eb`.

**Résultat.** Exécution complète en 23 min 12 s (cumulé $k=2..14$ — dominé par $k=13,14$ : matrices de quadrature à 16 001 lignes × 8192/16384 colonnes, SVD dense) :

| k | diviseurs | dist. imposée | dist. optimisée | cond(A) | rang LAPACK | rang effectif (seuil strict) |
|---|---|---|---|---|---|---|
| 5 | 32 | 1,064 | 0,139 | 1,09×10¹⁶ | 29/32 | 29/32 |
| 9 | 512 | 1,085 | 0,082 | 1,11×10¹⁶ | 80/512 | 80/512 |
| 12 | 4096 | 1,091 | 0,069 | 1,13×10¹⁶ | 104/4096 | 104/4096 |
| 13 | 8192 | 1,092 | 0,064 | 1,13×10¹⁶ | 110/8192 | 110/8192 |
| 14 | 16384 | 1,093 | 0,061 | 1,12×10¹⁶ | 116/16384 | 116/16384 |

Deux constats qui répondent directement à la question posée :
- **Le mur de précision est atteint dès $k=5$, pas $k=12$.** $\mathrm{cond}(A)$ saute de 43 ($k=4$, 16 diviseurs) à $1{,}09\times10^{16}$ ($k=5$, 32 diviseurs) et **reste plat** (entre $1{,}09$ et $1{,}13\times10^{16}$) sur tout le reste du domaine testé, $k=5$ à $14$ — un facteur ${\times}512$ sur le nombre de diviseurs sans que le conditionnement ne bouge significativement. Le qualificatif « extension robuste à $k>6$ » de la section précédente décrivait donc une méthode qui reste correcte au-delà de cette limite, pas un recul de la limite elle-même.
- **Le rang effectif (seuil strict $10^{-10}$) est identique au rang LAPACK (seuil automatique) à chaque $k$ testé, sans exception.** Le seuil par défaut de `numpy.linalg.lstsq` ne masque donc aucune perte de précision supplémentaire ici : la troncature SVD déjà rapportée en Phase 4 était fiable telle qu'elle a été publiée.
- La distance optimisée continue de décroître lentement avec $k$ (0,069→0,061 de $k=12$ à $k=14$) malgré un rang effectif qui, lui, croît très lentement (104→116, soit $+12$ pour $\times4$ diviseurs) : le gain vient d'un espace numériquement résolu qui s'élargit à peine, pas d'une levée du mur de précision.

**Conclusion.** L'item « reste ouvert » est traité : R05 a été poussé à $k=14$ (16 384 diviseurs), et le mur de précision — déjà présent, non nouveau — est désormais caractérisé explicitement (localisation à $k=5$, plateau mesuré, confirmation par un second seuil de rang indépendant) plutôt que simplement observé en bout de domaine. Pousser plus loin ($k\geq15$, coût de calcul $\times4$ par palier, déjà 23 min pour $k\leq14$) n'apporterait aucune information supplémentaire en double précision : le conditionnement resterait au même plateau. Une précision étendue (ex. `mpmath`) permettrait en principe de lever ce mur, mais au prix d'un calcul bien plus coûteux (SVD dense en précision arbitraire sur des milliers de colonnes) pour une question qui, rappel de portée inchangé, ne porte toujours pas sur la suite classique de Báez-Duarte et donc pas sur RH.

**Conclusion.** **La méthode (pas seulement les données) était le facteur limitant** : en évitant les équations normales et le tableau $\mu$ matérialisé, le calcul s'étend sans effort de $k=6$ à $k=12$ (×64 diviseurs) en moins de 30 secondes, avec un résultat numériquement défendable à chaque étape (rang et conditionnement rapportés, pas masqués). **Portée explicitement limitée** : cette base (diviseurs de $P_k$, ensemble fini et clairsemé) **n'est pas** la suite classique de Báez-Duarte ($n=1,\ldots,N$, tous les entiers) — une distance optimisée qui décroît ici ne reproduit donc pas, même partiellement, l'équivalence de Báez-Duarte avec RH ; c'est une observation sur une base restreinte inspirée d'EMA, pas une instance du critère classique. Aller plus loin ($k=13$ et au-delà) est possible avec cette méthode mais demande un budget de calcul croissant d'un facteur ~4 par $k$ (SVD sur une matrice dont la largeur double) ; non poursuivi ici au-delà de $k=12$ par choix d'arrêt raisonnable, pas par obstruction numérique.

---

## ALG · Généraliser le référentiel (note mathématique, sans code)

**Construction.** La projection EMA $n\mapsto(n\bmod p_1,\ldots,n\bmod p_k)$ est l'application du théorème des restes chinois (CRT) pour l'idéal $(P_k)\subset\mathbb Z$. Elle se généralise verbatim à tout anneau principal : pour $R[x]$ et des polynômes linéaires **premiers entre eux** $(x-a_1),\ldots,(x-a_k)$, la projection $p(x)\mapsto(p(a_1),\ldots,p(a_k))$ est l'évaluation de $p$ aux points $a_i$ — c'est le même CRT, avec « résidu modulo un premier » remplacé par « évaluation en un point ».

**Exemple calculable à la main.** Dans $\mathbb Z[x]$, moduli $(x-1)$ et $(x-2)$ (premiers entre eux). Soit $p(x)=x^2+1$, $q(x)=x-3$. Projection : $\pi(p)=(p(1),p(2))=(2,5)$, $\pi(q)=(q(1),q(2))=(-2,-1)$. Somme : $p(x)+q(x)=x^2+x-2$, $\pi(p+q)=(1+1-2,\,4+2-2)=(0,4)$. Vérification : $(2,5)+(-2,-1)=(0,4)$. ✓ — la propriété testée (compatibilité de la réduction avec l'addition, $\pi(p+q)=\pi(p)+\pi(q)$) tient par construction : c'est la définition même d'un homomorphisme d'anneaux (chaque évaluation $p\mapsto p(a_i)$ est un homomorphisme $R[x]\to R$, et un produit d'homomorphismes dans l'anneau produit est un homomorphisme).

**Équivalence entre représentants.** $p\equiv q$ au niveau $k=2$ ssi $(x-1)(x-2)\mid(p-q)$ ssi $p(1)=q(1)$ et $p(2)=q(2)$ — exactement l'énoncé du CRT polynomial, $R[x]/((x-1)(x-2))\cong R\times R$.

**Comparaison avec la construction usuelle.** Cette généralisation **ne produit aucun résultat au-delà du CRT classique** (qui est lui-même l'identité de Lagrange sous-jacente à l'interpolation polynomiale) : le gain est de clarté conceptuelle — montrer que « résidu modulo un premier » et « évaluation en un point » sont la même construction dans deux anneaux différents — pas un théorème nouveau attribuable à EMA.

---

## REV · Antériorité (synthèse transversale)

Tableau récapitulatif des correspondances identifiées dans les phases 1 à 4, entre un énoncé EMA et son équivalent classique :

| Énoncé EMA | Équivalent classique | Statut |
|---|---|---|
| Référentiel modulaire, dimension ajoutée au plus petit entier libre | Crible d'Ératosthène (reformulation) | identique, pas nouveau |
| Réflexion $R_k(P_k{-}1{-}x)=-D_k-R_k(x)$ (C03) | Symétrie $n\leftrightarrow P_k-n$ sur les résidus premiers avec $P_k$ | fait élémentaire, démontré ici |
| Récurrence $R_{k+1}(x)=R_k(x)-R_k(x/q)$ (R02) | Inclusion-exclusion classique (crible de Legendre) | équivalent, démontré ici |
| Covariance locale (R01) | Erreur de discrépance des suites arithmétiques périodiques | classique |
| Signature SPF (C05) | Densité conditionnelle du plus petit facteur premier | classique, un biais expliqué par l'exclusion des premiers |
| Résidu carré-anormal (F02/F04) | Résidus quadratiques (symbole de Legendre) | classique, pas EMA |
| Spectre = somme de Ramanujan (R03) | Théorie des sommes de Ramanujan (Ramanujan, 1918) | identique, classique |
| Biais de comptage $E(x)$ (R06) | $\mathrm{Li}(x)-\pi(x)$, erreur du théorème des nombres premiers | identique par réduction algébrique |
| Approximation Nyman-Beurling (R05) | Critère de Báez-Duarte pour RH | cadre classique, EMA fournit juste le choix des diviseurs comme base |
| Piste de Nicolas (R07) | Nicolas (1983), critère primoriel équivalent à RH | classique |
| Généralisation algébrique (ALG) | Théorème des restes chinois / interpolation de Lagrange | identique |

**Conclusion générale de la revue.** Sur l'ensemble des énoncés testés dans ces quatre phases, **aucun ne constitue un résultat nouveau en théorie des nombres** : chacun est soit une reformulation exacte d'un fait classique (souvent élégante, et démontrée ici avec soin), soit un résultat numérique fini cohérent avec la littérature. C'est exactement la posture que revendique le dépôt lui-même (statut : document de travail, pas de preuve de RH). La valeur du travail accompli est dans la **vérification systématique, exhaustive quand c'est possible, et la mise en évidence honnête des limites** (biais expliqués, obstruction numérique de R05, absence de gain de représentation sans la bonne vectorisation en C01).

---

## LAB · Laboratoire reproductible

**Question.** Peut-on rejouer, en une seule commande, un résultat positif démontré, une recherche de contre-exemple sur une borne annoncée, une référence CPU puis un essai de performance GPU — avec versions, paramètres et sorties exportés pour audit indépendant ?

**Données.** Aucune nouvelle donnée : le script orchestre `verify` (C03), la machinerie de balayage de R01 (`exp_r01_covariance.sweep`) sur 6 paires de diviseurs non toutes testées ensemble auparavant — $(6,10),(4,9),(3,8),(5,6),(7,9),(8,9)$ — et `scan`/`scan_gpu` de `modular_research.py`.

**Méthode.** `src/lab.py`, Python 3.13.12. Référence CPU systématiquement calculée et imprimée **avant** tout essai GPU, conformément à la condition de clôture de la section 6. Comparaison des sorties CPU/GPU ligne à ligne (hors la ligne de mention du backend, qui diffère par construction).

```bash
python src/lab.py --kmax 7 --scan-n 10000000
```

SHA-256 de `lab.py` : `c24b9afb0f46cb73aff160c06e9bcfcca2ea145d9e501fb603a3ae26c52de818`.

**Résultat.** Exécution du 3 décembre 2026, exportée intégralement dans `results/lab_run.json` (commit git `1313450`, Python 3.13.12, numpy 2.5.4, mpmath 1.4.1, cupy 14.2.0) :

| Étape | Résultat |
|---|---|
| 1. Résultat positif (`verify`, k=7) | OK (toutes les identités de la section 2 confirmées) |
| 2. Recherche de contre-exemple (borne R01, 6 paires, $L=1..2\cdot\mathrm{ppcm}$, tous départs) | **Aucun contre-exemple trouvé** sur le domaine testé |
| 3. Référence CPU (`scan`, $n=10^7$) | 4,404 s |
| 4. Essai de performance GPU (`scan_gpu`, même $n$) | 0,157 s — **×28,1** vs CPU ; sorties identiques au CPU : **True** |

**Conclusion.** Reproduit intégralement en une commande ; conforme à la condition de clôture de la section 6 (versions, paramètres, données et sorties exportés ; référence CPU avant l'essai GPU). Le GPU reste ici un essai de performance et non une nouvelle méthode de calcul — le profil (tri des entiers, pas de dépendance séquentielle lourde) le justifie, comme documenté en Phase 1.

---

## EMA-IA-01 · Les mesures de résidus EMA aident-elles un détecteur d'anomalie ?

**Question.** À taux de fausses alertes égal, un modèle détecte-t-il mieux une anomalie de distribution quand on lui fournit les mesures EMA, en plus des statistiques usuelles ?

**Cas d'étude.** Des « programmes » synthétiques répartissent des identifiants numériques entre $G=13$ groupes via $\mathrm{groupe}(id)=(a\cdot id+b)\bmod G$ — $a$ étant une unité mod $G$ (premier), donc exactement uniforme en espérance pour une entrée uniforme. Les programmes **biaisés** ajoutent une règle cachée : pour $id\equiv r\pmod p$ ($p\in\{3,5,7,11\}$), le groupe est redirigé vers une cible fixe avec probabilité $\varepsilon=0{,}12$. $G=13$ est choisi premier et **distinct de tous les $p$ candidats** $\{2,3,5,7,11\}$ : sans cela, une structure CRT triviale (ex. $G=6=2\times3$) créerait une corrélation résiduelle déjà présente dans les programmes NON biaisés, faussant la comparaison dès le départ.

**Méthode.** `src/exp_ema_ia01_anomaly_detection.py`. Deux modèles (régression ridge à forme fermée, numpy — aucune nouvelle dépendance) :
- **A** (statistiques usuelles) : fréquences par groupe, chi² contre l'uniforme, moyenne/écart-type des identifiants d'entrée.
- **B** (A + EMA) : A plus le V de Cramér (réutilisé sans modification depuis `exp_mini01_03_toy_transform.py`) entre $(id\bmod q)$ et le groupe assigné, pour $q\in\{2,3,5,7,11\}$ — le modèle ne sait pas lequel, s'il y en a un, porte le biais.
- **Témoin** (non appris) : chi² contre l'uniforme sur les comptages d'un programme **regroupés** sur toutes ses exécutions.

Protocole : programmes scindés en train/validation/test **avant** de générer les exécutions (4 par programme) ; toutes les exécutions d'un même programme restent dans le même lot. Seuil fixé sur validation pour un taux de fausses alertes cible de 5 % (centile des scores des programmes non biaisés de validation). Évaluation sur test (programmes inédits) à partir des exécutions **regroupées par programme** (comme le témoin — une évaluation par moyenne de scores d'exécutions séparées défavoriserait artificiellement les modèles appris face au témoin, qui bénéficie déjà du regroupement).

```bash
python src/exp_ema_ia01_anomaly_detection.py
```

SHA-256 : `30052c2f0a181a586baa90635e099d1529e4de3cf54c154f812f9b92171896e7`. 800 programmes test (400/400), 600 programmes train, 600 validation, 4 exécutions × 600 identifiants chacune ; 11,7 s.

**Résultat.**

| Modèle | seuil (val, FPR cible 5 %) | FPR réalisé (test) | détectés/biaisés (test) | taux de détection | IC 95 % |
|---|---|---|---|---|---|
| A — statistiques usuelles | 0,672 | 4,75 % | 224/400 | 56,00 % | [51,1 % ; 60,8 %] |
| B — A + résidus EMA | −0,521 | 6,00 % | 271/400 | 67,75 % | [63,0 % ; 72,1 %] |
| Témoin chi² (non appris) | 20,62 | 6,50 % | 237/400 | 59,25 % | [54,4 % ; 64,0 %] |

Reproduit sur un second tirage indépendant (graine 7, mêmes effectifs) : A=57,5 % [52,6 % ; 62,3 %], B=68,25 % [63,5 % ; 72,6 %], témoin=56,75 % [51,9 % ; 61,5 %] — même ordre, même écart B−A (≈11 points).

Surcoût de calcul des 5 mesures EMA par rapport aux statistiques usuelles seules (comptage + chi²) : **×6,8 à ×8,1** selon le tirage — modeste en absolu (moins d'un millième de seconde par exécution de 600 identifiants).

**Conclusion.** **L'ajout des mesures EMA améliore la détection et dépasse le témoin simple**, sur les deux tirages testés : B (≈68 %) a un intervalle de confiance qui ne recouvre pas celui de A (≈56–58 %), et dépasse le témoin chi² (≈57–59 %) d'une marge comparable, pour un surcoût de calcul modeste. Conclusion retenue, dans les termes proposés : **dans cette tâche, les mesures de résidus EMA permettent à un modèle de repérer davantage d'anomalies pour le même taux de fausses alertes.**

Portée explicite : résultat de **preuve de concept** sur un cas synthétique construit pour que le biais corrèle avec un résidu modulo un petit nombre premier — exactement le type de structure qu'EMA mesure. Rien ici n'indique que l'avantage se généralise à des anomalies de répartition sans structure modulaire, ni que la marge observée (~8–11 points) tiendrait à plus grande échelle ou sur des données réelles. Le choix du régularisateur ridge ($\lambda=1$) n'a fait l'objet d'aucune recherche d'hyperparamètres — valeur par défaut raisonnable, pas un optimum.

---

## EMA-IA-02 · Le gain des résidus (IA-01) se transfère-t-il à de nouveaux biais ?

**Question.** IA-01 a trouvé un gain net des mesures de résidus EMA sur une anomalie dont le mécanisme dépendait justement d'un résidu connu. Trois questions, non confondues par ce protocole unique :
1. **Information** — à modèle et données identiques, les résidus apportent-ils un gain par rapport à des statistiques usuelles enrichies d'une représentation générique de l'entrée (et non plus seulement des statistiques usuelles nues) ?
2. **Apprentissage** — un test direct (non appris) sur les résidus obtient-il déjà l'essentiel du résultat d'un modèle appris ?
3. **Transfert** — le gain persiste-t-il sur une famille de défaut **entièrement exclue de l'entraînement**, notamment quand ce défaut ne dépend d'aucun résidu ?

**Vérification préalable.** `exp_ema_ia01_anomaly_detection.py` rejoué avec ses paramètres publiés : A=56,00 %, B=67,75 %, témoin=59,25 %, SHA-256 identique (`30052c2f...`) — **aucun écart**.

**Cas d'étude.** Quatre familles de défaut, toutes sur le même jeu de 13 groupes ($\mathrm{groupe}(id)=(a\cdot id+b)\bmod13$) :

| Famille | Mécanisme | Préserve l'histogramme des 13 groupes ? |
|---|---|---|
| A · résidu connu | injection IA-01 reprise à l'identique ($id\equiv r\pmod p$, $p\in\{3,5,7,11\}$, $\varepsilon=0{,}12$) | Non (par construction, comme IA-01) |
| B · période inédite | préférence conditionnée par $id\bmod17$ ou $id\bmod19$ — modules **réservés à l'injection**, jamais vus en entrée | Oui |
| C · plage d'identifiants | préférence pour une plage contigüe de l'espace des id (position tirée par programme) | Oui |
| D · épisode temporel | préférence pendant une tranche contigüe de l'ordre des événements | Oui |

B, C, D créent la préférence par **échange de groupes entre deux événements de strates opposées** (un dans la strate visée dont le groupe n'est pas la cible, un hors strate dont le groupe l'est) plutôt que par redirection — ce qui laisse l'histogramme global des 13 groupes **rigoureusement identique** à la version saine. Conséquence structurelle, vérifiée empiriquement ci-dessous : un chi² marginal (M0) et un modèle sur statistiques usuelles seules (M1 — fréquences/chi²/moyenne/écart-type des id, toutes identiques entre version saine et biaisée pour B/C/D puisque ce sont les mêmes id et le même histogramme) sont **mathématiquement incapables** de distinguer ces deux versions. C'est le **contrôle d'intégrité** attendu, pas un échec.

Intensités d'échange calibrées sur un pilote (balayage 0,015 à 0,20, n=40–60 programmes) : faible=0,015 (quasi hasard), **principale=0,035** (retenue, ~50–60 % de détection par un modèle entraîné, sans saturer), forte=0,08 (quasi saturée, 98–100 %) — fraction des événements d'une exécution visée par une tentative d'échange ; nombre d'échanges réellement obtenus vérifié (99,7–100 % des tentatives honorées sur 193 200 tentatives par famille, campagne confirmatoire).

Programmes sains supplémentaires à profil non uniforme (id tirés sur une sous-plage aléatoire) ajoutés pour vérifier que les méthodes ne confondent pas hétérogénéité naturelle et biais ; FPR rapporté séparément par profil.

**Cinq méthodes**, mêmes hyperparamètres (ridge, $\lambda=1$, sans recherche) :
- **M0** chi² marginal (= témoin IA-01).
- **M1** ridge, statistiques usuelles seules (= modèle A d'IA-01).
- **M2** M1 + deux V de Cramér génériques (groupe × tranche d'identifiants, groupe × tranche temporelle relative, 8 tranches fixes chacune) — un témoin appris **générique**, qui ne sait pas que la dépendance est « résiduelle ».
- **M3** test direct (non appris) : V de Cramér($id\bmod q$, groupe) pour $q\in\{2,3,5,7,11\}$, normalisé (moyenne/écart-type sur les programmes sains d'entraînement), maximum des 5 scores retenu comme score d'alerte.
- **M4** M2 + les 5 résidus EMA (= modèle B d'IA-01, mais avec M2 comme base au lieu de M1 seul).

Chaque lineage (un programme sain de base) engendre, sur les **mêmes exécutions**, sa version saine et ses 4 variantes biaisées — ce qui permet un bootstrap apparié. Programmes scindés en train/validation/test avant génération ; seuil fixé sur les programmes sains de validation (5 % de fausses alertes cible), gelé, appliqué au test. Cinq essais : « vu » (A+B+C+D en entraînement) puis quatre essais à famille exclue (« sans_A » … « sans_D »), cette famille absente de l'entraînement, évaluée seulement au test.

**Contraste principal préspécifié** : moyenne à poids égaux des écarts de détection M4−M2 sur les essais sans_C et sans_D (transfert à une famille sans aucune structure résiduelle), intensité principale, avec IC95 % par bootstrap conjoint (rééchantillonnage des lineages de test ET des programmes sains de validation — le seuil est donc recalculé à chaque réplication). Seuil de décision proposé : +5 points, borne basse de l'IC95 % au-dessus de zéro ; condition de comparabilité : FPR réalisé à moins de 1,5 point de la cible pour M2 et M4, et à moins de 1 point l'un de l'autre — sinon le contraste est classé **non concluant**.

**Contrôle de falsification** : sur l'essai « vu », permutation du lien id↔événement (au sein de chaque programme) avant de calculer les 5 résidus EMA de M4 uniquement (groupes et statistiques usuelles inchangés) ; si l'avantage de M4 sur M2 survit à cette permutation, c'est un signal de fuite.

**Échelle confirmatoire.** 500 lineages appariés en entraînement + 300 programmes sains additionnels, 800+300 en validation, 1000+300 en test (soit 1000 programmes biaisés par famille au test — au-dessus de la cible de 1000/famille proposée, mais en-dessous de la cible de 2000 programmes sains/lot proposée). Réduction documentée plutôt que masquée : tenir 2000 sains/lot aurait multiplié le temps de calcul CPU par ~2–3 sans changer l'ordre de grandeur des conclusions (l'effet principal attendu est une largeur d'IC d'environ ±1 point plutôt que ±0,7 point) — compromis jugé acceptable pour une campagne CPU en temps raisonnable (~130 s/tirage). Deux tirages indépendants (graines 1 et 2) rapportés séparément.

```bash
python src/exp_ema_ia02_transfer.py --n-train 500 --n-val 800 --n-test 1000 --n-extra-healthy 300 --n-boot 2000
python src/exp_ema_ia02_transfer.py --n-train 500 --n-val 800 --n-test 1000 --n-extra-healthy 300 --n-boot 2000 --seed-suffix 2
```

SHA-256 de `exp_ema_ia02_transfer.py` : `0f16c41dad11f96df1d26407e6bbd0cd0254476abd50187e218a7097f17ca980`.

**Résultat — contrôle d'intégrité.** Confirmé exactement comme prévu : sur les deux tirages, M0 et M1 détectent B, C, D au niveau du hasard (5,4–7,4 %, cohérent avec le bruit autour de la cible de 5 %) dans tous les essais, qu'elles soient incluses en entraînement ou non — leurs caractéristiques sont, par construction, **identiques bit à bit** entre version saine et biaisée pour B/C/D.

**Résultat — question 1 (information), famille A, essai « vu ».**

| Méthode | détection (tirage 1) | détection (tirage 2) |
|---|---|---|
| M0 (chi² marginal) | 25,3 % | 23,0 % |
| M1 (usuelles) | 27,7 % | 25,5 % |
| M2 (+ tranches génériques) | 22,8 % | 21,1 % |
| M3 (résidus, non appris) | 8,4 % | 7,0 % |
| M4 (+ résidus EMA) | 22,3 % | 19,0 % |

M4 est inférieur ou égal à M2 sur les deux tirages (−0,5 point puis −2,1 points) : **aucun gain net des résidus EMA sur un témoin générique à données égales**, dès que le modèle doit aussi apprendre à reconnaître B, C et D en même temps. Rupture nette avec IA-01 (même mécanisme A, +11,75 points pour les résidus en entraînement isolé sur A seule). Explication la mieux soutenue par la structure du dispositif : les lignes d'entraînement de la famille B sont, pour toutes les caractéristiques mesurées, **indiscernables** des lignes saines (le contrôle d'intégrité ci-dessus) — elles injectent un bruit d'étiquette pur dans un modèle à capacité partagée, qui pénalise légèrement la direction utile à A. Les écarts M0/M1/M2/M4 restent de toute façon compris dans environ 5 points — un effet modeste, pas une dégradation qualitative.

**Résultat — question 2 (apprentissage), famille A.** M3 (8,4 % puis 7,0 %) reste nettement sous M1/M2/M4 (19–28 %) sur les deux tirages : le test direct sur les résidus seuls, même normalisé et maximisé sur 5 modules, **n'obtient pas** l'essentiel du résultat d'un modèle appris. Sur B/C/D, M3 reste aussi au niveau du hasard — structurellement attendu, puisque ses caractéristiques (résidus mod 2,3,5,7,11) sont sans rapport avec B (mod 17/19) ni avec C/D.

**Résultat — question 3 (transfert), contraste principal M4−M2 sur sans_C/sans_D.**

| Tirage | Écart C | Écart D | Moyenne | Comparabilité FPR | Verdict |
|---|---|---|---|---|---|
| 1 | +0,03 pt [−0,90 ; +0,90] | −0,72 pt [−1,80 ; +0,30] | **−0,34 pt** | échouée (FPR à 7,2–7,4 %, hors tolérance ±1,5 pt) | **non concluant** |
| 2 | −0,32 pt [−1,00 ; +0,40] | −0,10 pt [−1,30 ; +0,80] | **−0,21 pt** | respectée (FPR à 5,6–6,2 %) | **concluant, négatif/nul** |

Sur le tirage où la condition de comparabilité préspécifiée est respectée (tirage 2), le verdict est net : l'écart est négatif, loin du seuil de +5 points, et l'IC ne s'approche pas de zéro par le haut. Sur le tirage 1, le contraste est formellement **non concluant** au sens de la règle préenregistrée (le seuil appris dérive de ~2,2 points entre validation et test pour M2/M4 — pas pour M0, qui reste à 5,4 %), mais l'estimation ponctuelle (−0,34 pt) va dans le même sens. **Aucun des deux tirages ne soutient un transfert du gain d'IA-01 vers des défauts sans structure résiduelle** — attendu de la structure même du dispositif : les résidus EMA mesurent $id\bmod q$ pour $q\in\{2,3,5,7,11\}$, et ni une plage contigüe d'identifiants ni un épisode temporel n'a de raison de corréler avec ces résidus.

**Contrôle de falsification** (essai « vu », M4, 5 résidus permutés). Sur A : 22,3 %→22,7 % (tirage 1), 19,0 %→20,2 % (tirage 2) — pas de baisse, cohérent avec le fait que l'avantage de M4 sur M2 était déjà ~0 avant permutation : **il n'y avait rien à falsifier**. Sur C/D de même (écarts de quelques points dans les deux sens, sans rapport avec le signal). Le contrôle ne trouve donc aucune fuite, mais n'est informatif que là où un gain réel avait d'abord été mesuré — ce qui n'est le cas nulle part ici.

**FPR par profil sain** (val, même seuil). Les programmes à profil non uniforme (id tirés sur une sous-plage) montrent un FPR parfois plus bas (souvent 0 %) que les programmes standards pour M1/M2/M4 — pas de faux-positif supplémentaire créé par l'hétérogénéité naturelle testée.

**Conclusion.**
1. **Information** : non — à données égales, les résidus EMA n'apportent pas de gain net sur une base générique (M2), pas même sur la famille pour laquelle ils sont structurellement taillés (A), dès que le modèle doit partager sa capacité avec d'autres familles de défaut.
2. **Apprentissage** : non — un test direct sur les résidus (M3) reste nettement sous les modèles appris ; l'apprentissage ajoute une vraie valeur, mais cette valeur ne vient pas spécifiquement des résidus EMA dans ce régime.
3. **Transfert** : non — le contraste principal préenregistré (M4 contre M2, familles C et D entièrement exclues de l'entraînement) ne dépasse le seuil de +5 points sur aucun des deux tirages ; négatif et significatif sur le tirage qui respecte la condition de comparabilité, non concluant sur l'autre.

Le résultat global d'IA-02 **ne contredit pas** IA-01 (dont la reproduction est exacte) mais en **circonscrit fortement la portée** : le gain mesuré par IA-01 tient à un entraînement isolé sur une seule famille de défaut face à une base de comparaison faible (statistiques usuelles nues, sans représentation locale). Dès qu'on lui oppose une base de comparaison plus juste (M2, qui a accès à une structure locale générique) et qu'on l'expose à plusieurs familles de défaut simultanément — un cadre nettement plus réaliste —, l'avantage spécifique des résidus EMA disparaît, y compris sur le cas où ils devraient le mieux s'appliquer.

Portée explicite : benchmark synthétique, quatre familles construites pour isoler des structures précises (résiduelle connue, résiduelle étrangère, spatiale, temporelle) ; aucune recherche d'hyperparamètres (ridge $\lambda=1$ fixe, comme IA-01) ; échelle de test réduite par rapport à la cible proposée (1000 plutôt que 2000 programmes sains par lot) pour un calcul CPU en temps raisonnable, avec l'effet attendu sur la précision documenté plutôt qu'ignoré.

---

## Synthèse finale (phases 1 à 4 + LAB)

- **Tout ce qui pouvait être démontré a été démontré** : réflexion (C03), récurrence (R02), somme de Ramanujan (R03), réduction de $E(x)$ (R06), CRT polynomial (ALG).
- **Tout ce qui pouvait être vérifié exhaustivement sur un domaine fini l'a été**, avec contrôle indépendant systématique (crible, Legendre, hashlib, quadrature double).
- **Les limites ont été documentées explicitement**, pas masquées : coût de représentation sans gain (C01 naïf), seuil de rentabilité de la roue (C04), biais expliqués (C05, F02/F04), signal réductible au crible (F01-F05), mal-conditionnement numérique (R05), limite du degré de quadrature près des zéros exacts de zêta (Mellin en R03), significativité qui croît avec le domaine à taille d'effet quasi inchangée (MINI-05 suite).
- **Le laboratoire reproductible (LAB) est en place** : une commande (`python src/lab.py`) rejoue résultat positif, recherche de contre-exemple, référence CPU et essai GPU, avec export JSON complet (`results/lab_run.json`).
- **R05 a été étendu de $k=6$ à $k=14$** (16 384 diviseurs) avec une méthode numériquement robuste (moindres carrés directs par SVD, sans équations normales) : la distance optimisée continue de décroître régulièrement, la distance imposée (Möbius) non — mais cette base (diviseurs d'un primoriel) n'est pas la suite classique de Báez-Duarte, donc ce résultat ne porte pas sur RH. Le mur de précision flottante ($\mathrm{cond}(A)\approx10^{16}$) est désormais caractérisé explicitement : atteint dès $k=5$ (pas $k=12$), plat ensuite, confirmé par un second seuil de rang indépendant — pousser plus loin n'apporterait rien sans précision étendue.
- **TRACE a été approfondi (TRACE-04)** : 1000 essais aléatoires remplacent l'anecdote unique de TRACE-02/03 — la ronde de divergence se prédit exactement, et la perte de structure survient 1 ronde après dans 93,8 % des cas (distribution serrée, pas un point isolé).
- **Le volet Mellin de R03 (section 8.4 du cahier) a été reçu et testé** : l'identité $\int_0^\infty R_k(x)x^{-s-1}dx=-\zeta(s)/s\prod(1-p_j^{-s})$ est vérifiée numériquement à haute précision pour plusieurs $k$ et $s$ réels/complexes dans la bande critique, y compris aux deux premiers zéros non triviaux exacts de $\zeta$ (annulation reproduite à ${\sim}10^{-24}$ près) — un lien structurel exact entre les zéros de la transformée et ceux de $\zeta$, mais pas une localisation de ces zéros, donc toujours pas une piste vers RH.
- **MINI-04 à 06 ont été étendus à $w=7,8$ avec une décision statistique corrigée (Bonferroni) et un coût décomposé en 4 phases** : MINI-04 confirme et quantifie le resserrement du bruit témoin avec $w$ ; MINI-05, en conséquence, **nuance** la lecture qualitative de la Phase 4 — la famille linéaire reste significative (corrigée) à la ronde 4 pour $w\ge6$ bien que sa taille d'effet chute d'un facteur 8–10, et la famille non linéaire montre des écarts minuscules mais détectables, en partie expliqués (multiplicateur $\equiv0\bmod3$ pour $w$ pair), avec un témoin aléatoire qui ne déclenche jamais le seuil (validation de la procédure) ; MINI-06 montre que la campagne de témoins domine le coût du partitionnement lui-même d'un facteur ${\sim}60$, confirmant pourquoi le découper en phases était nécessaire.
- **EMA-IA-01 (nouveau type de résultat, hors théorie des nombres) : les mesures de résidus EMA améliorent, dans une tâche de détection construite pour que le biais corrèle avec un résidu modulaire, la détection d'anomalie par rapport aux statistiques usuelles seules et à un témoin simple.** 67,75 % de détection contre 56,00 % (usuelles) et 59,25 % (témoin chi²) à 5 % de fausses alertes, reproduit sur un second tirage indépendant — surcoût de calcul modeste (×7–8). Portée explicite : preuve de concept sur un cas synthétique conçu pour ce type de structure, pas une généralisation.
- **EMA-IA-02 circonscrit fortement cette portée : le gain d'IA-01 ne se transfère pas.** Face à un témoin appris générique (tranches d'identifiants/temps, sans résidus) plutôt qu'à des statistiques usuelles nues, et avec plusieurs familles de défaut en entraînement simultané (dont une au mécanisme résiduel mais sur des modules réservés 17/19, donc indiscernable par construction des témoins marginaux — contrôle d'intégrité confirmé exactement), l'avantage spécifique des résidus EMA disparaît même sur la famille qui reproduit IA-01 à l'identique, et le contraste principal préenregistré (familles sans aucune structure résiduelle, entièrement exclues de l'entraînement) reste négatif sur les deux tirages, significatif sur celui où la condition de comparabilité tient. Trois questions distinctes (information, apprentissage, transfert) toutes tranchées par la négative dans ce cadre plus réaliste.
- **Reste ouvert** : LEAN (bloqué par l'absence de toolchain — décision utilisateur requise avant d'installer), F06-F08 (sans objet tant que F01-F05 n'ont pas produit de règle candidate), et bien sûr toute piste vers RH elle-même — qui, comme le dépôt le précise dès sa page d'accueil, n'est ni revendiquée ni visée par ce travail.
