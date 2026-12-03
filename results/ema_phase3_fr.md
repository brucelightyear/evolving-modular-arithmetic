# EMA · Phase 3 — Mesurer la valeur du changement de représentation

**Date d'exécution :** 3 décembre 2026 · Python 3.13.12 (Anaconda) · plateforme Windows 11.

Cette phase suit l'ordre proposé en section 7 : C01, C04, C05, puis C06 à partir des sorties exactes, et démarrage indépendant de F01–F05 et MINI-01–03.

---

## C01 · H1, choix des coordonnées

**Question.** Sur une tâche commune (masque des positions libres sur une fenêtre inédite), le vecteur de résidus apporte-t-il un gain de temps/mémoire sur l'écriture binaire et sur une base mixte primorielle, construction incluse ?

**Méthode.** `src/exp_c01_representations.py` : fenêtre $[10^9{+}1, 10^9{+}200\,001)$, $k=7$ puis $k=8$ premiers. Quatre implémentations produisant le même masque : (1) `gcd` direct par entier (binaire/natif), (2) vecteur de résidus incrémenté élément par élément en Python, (3) base mixte primorielle (chiffres positionnels, puis reconstruction de $n$ et nouveau `gcd` — cette écriture ne donne pas directement les résidus individuels), (4) résidus exploités par tranches (`bytearray` slicing, comme `sieve()`).

```bash
python src/exp_c01_representations.py --k 8 --start 1000000001 --length 2000000
```

SHA-256 de `src/exp_c01_representations.py` : `bd8296ac2edf9c4ebc6d08f7fde0e50c8302626c36cc896811e1771e78cac1f0`.

**Résultat** ($k=8$, $L=2\,000\,000$, fenêtre $[10^9{+}1,\,10^9{+}2\,000\,001)$) :

| Méthode | Temps | Facteur vs binaire/direct |
|---|---|---|
| binaire/direct (`gcd`) | 0,1485 s | 1,00× |
| résidus, boucle Python | 1,1454 s | **0,13×** (8× plus lent) |
| base mixte + reconstruction | 1,8213 s | 0,08× (12× plus lent) |
| résidus vectorisés par tranches | 0,0460 s | **3,23×** plus rapide |

Bits de description par entier : binaire = 30, résidus = base mixte = 27 (mêmes radices, même cardinalité $P_8$). Les quatre masques sont identiques (vérifié par assertion).

**Conclusion.** Le gain « retenu seulement s'il subsiste en incluant la construction » **ne tient pas automatiquement** : une traduction naïve de l'idée de résidus en boucle Python est nettement plus lente que l'appel natif `gcd`, à cause du surcoût de l'interpréteur — un résultat négatif honnête et attendu (non flatteur pour EMA, mais correct). Le gain **existe et est net (3,2×)** seulement quand la même idée est exploitée par tranches vectorisées, exactement comme le fait déjà `sieve()` du prototype. La base mixte primorielle n'apporte aucun avantage pour cette tâche précise : elle ne donne pas les résidus individuels et impose une reconstruction. Conclusion générale : **la représentation seule ne suffit pas** — c'est l'algorithme d'exploitation (vectorisation par tranches) qui porte le gain, pas le choix des coordonnées en soi.

---

## C04 · H2, coût de la récursion

**Question.** À partir de quelle taille de fenêtre $L$ (pour un $k$ donné) matérialiser toute une période $P_k$ (roue explicite) devient-il plus coûteux que de cribler directement la fenêtre demandée ?

**Méthode.** `src/exp_c04_recursion_cost.py` : comparaison équitable (toutes deux vectorisées par tranches `bytearray`) entre (A) roue explicite — construction $O(P_k)$ puis lecture par repliement vectorisé — et (B) crible direct sur la fenêtre — $O(L)$, indépendant de $P_k$. Référence indépendante : récurrence de comptage de Legendre $\varphi(x,k)=\varphi(x,k{-}1)-\varphi(x/p_k,k{-}1)$, validée contre le comptage direct.

```bash
python src/exp_c04_recursion_cost.py
```

SHA-256 de `src/exp_c04_recursion_cost.py` : `733270064a848cd124fdd8a2aa4d7ea93f0811c6ba02a5c3c507e86037eb654e`.

**Résultat.** Le crible direct sur fenêtre gagne presque toujours, et l'écart grandit avec $k$ pour $L$ petit : pour $k=8$ ($P_8=9\,699\,690$), la roue explicite coûte 1702× plus cher à $L=100$. Mais le ratio se rapproche de 1 et peut passer sous 1 quand $L$ approche ou dépasse $P_k$ :

| k | $P_k$ | ratio à L=100 | ratio à L=$10^5$ | ratio à L=$10^6$ |
|---|---|---|---|---|
| 4 | 210 | 2,6× | 1,6× | 1,1× |
| 5 | 2 310 | 3,0× | 0,43× | 0,88× |
| 6 | 30 030 | 10,8× | 0,98× | 0,98× |
| 7 | 510 510 | 148× | 4,8× | 0,89× |
| 8 | 9 699 690 | 1702× | 106× | 9,8× |

La récurrence de Legendre est en accord exact avec le comptage direct sur tous les $x$ testés (100 à 100 000).

**Conclusion.** **Reproduit et quantifié.** La matérialisation de la roue ne devient rentable que lorsque $L$ s'approche de $P_k$ ou le dépasse (visible pour $k=5,6$ où le ratio tombe sous 1 à $L=10^5\gg P_k$), jamais pour $L\ll P_k$ — ce qui couvre la quasi-totalité des cas d'usage pratiques (fenêtres locales de type R01/R02). Le seuil de rentabilité répond directement à la question posée par C04.

---

## C05 · H3, signature du complément

**Question.** La fréquence du plus petit facteur premier (SPF) des composés entre deux premiers consécutifs suit-elle la loi $P(\mathrm{SPF}=p_j)\approx(1/p_j)\prod_{i<j}(1-1/p_i)$, et cette règle résiste-t-elle sur un intervalle réservé ?

**Méthode.** `src/exp_c05_complement_signature.py` : crible de SPF et de $\omega(n)$ (nombre de facteurs premiers distincts) jusqu'à $2{,}10^6$ ; entraînement sur $[1,10^6]$, validation sur l'intervalle réservé $]10^6,2{,}10^6]$, jamais consulté pour construire la règle. Catalogue séparé des cinq plus grands écarts entre premiers consécutifs jusqu'à $2{,}10^6$.

```bash
python src/exp_c05_complement_signature.py
```

SHA-256 de `src/exp_c05_complement_signature.py` : `2af941b64ff45124b0a3d72657644cfb7879802411dbec0045e9255dea306946`.

**Résultat.** Sur l'intervalle réservé (929 565 composés), l'écart maximal entre fréquence mesurée et théorique sur les 12 premiers premiers est de 0,0379, et il est **systématiquement concentré sur $p=2$** ($0,5379$ mesuré contre $0,5$ théorique) — un biais explicable, pas du bruit : en restreignant aux composés (en excluant les nombres premiers eux-mêmes du dénominateur), on retire disproportionnellement des nombres impairs (les premiers impairs), ce qui relève artificiellement la part des composés pairs. Pour $p\ge3$, l'écart tombe sous 0,013 et décroît régulièrement avec $p$. $\omega(n)$ moyen des composés : 3,10 (réservé) contre la référence de Hardy–Ramanujan $\log\log n\approx2,67$ — écart également explicable : la moyenne de Hardy–Ramanujan porte sur tous les entiers (premiers inclus, $\omega=1$), pas seulement les composés. Les cinq plus grands écarts entre premiers jusqu'à $2{,}10^6$ (écarts de 120 à 132) montrent une alternance quasi systématique 2-3-2-5-2-7… dominée par les petits SPF, sans contre-exemple à la règle.

**Conclusion.** **Reproduit, avec deux biais explicités et expliqués** (pas un échec de la règle : un effet attendu du conditionnement sur « composé », déjà connu en théorie des nombres élémentaire). Aucun contre-exemple à la règle qualitative (dominance des petits SPF) sur l'intervalle réservé ni sur les plus grands écarts testés.

---

## C06 · Démonstrateur pédagogique

**Question.** Peut-on construire une vue manipulable montrant, de 1 à 50, pourquoi 7 devient une dimension et pourquoi 49 — libre après 2, 3, 5 — est ensuite éliminé, tout en distinguant « libre à ce niveau » de « premier » ?

**Méthode.** Page interactive (grille de 1 à 50, activation pas à pas de 2, 3, 5, 7, trajectoire de 49 affichée à chaque étape), avec vérification en direct du masque affiché contre un crible indépendant codé séparément en JavaScript.

**Résultat.** Publié : **[EMA · C06 — De 1 à 50, dimension par dimension](https://claude.ai/artifact/HZ4pYFDdYkaFzsgGTyhzm7)**. La vérification croisée contre le crible indépendant est intégrée à la page (bandeau ✓/✗ affiché à chaque étape) et passe sur toutes les étapes.

**Conclusion.** **Livré et vérifié.** Le cas de 49 est explicite : libre après 2, 3, 5 (niveau 30 = 2×3×5), occupé dès l'activation de 7 (49=7×7) — la page explicite la différence entre les deux notions directement sur ce cas.

---

## F01–F05 · L'information portée par les résidus pour la factorisation

**Question.** Pour un petit semi-premier $N=pq$, le vecteur de résidus EMA révèle-t-il une propriété exploitable pour la factorisation au-delà de l'essai de division classique sur les mêmes modules ?

**Méthode.** `src/exp_f01_f05_factorization.py` : corpus reproductible (F01, graine fixe) de semi-premiers à facteurs proches, éloignés, petits, et carrés parfaits, plus des témoins de taille comparable non triviellement divisibles par 2, 3, 5, 7 — pour 4 tailles (16, 24, 32, 40 bits). F03 : gain marginal par module, dans un ordre fixe indépendant des facteurs. F02/F04 : invariant **prédéclaré avant tirage du lot de validation** — « parmi les $N$ sans facteur $\le37$, la moyenne des résidus ne dépend pas de la catégorie » — testé sur 40 tirages indépendants par (taille, catégorie), avec lot d'entraînement et lot réservé construits à partir de graines disjointes. F05 : comparaison avec Fermat et Pollard rho sur le même corpus.

```bash
python src/exp_f01_f05_factorization.py
```

SHA-256 de `src/exp_f01_f05_factorization.py` : `868f2ef410fbc1b6e47840fe92e3751969551c3a52039082f2f0b46355165973`.

**Résultat F03.** Le gain marginal par module ($p=2$ révèle 10 % du corpus, $p=11$ en révèle 15 %, etc.) est **par construction identique** à l'essai de division classique sur le même module — EMA n'ajoute aucune information à cette étape, seulement une autre façon de nommer la même opération.

**Résultat F02/F04** (lot réservé, $n=160$ par catégorie pour proche/carré, $n=94$ pour témoin, $p=2$ exclu car déterministe une fois conditionné) :

| Catégorie | n | \|z\| max sur 11 modules | Verdict |
|---|---|---|---|
| proche | 160 | 2,04 | dans la plage attendue |
| témoin | 94 | 2,06 | dans la plage attendue |
| carré | 160 | 12,65 | **anomalie, mais expliquée** |

L'anomalie sur « carré » n'est **pas** un signal EMA : pour $N=p^2$, le résidu $N\bmod q = (p\bmod q)^2\bmod q$ est le carré d'un résidu à peu près uniforme, donc uniforme sur les **résidus quadratiques** seulement (la moitié du groupe multiplicatif) — un fait élémentaire de théorie des nombres (symbole de Legendre), sans rapport avec le référentiel EMA. L'invariant H-F04 est donc **réfuté pour « carré », mais la réfutation est entièrement expliquée par un fait classique déjà connu**, conformément à l'exigence du programme d'évaluer si un invariant découle déjà d'une structure antérieure (ici, au-delà du théorème chinois : la théorie des résidus quadratiques).

**Résultat F05** (succès/4 essais, agrégé par catégorie et méthode) :

| Catégorie | essai division (modules EMA) | Fermat | Pollard rho |
|---|---|---|---|
| proche | 0/4 | 4/4 | 4/4 |
| éloigné | 4/4* | 1/4 | 4/4 |
| petit facteur | 4/4 | 3/4 | 4/4 |
| carré | 0/4 | 4/4 | 4/4 |
| témoin | 1/4 | 1/4 | 1/4 |

\* le facteur « éloigné » de 4 bits tombe dans la liste des 12 premiers modules testés par construction.

**Conclusion.** Conformément à la clause de sortie prévue par le programme : **le signal observé s'explique entièrement par le crible** (F03), et la seule dépendance résiduelle détectée (F02/F04, catégorie « carré ») est elle-même entièrement expliquée par un fait de théorie des nombres antérieur à EMA (résidus quadratiques), pas par le référentiel modulaire évolutif lui-même. F05 confirme le tableau classique : Fermat excelle sur facteurs proches et carrés, échoue sur facteurs éloignés ; Pollard rho est robuste partout sauf (logiquement) sur les témoins premiers ; l'essai de division sur les modules EMA n'aide que lorsqu'un petit facteur est effectivement présent — exactement comme un crible ordinaire. **Documenter cette équivalence est le résultat de ce volet.**

---

## MINI-01 à MINI-03 · Transformation miniature (modèle reconstruit)

**Avertissement.** Le script original de transformation miniature n'étant pas présent dans le dépôt (seulement un lien d'archive externe), il a été **reconstruit** à partir de la description du programme : état de 8 bits (deux mots de 4 bits), 256 entrées, réseau de substitution-permutation miniature (S-box 4 bits fixe, mélange des nibbles), rondes 1, 2, 4, 8, et 500 permutations aléatoires témoins. Les résultats ci-dessous portent sur ce modèle reconstruit, pas sur un script antérieur.

**Méthode.** `src/exp_mini01_03_toy_transform.py` : V de Cramér entre la classe d'entrée et la classe de sortie après $r$ rondes, pour chaque module premier isolé (MINI-01), chaque couple de modules (MINI-02) et chaque bit individuel (MINI-03), comparé aux quantiles de 500 permutations aléatoires de même taille.

```bash
python src/exp_mini01_03_toy_transform.py --controls 500
```

SHA-256 de `src/exp_mini01_03_toy_transform.py` : `688f6525f934eb3f4312f565b4adb291577bcceac3185395fab824b02716cc76`.

**Résultat MINI-01.** Pour $p=2$, $V=0$ **exactement** aux rondes 1 et 2 (indépendance parfaite entre bit de poids 1 d'entrée et de sortie), puis $V$ reste faible (≤0,047) aux rondes 4 et 8, sous le 50ᵉ centile des témoins. Pour $p\in\{3,5,7,11\}$, $V$ reste à chaque ronde dans la fourchette des 500 permutations témoins (entre le 50ᵉ et le 95ᵉ centile), sans jamais la dépasser de façon marquée — le modèle miniature se comporte, pour ces modules, statistiquement comme une permutation générique.

**Résultat MINI-02.** Les couples de modules suivent le même schéma : $V$ croît mécaniquement avec le produit $pq$ (plus de classes jointes, V de Cramér structurellement plus élevé), mais reste systématiquement proche du 50ᵉ–95ᵉ centile des témoins à chaque ronde, sans anomalie isolée.

**Résultat MINI-03.** En représentation binaire, $V=0$ **exactement pour les 8 bits simultanément** aux rondes 1 et 2 — une propriété plus forte que ce qu'on observe par résidus (où seul $p=2$ atteint $V=0$) : ce choix précis de S-box donne, par construction, un équilibre exact (64/64/64/64 sur les 256 entrées) entre chaque bit d'entrée et chaque bit de sortie après une seule ronde. Aux rondes 4 et 8, les $V$ remontent légèrement (jusqu'à 0,078) mais restent sous le 50ᵉ centile des témoins. Coordonnée redondante identifiée : le bit 0 et le résidu mod 2 portent exactement la même information ; les résidus mod 3, 5, 7, 11 n'ont pas d'équivalent direct en bits isolés.

**Conclusion.** **Reproduit sur le modèle reconstruit**, avec un résultat positif net pour la représentation binaire sur ce choix de S-box (diffusion bit-à-bit parfaite dès une ronde), et un comportement « aussi bon qu'une permutation aléatoire générique » pour les résidus mod 3,5,7,11 — ce qui est le résultat recherché pour un bon diffuseur, mais n'indique aucun avantage spécifique du référentiel EMA sur les bits pour CE modèle précis. Rappel : ces résultats portent sur un modèle reconstruit depuis la description, pas sur le script original absent du dépôt ; MINI-04 à MINI-06 (variation de taille de mots, familles de transformations, coût) restent à ouvrir en phase 4.

---

## Synthèse et suite

- **C01** : le gain de représentation n'existe que combiné à la bonne stratégie d'exploitation (vectorisation) — négatif sinon. Résultat honnête et nuancé.
- **C04** : seuil de rentabilité de la roue explicite identifié ($L\gtrsim P_k$), répondant directement à la question posée.
- **C05** : règle de fréquence des SPF confirmée sur intervalle réservé, deux écarts mesurés et entièrement expliqués par des effets classiques (pas de contre-exemple ouvert).
- **C06** : démonstrateur publié et auto-vérifié.
- **F01–F05** : conclusion du programme lui-même atteinte — le signal se réduit au crible ; l'unique anomalie résiduelle (carrés) est expliquée par les résidus quadratiques, pas par EMA.
- **MINI-01–03** : sur le modèle reconstruit, diffusion conforme ou meilleure qu'une permutation témoin générique ; aucune anomalie EMA-spécifique détectée.

Prochaine étape proposée (phase 4 du programme) : R03 à R07 (spectre, Möbius, Nyman–Beurling, biais de comptage, piste de Nicolas), finir MINI-04–06 et ouvrir TRACE-02/03 (reconstruction de trajectoires SHA à partir de la description), puis Lean sur les lemmes déjà dérivés (réflexion de C03, récurrence de R02) et l'extension ALG indépendamment.
