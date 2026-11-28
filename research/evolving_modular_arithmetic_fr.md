# Repenser la représentation des entiers

## Une approche modulaire évolutive de la distribution des nombres premiers et de l'hypothèse de Riemann

**Cahier de recherche exploratoire — version 1.0 — 27 novembre 2026**  
**Origine :** intuition de Francis Couture, développée dans un dialogue de recherche assisté par ChatGPT.  
**Statut :** document de travail, non évalué par les pairs. Il ne présente pas de nouvelle preuve de l'hypothèse de Riemann et ne revendique pas l'antériorité des résultats mathématiques exposés.

---

## Résumé

Les nombres premiers sont généralement étudiés à partir de leur position sur la droite des entiers. Leur distribution paraît irrégulière, alors même que les nombres composés sont produits par des règles de multiplication déterministes. Cette observation invite à renverser la perspective : et si l'on étudiait d'abord les nombres qui ne sont pas premiers, puis les espaces que leurs structures laissent libres ?

Nous proposons d'organiser les entiers dans un référentiel modulaire à dimensions évolutives. Chaque nombre premier définit une dimension cyclique de cardinalité différente. Les multiples de ce nombre premier occupent les positions où la coordonnée correspondante est nulle. Une nouvelle dimension apparaît à la première position supérieure à un qui n'est occupée par aucune des dimensions déjà établies. Le référentiel se construit donc récursivement.

Ce modèle reformule le crible d'Ératosthène et le théorème chinois des restes. Il permet d'obtenir une formule exacte de comptage, une loi de covariance des restes de division, une expression fermée de leur variance sur une période complète et une interprétation des nombres premiers comme opérateurs de changement d'échelle. Il fait aussi apparaître un obstacle essentiel : les régularités observées sur des périodes complètes ne fournissent pas automatiquement les bornes locales requises par l'hypothèse de Riemann.

Nous décrivons deux voies de recherche complémentaires : l'analyse des erreurs de comptage modulaires et la compensation des signatures de la fonction de Möbius. Un prototype Python accompagne cette démarche. Il vérifie des identités exactes et effectue des expériences reproductibles, mais ne fournit pas de preuve asymptotique. Une future couche de formalisation dans Lean 4 permettrait de distinguer les conjectures issues des calculs des théorèmes effectivement démontrés.

**Mots-clés :** représentation numérique, nombres premiers, arithmétique modulaire, primoriels, théorie des cribles, parties fractionnaires, covariance, fonction de Möbius, hypothèse de Riemann, découverte mathématique assistée par ordinateur.

## Table des matières

1. [Introduction : les limites de nos représentations](#1-introduction--les-limites-de-nos-représentations)
2. [Comprendre le problème de Riemann](#2-comprendre-le-problème-de-riemann)
3. [Changer de référentiel numérique](#3-changer-de-référentiel-numérique)
4. [Étudier les nombres composés et les intervalles](#4-étudier-les-nombres-composés-et-les-intervalles)
5. [Construction formelle du référentiel](#5-construction-formelle-du-référentiel)
6. [Compter les nombres premiers par les restes](#6-compter-les-nombres-premiers-par-les-restes)
7. [Corrélations et variance des restes](#7-corrélations-et-variance-des-restes)
8. [Récurrence et interprétation spectrale](#8-récurrence-et-interprétation-spectrale)
9. [Le véritable obstacle : les fluctuations locales](#9-le-véritable-obstacle--les-fluctuations-locales)
10. [La piste de Möbius](#10-la-piste-de-möbius)
11. [Expérimentation reproductible](#11-expérimentation-reproductible)
12. [Programme de recherche](#12-programme-de-recherche)
13. [Architecture du laboratoire informatique](#13-architecture-du-laboratoire-informatique)
14. [Travaux antérieurs et positionnement scientifique](#14-travaux-antérieurs-et-positionnement-scientifique)
15. [Bilan et conditions de publication](#15-bilan-et-conditions-de-publication)
16. [Conclusion](#16-conclusion)
17. [Glossaire](#17-glossaire)
18. [Références](#18-références)

---

## 1. Introduction : les limites de nos représentations

### 1.1 Une interrogation qui précède le calcul

Notre manière de comprendre le monde dépend des représentations que nous construisons pour le décrire. Une carte géographique, une équation, un modèle informatique ou un système de coordonnées ne sont pas le phénomène lui-même. Ce sont des abstractions qui rendent certaines propriétés visibles et en masquent d'autres.

Les mathématiques offrent de nombreux exemples. Les logarithmes transforment les multiplications en additions ; les transformations de Fourier permettent de décrire un signal par ses fréquences plutôt que par son évolution temporelle ; un changement de coordonnées peut faire apparaître des symétries difficiles à observer autrement. Dans chaque cas, le phénomène étudié reste le même, mais les opérations nécessaires à sa compréhension changent.

L'intuition à l'origine de ce travail consiste à appliquer ce principe aux nombres premiers. Nous les observons habituellement dans une suite linéaire d'entiers, écrits en base dix ou dans une autre base constante. Leur structure fondamentale est pourtant multiplicative. Pourquoi supposer que notre référentiel habituel soit le plus adapté à cette structure ?

La question n'est pas de prétendre que les nombres premiers sont irréguliers *parce que* nous les écrivons en décimal. La primalité, les écarts et le nombre de premiers inférieurs à une limite donnée sont indépendants du système d'écriture. Le changement de représentation ne modifie aucun de ces faits. Il peut toutefois modifier la facilité avec laquelle nous les étudions.

### 1.2 Trois formes de complexité

Il convient de distinguer :

| Forme de complexité | Description |
|---|---|
| Intrinsèque | Difficulté qui appartient au phénomène ou à la propriété étudiée. |
| Représentationnelle | Difficulté provenant des abstractions, coordonnées ou opérations choisies. |
| Computationnelle | Ressources de temps et de mémoire nécessaires pour effectuer les calculs. |

Un référentiel peut rendre une opération élémentaire tout en compliquant une autre. Il ne suffit donc pas de constater qu'une représentation est élégante ; il faut déterminer quels problèmes elle permet effectivement de résoudre.

### 1.3 Le renversement de perspective

L'approche s'est construite à partir de quatre interrogations successives :

1. Peut-on abandonner une base numérique constante au profit d'une structure variable ?
2. Peut-on construire un espace dont les dimensions correspondent aux facteurs premiers, sans présupposer un référentiel complet ?
3. Peut-on étudier les nombres composés et les intervalles entre les premiers plutôt que les premiers eux-mêmes ?
4. Les restes des divisions et leurs corrélations révèlent-ils une loi de compensation susceptible de contrôler les fluctuations de distribution ?

Ces interrogations n'ont pas été déduites initialement de la théorie analytique des nombres. Le dialogue a ensuite permis de retrouver plusieurs résultats classiques. Cette convergence rend le cheminement intéressant, mais ne suffit pas à établir une contribution scientifique originale.

### 1.4 Objectifs

L'objectif immédiat est de construire un modèle compréhensible, mathématiquement cohérent et expérimentalement reproductible. L'objectif plus ambitieux est de rechercher, dans ce référentiel, une propriété structurelle permettant de retrouver une borne équivalente à l'hypothèse de Riemann, idéalement par un argument plus accessible.

La question de recherche peut se formuler ainsi :

> Peut-on contrôler uniformément les fluctuations de la distribution des nombres premiers à partir des règles de construction et des corrélations locales de l'espace occupé par les nombres composés ?

---

## 2. Comprendre le problème de Riemann

### 2.1 Les nombres premiers, les briques de la multiplication

Un nombre premier est un entier supérieur à 1 dont les seuls diviseurs positifs sont 1 et lui-même. Les premiers exemples sont 2, 3, 5, 7, 11, 13, 17, 19 et 23. Un entier composé est un entier supérieur à 1 qui n'est pas premier. Le nombre 1 n'appartient à aucune de ces deux catégories.

Tout entier positif se décompose de manière unique en produit de nombres premiers, à l'ordre des facteurs près. Par exemple :

$$60=2^2\times3\times5.$$

Les nombres premiers sont ainsi à la multiplication ce que les briques sont à une construction. Mais contrairement aux briques d'un mur régulier, ils ne sont pas également espacés sur la droite des entiers.

### 2.2 Une moyenne connue, des fluctuations à expliquer

Notons $\pi(x)$ le nombre de nombres premiers inférieurs ou égaux à $x$. Ainsi, $\pi(10)=4$ et $\pi(100)=25$.

Le théorème des nombres premiers indique que, lorsque $x$ grandit :

$$\pi(x)\sim\frac{x}{\log x}.$$

Le symbole $\sim$ signifie que le rapport des deux quantités tend vers 1. Dans ce document, $\log$ désigne toujours le logarithme naturel. Une approximation plus fine est l'intégrale logarithmique, que nous définissons ici par :

$$\mathrm{Li}(x)=\int_2^x\frac{dt}{\log t}.$$

Cette convention diffère de certaines définitions de $\mathrm{li}(x)$ par une constante sans incidence sur les bornes asymptotiques.

| Limite $x$ | Nombre exact $\pi(x)$ | Approximation $x/\log x$ (arrondie) |
|---:|---:|---:|
| 100 | 25 | 22 |
| 1 000 | 168 | 145 |
| 10 000 | 1 229 | 1 086 |
| 100 000 | 9 592 | 8 686 |
| 1 000 000 | 78 498 | 72 382 |

Connaître la moyenne ne dit pas à quelle distance la distribution réelle peut s'en éloigner. C'est cette deuxième question qui fait le lien avec Riemann.

### 2.3 La formulation classique

En 1859, Bernhard Riemann étudie la fonction zêta, initialement définie, pour les nombres complexes $s$ de partie réelle supérieure à 1, par :

$$\zeta(s)=\sum_{n=1}^{\infty}\frac{1}{n^s}=\prod_{p\text{ premier}}(1-p^{-s})^{-1}.$$

La seconde égalité est le produit d'Euler. Elle établit un lien direct entre tous les entiers et les facteurs premiers. La fonction est prolongée analytiquement à l'ensemble du plan complexe, à l'exception d'un pôle en $s=1$.

L'hypothèse de Riemann (HR) affirme que tous ses zéros non triviaux ont une partie réelle égale à $1/2$ :

$$\zeta(s)=0,\quad s\text{ non trivial}\quad\Longrightarrow\quad \mathrm{Re}(s)=\tfrac12.$$

Les zéros triviaux sont les entiers négatifs pairs. Pour comprendre le rôle des autres zéros, on peut les comparer, avec prudence, à des composantes oscillatoires d'un signal. Une formule explicite pour le comptage pondéré des premiers fait effectivement intervenir des termes de la forme $x^\rho/\rho$, où $\rho$ est un zéro non trivial. Sa partie réelle détermine une échelle d'amplitude.

### 2.4 Une formulation sans nombres complexes

Un théorème classique associé à von Koch donne l'équivalence suivante :

$$\boxed{\mathrm{HR}\iff\pi(x)=\mathrm{Li}(x)+O(\sqrt{x}\log x).}$$

La notation $O(g(x))$ signifie que la valeur absolue de l'erreur est bornée par une constante multipliée par $g(x)$, pour tout $x$ suffisamment grand. Ce n'est pas une affirmation de régularité des écarts individuels entre deux premiers.

Cette équivalence fixe notre cible arithmétique : trouver une règle qui contrôle l'écart entre le nombre de premiers observé et sa distribution moyenne.

### 2.5 Contexte scientifique à la date de rédaction

Le 20 novembre 2026, Levent Alpöge a annoncé une preuve formalisée avec Claude. Le 21 novembre, la Lean FRO et la Mathlib Initiative ont publié une déclaration commune confirmant la validité de la formulation et de la preuve formelles. Une version plus courte est également documentée et a fait l'objet de vérifications indépendantes. Au 27 novembre, la page officielle du Clay Mathematics Institute classe le problème comme « Active » (réf. [1], [8]–[10]). Ce statut institutionnel et la validation formelle ne doivent pas être confondus.

Le présent travail ne dépend ni de l'acceptation finale de cette preuve ni de sa méthode. Il vise à explorer une voie arithmétique alternative et à expliquer les mécanismes que fait apparaître un changement de référentiel.

---

## 3. Changer de référentiel numérique

### 3.1 Bases constantes et variables

Dans un système positionnel de base constante $b$, un entier s'écrit :

$$n=\sum_{j=0}^{m}a_jb^j,\qquad 0\le a_j<b.$$

Une numération à bases mixtes remplace les poids $b^j$ par des produits successifs de bases éventuellement différentes. Si ces bases sont $b_1,b_2,\ldots$, les poids sont $w_0=1$ et $w_j=\prod_{i=1}^j b_i$, avec $0\le a_j<b_{j+1}$.

| Représentation | Premiers poids |
|---|---|
| Décimale | 1, 10, 100, 1 000, … |
| Binaire | 1, 2, 4, 8, 16, … |
| Factorielle | 1, 2, 6, 24, 120, … |
| Primorielle | 1, 2, 6, 30, 210, 2 310, … |
| Fibonacci (Zeckendorf) | 1, 2, 3, 5, 8, 13, … |

La représentation de Zeckendorf utilise des contraintes particulières sur les chiffres (pas de termes consécutifs) : elle n'est pas une base mixte au sens de la formule précédente.

La base primorielle utilise comme bases successives 2, 3, 5, 7, etc. Par exemple, $47=1\times30+2\times6+2\times2+1$. Elle est intéressante pour la divisibilité, mais ne révèle pas automatiquement les facteurs de 47.

### 3.2 L'espace des exposants premiers

Une autre représentation consiste à utiliser les exposants dans la factorisation première :

$$n=\prod_{i\ge1}p_i^{a_i}\quad\longleftrightarrow\quad (a_1,a_2,\ldots).$$

Seul un nombre fini d'exposants est non nul pour un entier donné.

| Entier | Coordonnée 2 | Coordonnée 3 | Coordonnée 5 | Coordonnée 7 |
|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 0 |
| 2 | 1 | 0 | 0 | 0 |
| 3 | 0 | 1 | 0 | 0 |
| 4 | 2 | 0 | 0 | 0 |
| 6 | 1 | 1 | 0 | 0 |
| 12 | 2 | 1 | 0 | 0 |
| 60 | 2 | 1 | 1 | 0 |

La multiplication devient l'addition des exposants. Le plus grand commun diviseur devient le minimum des exposants, coordonnée par coordonnée. Les nombres premiers sont des vecteurs unitaires, et 1 correspond au vecteur nul.

**Limite :** ce modèle exige de connaître les facteurs premiers pour représenter un entier. En outre, l'addition ordinaire des entiers devient difficile à exprimer. Il s'agit, pour les entiers positifs, d'un monoïde commutatif libre, et non d'un espace vectoriel réel au sens usuel.

### 3.3 Remplacer les exposants par les restes

Le changement décisif consiste à remplacer les coordonnées issues de la factorisation par des restes de divisions :

$$V_k(n)=(n\bmod 2,n\bmod 3,n\bmod 5,\ldots,n\bmod p_k).$$

Le reste de la division de 23 par 5 vaut 3, puisque $23=4\times5+3$. La coordonnée modulo 5 de 23 est donc 3.

Quand on ajoute 1 à un entier, toutes les coordonnées avancent d'un cran, chacune revenant à zéro après sa propre période. Cette représentation conserve naturellement l'addition et la multiplication, coordonnées par coordonnées modulo chaque nombre premier.

Attention : la numération positionnelle primorielle et la représentation par résidus ne sont pas identiques. Elles partagent certains produits de bases, mais leurs chiffres ou coordonnées n'ont pas le même sens. Le modèle retenu pour la suite est celui des **résidus modulaires**.

---

## 4. Étudier les nombres composés et les intervalles

### 4.1 Des cycles qui occupent l'espace

Les multiples de 2 reviennent tous les deux pas ; ceux de 3, tous les trois pas ; ceux de 5, tous les cinq pas. On peut imaginer plusieurs rangées de marques superposées, chaque rangée ayant sa période propre.

```text
Entier    01 02 03 04 05 06 07 08 09 10 11 12 13 14 15
mod 2      .  X  .  X  .  X  .  X  .  X  .  X  .  X  .
mod 3      .  .  X  .  .  X  .  .  X  .  .  X  .  .  X
mod 5      .  .  .  .  X  .  .  .  .  X  .  .  .  .  X
Libre      +  .  .  .  .  .  +  .  .  .  +  .  +  .  .
```

`X` signifie reste nul. `+` indique qu'aucun reste n'est nul dans les trois dimensions considérées. Les premiers 2, 3 et 5 sont éliminés de cet ensemble de positions libres par leur propre dimension : ils devront être comptés séparément. Le nombre 1 est libre, mais n'est pas premier.

Après avoir introduit les dimensions 2, 3 et 5, les résidus libres modulo 30 sont :

$$1,7,11,13,17,19,23,29.$$

Ils reviennent tous les 30 entiers. Les écarts cycliques, y compris le retour à la première position de la période suivante, sont :

$$6,4,2,4,2,4,6,2.$$

Ces positions ne sont que des candidats à la primalité. Par exemple, 49 est libre modulo 2, 3 et 5, mais la dimension 7 l'élimine.

### 4.2 La signature d'un intervalle

Observons les deux premiers consécutifs 23 et 29 :

| Entier | Mod 2 | Mod 3 | Mod 5 | Mod 7 | Mod 11 | Plus petit facteur premier propre |
|---:|---:|---:|---:|---:|---:|---|
| **23** | 1 | 2 | 3 | 2 | 1 | Aucun |
| 24 | 0 | 0 | 4 | 3 | 2 | 2 |
| 25 | 1 | 1 | 0 | 4 | 3 | 5 |
| 26 | 0 | 2 | 1 | 5 | 4 | 2 |
| 27 | 1 | 0 | 2 | 6 | 5 | 3 |
| 28 | 0 | 1 | 3 | 0 | 6 | 2 |
| **29** | 1 | 2 | 4 | 1 | 7 | Aucun |

La signature des nombres intermédiaires, en ne gardant que leur plus petit facteur premier, est $(2,5,2,3,2)$.

Pour un écart de six entre deux premiers consécutifs supérieurs à 3, elle doit être de la forme $(2,r,2,3,2)$ ou $(2,3,2,r,2)$, avec $r\ge5$ premier. En effet, les deux extrémités sont impaires et non multiples de 3 ; parmi les deux entiers impairs intermédiaires, exactement un est divisible par 3. L'autre est composé par hypothèse de consécutivité, et son plus petit facteur est au moins 5.

Cette régularité est démontrable, mais elle ne donne ni la fréquence ni la position de ces intervalles. Les signatures constituent donc des objets à étudier, pas une preuve de distribution globale.

### 4.3 Des intervalles arbitrairement longs sans premiers

Pour tout entier $m\ge2$, les nombres $m!+2,m!+3,\ldots,m!+m$ sont composés, car $j$ divise $m!+j$ pour chaque $2\le j\le m$. On peut ainsi construire des suites arbitrairement longues de nombres composés.

L'absence locale de nombres premiers est compatible avec une distribution moyenne régulière. Cette observation impose de ne pas confondre une borne sur le nombre total de premiers avec une borne uniforme sur la taille de chaque intervalle.

---

## 5. Construction formelle du référentiel

Dans cette section et les suivantes, les démonstrations sont présentées en notation mathématique, accompagnées d'une interprétation en langage courant. Elles portent sur des identités classiques ou élémentaires redérivées dans le cadre proposé.

### 5.1 Définitions et théorème chinois des restes

Soient $p_1=2,p_2=3,\ldots$ les nombres premiers en ordre croissant. Définissons le primoriel et le produit d'anneaux modulaires :

$$P_k=\prod_{i=1}^{k}p_i,\qquad E_k=\prod_{i=1}^{k}\mathbb Z/p_i\mathbb Z.$$

Par convention, $P_0=1$ et le produit vide est égal à 1. La représentation $V_k$ associe à chaque entier ses résidus dans $E_k$.

Le théorème chinois des restes établit un isomorphisme d'anneaux :

$$\mathbb Z/P_k\mathbb Z\simeq E_k.$$

Autrement dit, toutes les combinaisons de résidus apparaissent exactement une fois sur une période de longueur $P_k$. Les coordonnées sont indépendantes si l'entier est choisi uniformément sur cette période. Elles ne sont pas nécessairement indépendantes dans un intervalle plus court.

Ce produit d'anneaux, dont les facteurs ont des caractéristiques différentes, n'est pas un espace vectoriel sur un corps commun. Le mot « dimension » est utilisé ici dans le sens de coordonnée du produit.

### 5.2 Les positions libres

Définissons :

$$S_k=\lbrace n\in\mathbb N^*: \gcd(n,P_k)=1\rbrace.$$

Le plus grand commun diviseur, noté $\gcd$, vaut 1 si deux nombres n'ont aucun facteur premier commun. Un entier est libre si et seulement si toutes ses coordonnées modulo les premiers actifs sont non nulles.

**Proposition 1.** Le nombre de positions libres sur une période vaut :

$$\varphi(P_k)=\prod_{i=1}^k(p_i-1),\qquad D_k=\frac{\varphi(P_k)}{P_k}=\prod_{i=1}^k\left(1-\frac1{p_i}\right).$$

**Démonstration.** Chaque coordonnée possède $p_i-1$ valeurs non nulles. Le théorème chinois des restes permet de combiner librement ces valeurs sur une période. Leur nombre total est le produit des cardinalités. En divisant par $P_k$, on obtient la densité $D_k$. CQFD.

| Dernière dimension | Période $P_k$ | Positions libres | Densité approximative |
|---:|---:|---:|---:|
| 2 | 2 | 1 | 50,00 % |
| 3 | 6 | 2 | 33,33 % |
| 5 | 30 | 8 | 26,67 % |
| 7 | 210 | 48 | 22,86 % |
| 11 | 2 310 | 480 | 20,78 % |
| 13 | 30 030 | 5 760 | 19,18 % |
| 17 | 510 510 | 92 160 | 18,05 % |

### 5.3 Réplication et élimination

**Proposition 2.** Lorsqu'une nouvelle dimension $q=p_{k+1}$ est introduite, chaque position libre de l'ancienne période est répliquée $q$ fois et exactement une de ces répliques est éliminée.

**Démonstration.** Pour un résidu libre $r$ modulo $P_k$, considérons $r+jP_k$ pour $j=0,\ldots,q-1$. Comme $q$ ne divise pas $P_k$, ces $q$ valeurs parcourent une fois tous les résidus modulo $q$. Exactement l'une d'elles a un reste nul. CQFD.

Ainsi :

$$P_{k+1}=qP_k,\qquad \varphi(P_{k+1})=(q-1)\varphi(P_k).$$

Exemple : les résidus libres modulo 6 sont 1 et 5. Leur réplication sur cinq blocs donne $1,5,7,11,13,17,19,23,25,29$. La nouvelle dimension 5 supprime 5 et 25. Les écarts adjacents sont alors fusionnés. Ce processus explique la dynamique des cycles d'écarts étudiée notamment par Holt et Rudd [3].

### 5.4 Émergence du prochain référent

**Proposition 3.** Si les dimensions actives sont les $k$ premiers nombres premiers, alors :

$$p_{k+1}=\min(S_k\setminus\lbrace1\rbrace).$$

**Démonstration.** Soit $q$ le plus petit entier libre supérieur à 1. S'il était composé, on pourrait l'écrire $q=ab$, avec $1<a,b<q$. Puisque $q$ est premier avec $P_k$, ses facteurs $a$ et $b$ le sont aussi. L'entier $a$ serait donc une position libre supérieure à 1 et strictement inférieure à $q$, contradiction. Ainsi $q$ est premier. Aucun premier déjà introduit n'appartient à $S_k$ ; tout autre premier y appartient. Le minimum est donc le prochain premier. CQFD.

On peut initialiser la construction avec $P_0=1$, puis produire 2, 3, 5, etc. Cette règle est constructive : elle ne requiert pas une liste prédéfinie de tous les nombres premiers. Elle reformule le crible d'Ératosthène et n'établit pas de gain de complexité par rapport aux meilleurs algorithmes existants.

---

## 6. Compter les nombres premiers par les restes

### 6.1 Fonction d'occupation

Pour tout entier positif $n$, posons :

$$A_k(n)=\prod_{i=1}^k(1-\mathbf1_{p_i\mid n}).$$

Le symbole $\mathbf1_{p\mid n}$ vaut 1 lorsque $p$ divise $n$, et 0 sinon. Ainsi $A_k(n)$ vaut 1 si $n$ est libre, et 0 s'il est occupé. Pour $x\ge0$ réel, le comptage des positions libres est :

$$C_k(x)=\sum_{1\le n\le x} A_k(n).$$

### 6.2 Inclusion-exclusion et formule exacte

La fonction de Möbius $\mu(d)$ vaut $(-1)^j$ lorsque $d$ est le produit de $j$ premiers distincts, et zéro si un carré premier divise $d$ ; $\mu(1)=1$. Tout diviseur du primoriel est sans facteur carré.

**Proposition 4.**

$$\boxed{C_k(x)=\sum_{d\mid P_k}\mu(d)\left\lfloor\frac{x}{d}\right\rfloor.}$$

**Démonstration.** Développer le produit définissant $A_k(n)$ revient à choisir, pour chaque premier, soit 1, soit l'indicateur de divisibilité avec un signe moins. Le produit des premiers sélectionnés forme un diviseur $d$ de $P_k$ et le signe est $\mu(d)$. Il existe exactement $\lfloor x/d\rfloor$ multiples positifs de $d$ jusqu'à $x$. La sommation donne la formule. CQFD.

Pour les dimensions 2 et 3, on retrouve simplement :

$$C_2(x)=\lfloor x\rfloor-\lfloor x/2\rfloor-\lfloor x/3\rfloor+\lfloor x/6\rfloor.$$

Les multiples de 6 doivent être rajoutés parce qu'ils ont été soustraits deux fois. C'est le principe d'inclusion-exclusion.

### 6.3 Le seuil de la racine carrée

**Proposition 5 (crible de Legendre).** Pour $x\ge1$, choisissons $k=\pi(\sqrt{x})$. Alors :

$$\boxed{\pi(x)=k-1+C_k(x).}$$

**Démonstration.** Tout entier composé $n\le x$ possède un facteur premier inférieur ou égal à $\sqrt n\le\sqrt x$. Il est donc éliminé. Les survivants sont 1 et les premiers supérieurs à $\sqrt x$ et inférieurs ou égaux à $x$. Leur nombre est $1+\pi(x)-k$. CQFD.

Exemple : pour $x=100$, les dimensions nécessaires sont 2, 3, 5 et 7. Il reste 22 positions libres, dont 1 et 21 nombres premiers supérieurs à 7. En ajoutant les quatre premiers déjà connus et en retirant 1, on retrouve 25.

### 6.4 Le terme correctif modulaire

La partie fractionnaire d'un réel $t$ est $\lbrace t\rbrace=t-\lfloor t\rfloor$. Pour un entier $x$ et un entier positif $d$, on a $\lbrace x/d\rbrace=(x\bmod d)/d$.

En remplaçant les parties entières dans la proposition 4 :

$$C_k(x)=xD_k-R_k(x),$$

avec

$$\boxed{R_k(x)=\sum_{d\mid P_k}\mu(d)\left\lbrace\frac{x}{d}\right\rbrace.}$$

Pour un entier $x$, c'est exactement une somme alternée de restes normalisés :

$$R_k(x)=\sum_{d\mid P_k}\mu(d)\frac{x\bmod d}{d}.$$

En prenant $k=\pi(\sqrt{x})$ :

$$\boxed{\pi(x)=k-1+xD_k-R_k(x).}$$

L'équation est exacte, pas une approximation. L'hypothèse de Riemann est donc équivalente à la borne suivante :

$$\left|k-1+xD_k-R_k(x)-\mathrm{Li}(x)\right|\le B\sqrt{x}\log x$$

pour une constante $B$ indépendante de $x$, à partir d'un certain seuil. Cette reformulation ne prouve pas la borne : elle donne une cible précise pour l'analyse des restes.

---

## 7. Corrélations et variance des restes

### 7.1 Que mesure une covariance ?

Une covariance indique si deux quantités ont tendance à varier ensemble autour de leurs moyennes. Une covariance nulle indique une absence de corrélation linéaire, pas nécessairement une indépendance complète. Ici, l'expérience consiste à choisir un entier $X$ uniformément parmi $0,1,\ldots,P_k-1$. Toutes les affirmations statistiques de cette section se réfèrent à cet échantillonnage précis.

Pour deux diviseurs positifs $a$ et $b$ de $P_k$, posons $U_a=(X\bmod a)/a$ et $U_b=(X\bmod b)/b$.

**Proposition 6.**

$$\boxed{\mathrm{Cov}(U_a,U_b)=\frac{\gcd(a,b)^2-1}{12ab}.}$$

**Démonstration.** Soit $g=\gcd(a,b)$ et $T=X\bmod g$. Conditionnellement à $T=t$, écrivons :

$$X\bmod a=t+gI,\qquad X\bmod b=t+gJ.$$

Les variables $I$ et $J$ sont uniformes et indépendantes sur des ensembles de cardinalités $a/g$ et $b/g$ : ces deux modules sont premiers entre eux, et l'échantillonnage couvre un nombre entier de périodes communes. La covariance conditionnelle est donc nulle. Les espérances conditionnelles de $U_a$ et $U_b$ varient respectivement comme $t/a$ et $t/b$, à des constantes près. Par la loi de covariance totale :

$$\mathrm{Cov}(U_a,U_b)=\frac{\mathrm{Var}(T)}{ab}.$$

La variance d'une variable uniforme sur $\lbrace0,\ldots,g-1\rbrace$ vaut $(g^2-1)/12$, ce qui donne le résultat. CQFD.

Exemple : les restes modulo 2 et 3 sont indépendants sur une période de 6. Les restes modulo 6 et 10 partagent une composante de parité et leur covariance normalisée vaut $(4-1)/(12\times6\times10)=1/240$.

### 7.2 Espérance exacte du terme correctif

Pour tout $d\mid P_k$, la moyenne de $(X\bmod d)/d$ vaut $(d-1)/(2d)$. Pour $k\ge1$ :

$$\begin{aligned}
\mathbb E[R_k(X)]&=\frac12\sum_{d\mid P_k}\mu(d)-\frac12\sum_{d\mid P_k}\frac{\mu(d)}d\\
&=-\frac{D_k}{2}.
\end{aligned}$$

En effet, la première somme vaut $(1-1)^k=0$, et la seconde vaut $D_k$. Le cas $k=0$ est exclu de cette identité discrète.

### 7.3 Variance exacte sur une période

**Proposition 7.** Pour $k\ge1$ :

$$\boxed{\mathrm{Var}(R_k(X))=\frac{2^kD_k-D_k^2}{12}.}$$

**Démonstration.** Par bilinéarité de la covariance et proposition 6 :

$$12\mathrm{Var}(R_k)=\sum_{a,b\mid P_k}\mu(a)\mu(b)\frac{\gcd(a,b)^2}{ab}-D_k^2.$$

Le primoriel étant sans facteur carré, la double somme se factorise premier par premier. Pour chaque $p$, les quatre possibilités de présence dans $a$ et $b$ contribuent respectivement $1,-1/p,-1/p,1$. La somme locale est donc $2(1-1/p)$. Le produit de ces sommes vaut $2^kD_k$. CQFD.

Cette formule ne signifie pas que le terme correctif est faible en valeur absolue sur tout intervalle. Elle décrit sa dispersion quadratique moyenne sur une période complète. L'écart-type vaut la racine carrée de cette variance.

### 7.4 Une symétrie exacte

Pour les entiers $0\le x<P_k$, la réflexion $n\mapsto P_k-n$ préserve la coprimalité. Elle associe les positions libres de 1 à $x$ à celles de $P_k-x$ à $P_k-1$. On obtient :

$$C_k(P_k-1-x)=\varphi(P_k)-C_k(x).$$

En utilisant $R_k(x)=xD_k-C_k(x)$, il en résulte :

$$\boxed{R_k(P_k-1-x)=-D_k-R_k(x).}$$

La distribution complète est symétrique autour de $-D_k/2$. Cette compensation exacte à grande échelle ne garantit pas une compensation dans le début de la période.

---

## 8. Récurrence et interprétation spectrale

### 8.1 Une différence entre deux échelles

Les diviseurs de $P_{k+1}=qP_k$ se séparent en anciens diviseurs $d$ et nouveaux diviseurs $qd$, de signes de Möbius opposés. Par conséquent, pour tout réel $x\ge0$ :

$$\boxed{R_{k+1}(x)=R_k(x)-R_k(x/q).}$$

Avec $R_0(x)=\lbrace x\rbrace$, cette relation décrit l'ensemble de la construction. De même, $C_{k+1}(x)=C_k(x)-C_k(x/q)$ : les multiples de $q$ encore libres correspondent aux anciens survivants inférieurs à $x/q$.

**Interprétation.** À chaque étape, on soustrait une version dilatée sur l'axe horizontal de la fonction précédente. Le référentiel devient un système dynamique de changements d'échelle successifs.

### 8.2 Les premiers comme opérateurs

Posons $T_pf(x)=f(x/p)$ et notons $I$ l'opérateur identité. Alors :

$$R_k(x)=\left[\prod_{j=1}^k(I-T_{p_j})\right]f(x),\qquad f(x)=\lbrace x\rbrace.$$

Ces opérateurs commutent. Dans la coordonnée logarithmique $t=\log x$, le changement d'échelle devient une translation de $\log p$.

Une composante harmonique $e^{i\omega t}$ est multipliée par $1-e^{-i\omega\log p}$. La réponse formelle du filtre fini est donc :

$$H_k(\omega)=\prod_{j=1}^k(1-e^{-i\omega\log p_j}),$$

et son amplitude normalisée est :

$$\frac{|H_k(\omega)|}{2^k}=\prod_{j=1}^k\left|\sin\left(\frac{\omega\log p_j}{2}\right)\right|.$$

Chaque filtre annule certaines fréquences, mais peut en amplifier d'autres avant normalisation. Le signal de parties fractionnaires exprimé sur tout l'axe logarithmique n'est pas nécessairement intégrable au carré : cette interprétation porte sur l'action du filtre fini sur des harmoniques, et non sur une décomposition de Fourier globale supposée sans justification.

### 8.3 Périodes incommensurables

Si deux premiers distincts $p$ et $q$ satisfaisaient $\log p/\log q=a/b$ pour deux entiers positifs, alors $p^b=q^a$, ce qui contredit l'unicité de la factorisation. Les longueurs de translation logarithmiques sont donc incommensurables deux à deux. Plus généralement, une relation linéaire entière entre les logarithmes de premiers distincts implique que tous les coefficients sont nuls.

L'incommensurabilité ne prouve pas que les interférences se compensent uniformément. Il reste à contrôler leur effet sur le signal réel, notamment aux basses fréquences et lorsque le nombre de filtres augmente.

### 8.4 Un lien avec la fonction zêta, par transformation de Mellin

La transformation de Mellin est l'analogue d'une analyse fréquentielle adaptée aux changements d'échelle. Pour $0<\mathrm{Re}(s)<1$, l'intégrale classique suivante converge :

$$\int_0^\infty \lbrace x\rbrace x^{-s-1}\,dx=-\frac{\zeta(s)}s.$$

Elle s'obtient en écrivant la partie fractionnaire comme $x-\lfloor x\rfloor$, en intégrant sur les intervalles entre entiers et en prolongeant l'identité usuelle de zêta. La convergence découle de $\lbrace x\rbrace=x$ près de zéro et de $0\le\lbrace x\rbrace<1$ à l'infini.

Un changement de variable dans chaque terme de la somme finie de $R_k$ donne alors :

$$\int_0^\infty R_k(x)x^{-s-1}\,dx=-\frac{\zeta(s)}s\prod_{j=1}^k(1-p_j^{-s}).$$

Pour une dimension finie, les facteurs supplémentaires ne s'annulent pas dans la bande $0<\mathrm{Re}(s)<1$. Les zéros de cette transformée dans la bande sont donc exactement ceux de zêta. Cette identité établit un lien structurel précis avec le problème initial, mais ne localise pas ces zéros. Passer à un produit infini dans cette bande demanderait une justification supplémentaire ; la convergence du produit d'Euler usuel n'y est pas garantie.

---

## 9. Le véritable obstacle : les fluctuations locales

### 9.1 Deux échelles radicalement différentes

Pour un entier $x$, le comptage exact demande seulement les dimensions premières jusqu'à $\sqrt{x}$. Pourtant, leur période globale est de l'ordre de $\exp(\sqrt{x})$ au sens logarithmique : $\log P_k\sim\sqrt{x}$ pour $k=\pi(\sqrt{x})$. Cela découle du théorème des nombres premiers sous sa forme $\vartheta(y)=\sum_{p\le y}\log p\sim y$.

Pour $x=100$, on utilise une période de 210. Pour $x=1\,000$, les onze dimensions jusqu'à 31 donnent une période de 200 560 490 130. Le segment étudié ne représente alors qu'une fraction infime de cette période.

L'indépendance sur une période complète ne permet donc pas de supposer que les mêmes propriétés statistiques sont valables dans le segment initial $[1,x]$. Les bornes moyennes n'impliquent pas de bornes ponctuelles sur des segments particuliers.

### 9.2 Le terme correctif possède un biais dominant

Le troisième théorème de Mertens affirme :

$$\prod_{p\le y}(1-1/p)\sim\frac{e^{-\gamma}}{\log y},$$

où $\gamma\approx0,577216$ est la constante d'Euler-Mascheroni. Pour $y=\sqrt{x}$, cela donne :

$$xD_{\pi(\sqrt{x})}\sim2e^{-\gamma}\frac{x}{\log x}.$$

Or $\pi(x)\sim x/\log x$ et $\pi(\sqrt{x})=o(x/\log x)$. La formule exacte de comptage entraîne donc :

$$\boxed{R_{\pi(\sqrt{x})}(x)\sim(2e^{-\gamma}-1)\frac{x}{\log x}.}$$

Le coefficient vaut environ 0,122919. Le terme correctif contient donc une composante systématique dont l'échelle $x/\log x$ est asymptotiquement bien supérieure à $\sqrt{x}\log x$.

Il serait faux de chercher à démontrer que $R_k(x)$ lui-même est d'ordre racine carrée pour ce choix de $k$. Le terme à contrôler est le résidu **après** correction du biais :

$$E(x)=R_k(x)-[k-1+xD_k-\mathrm{Li}(x)].$$

Par construction, $E(x)=\mathrm{Li}(x)-\pi(x)$. Il s'agit exactement de l'erreur que l'on souhaite borner. Cette identité définit une cible, mais ne constitue pas une méthode indépendante pour la contrôler.

### 9.3 Limites des estimations naïves

La somme de $R_k$ comporte $2^k$ termes ; une borne immédiate pour les $x$ entiers est $|R_k(x)|\le2^k-1$ puisque le terme $d=1$ est nul. Cette borne est inutilisable à l'échelle voulue. Les cribles classiques rencontrent également des limitations liées à la parité du nombre de facteurs premiers, en particulier lorsqu'ils ne disposent que d'informations locales de divisibilité.

La recherche doit donc porter sur des compensations uniformes et sur des informations supplémentaires, pas seulement sur la densité des positions libres.

---

## 10. La piste de Möbius

### 10.1 Transformer les entiers en un signal signé

La fonction de Möbius associe à chaque entier une signature :

$$\mu(n)=\begin{cases}1&n=1,\\0&\text{si un carré premier divise }n,\\(-1)^j&\text{si }n\text{ est le produit de }j\text{ premiers distincts}.\end{cases}$$

| Entier | Factorisation | $\mu(n)$ |
|---:|---|---:|
| 1 | Produit vide | +1 |
| 2 | 2 | −1 |
| 4 | $2^2$ | 0 |
| 6 | $2\times3$ | +1 |
| 12 | $2^2\times3$ | 0 |
| 30 | $2\times3\times5$ | −1 |
| 210 | $2\times3\times5\times7$ | +1 |

Le signal est cumulable : $M(x)=\sum_{n\le x}\mu(n)$. Si les contributions positives et négatives s'équilibrent suffisamment vite, $M(x)$ demeure petit relativement à $x$.

### 10.2 Décrire Möbius exclusivement par des conditions modulaires

Pour chaque premier $p$, définissons un facteur local :

$$f_p(n)=1-2\mathbf1_{p\mid n}+\mathbf1_{p^2\mid n}.$$

Il vaut 1 si $p$ ne divise pas $n$, −1 si $p$ divise $n$ mais pas $p^2$, et 0 si $p^2$ divise $n$. Ainsi :

$$\mu(n)=\prod_{p\mid n} f_p(n).$$

On peut aussi écrire le produit sur tous les premiers $p\le n$, les autres facteurs valant 1. Pour $n=1$, le produit est vide.

Le produit tronqué $\mu_k(n)=\prod_{i=1}^k f_{p_i}(n)$ est périodique modulo $P_k^2$. Sur une période complète, l'indépendance des résidus modulo $p_i^2$ donne :

$$\mathbb E[\mu_k]=\prod_{i=1}^k(1-1/p_i)^2=D_k^2,$$

$$\mathbb E[\mu_k^2]=\prod_{i=1}^k(1-1/p_i^2).$$

Ces identités sont exactes mais ne portent que sur la fonction tronquée. Pour retrouver $\mu(n)$, il faut prendre en compte tous les facteurs premiers de $n$. Par exemple, le premier $q>p_k$ a une signature tronquée +1 et une signature réelle −1. Même si $p_k$ atteint $\sqrt{x}$, un facteur premier plus grand peut encore modifier le signe de $\mu(n)$ pour $n\le x$. Le passage du modèle tronqué au signal complet est un problème central.

### 10.3 Une seconde équivalence avec Riemann

Un résultat classique de Littlewood établit :

$$\boxed{\mathrm{HR}\iff\forall\varepsilon>0,\quad M(x)=O(x^{1/2+\varepsilon}).}$$

Autrement dit, pour tout $\varepsilon>0$, il doit exister une constante $B_\varepsilon$ telle que $|M(x)|\le B_\varepsilon x^{1/2+\varepsilon}$ pour tout $x\ge1$. La constante peut dépendre d'epsilon, mais pas de $x$.

Cette formulation ne demande pas de compter directement les nombres premiers. Elle permet d'étudier la compensation des contributions de tous les entiers, ce qui est particulièrement fidèle à l'intuition de départ.

Le lien analytique est $\sum_{n\ge1}\mu(n)n^{-s}=1/\zeta(s)$ pour $\mathrm{Re}(s)>1$. La sommation partielle montre qu'une borne sur $M$ de l'ordre $x^{1/2+\varepsilon}$ pour tout epsilon permettrait de prolonger cette série à $\mathrm{Re}(s)>1/2$ ; l'identité avec le réciproque de zêta exclurait alors des zéros dans ce demi-plan. La symétrie de l'équation fonctionnelle donne l'autre moitié de la bande. La réciproque est le résultat classique de Littlewood ; elle n'est pas redémontrée ici.

**Attention :** la conjecture de Mertens, qui imposait $|M(x)|<\sqrt{x}$ pour $x>1$, est plus forte et a été réfutée par Odlyzko et te Riele en 1985 [7]. Notre objectif n'est pas de rétablir cette conjecture. Les observations numériques d'un rapport $|M(x)|/\sqrt{x}$ inférieur à 1 ne constituent pas un argument en faveur de cette borne plus forte.

## 11. Expérimentation reproductible

### 11.1 Le prototype Python

Le fichier compagnon `src/modular_research.py` est un laboratoire expérimental autonome, compatible avec Python 3.10 et les versions ultérieures, sans dépendances externes. Il fournit deux commandes :

```bash
python src/modular_research.py verify --k 7
python src/modular_research.py scan --limit 1000000 --epsilon 0.05
```

La première commande vérifie les identités modulaires. La seconde construit un crible, calcule les signatures de Möbius et mesure la somme cumulative $M(x)$. Les commandes produisent des résultats séparés par des points-virgules, faciles à importer dans un tableur ou à exploiter dans un notebook.

Les deux commandes ont été réexécutées lors de la préparation de cette version du document. Les tableaux suivants en reproduisent les sorties, arrondies pour faciliter la lecture.

### 11.2 Vérification des périodes primorielles

| $k$ | $P_k$ | Variance exacte | Variance décimale | Résultat |
|---:|---:|---:|---:|---|
| 1 | 2 | 1/16 | 0,062500000 | Conforme |
| 2 | 6 | 11/108 | 0,101851852 | Conforme |
| 3 | 30 | 116/675 | 0,171851852 | Conforme |
| 4 | 210 | 368/1225 | 0,300408163 | Conforme |
| 5 | 2 310 | 3264/5929 | 0,550514421 | Conforme |
| 6 | 30 030 | 1021952/1002001 | 1,019911158 | Conforme |
| 7 | 510 510 | 556826624/289578289 | 1,922888024 | Conforme |

Le programme parcourt tous les entiers de 0 à $P_k-1$ et calcule la moyenne et la variance par une arithmétique entière et rationnelle exacte. Il effectue aussi des vérifications indépendantes de la somme des restes et de sa récurrence : exhaustives pour $k\le4$, échantillonnées pour les dimensions suivantes. Les covariances sont directement contrôlées pour toutes les paires de diviseurs lorsque $k\le3$.

Cette distinction est importante : toutes les moyennes et variances du tableau ont été contrôlées sur des périodes complètes, mais toutes les identités intermédiaires n'ont pas été testées exhaustivement aux plus grandes dimensions. Les démonstrations de la section 7 sont générales indépendamment des expériences.

### 11.3 Exploration de la compensation de Möbius

| Limite $x$ | $\pi(x)$ | $k=\pi(\sqrt{x})$ | $M(x)$ | Maximum de $\lvert M(n)\rvert/\sqrt n$ sur le bloc | $R_k(x)$ approx. |
|---:|---:|---:|---:|---:|---:|
| 10 | 4 | 2 | −1 | 1,000000 | 0,333333 |
| 100 | 25 | 4 | 1 | 0,832050 | 0,857143 |
| 1 000 | 168 | 11 | 2 | 0,567105 | −5,147849 |
| 10 000 | 1 229 | 25 | −23 | 0,472203 | −1,827095 |
| 100 000 | 9 592 | 65 | −48 | 0,462977 | 123,938697 |
| 1 000 000 | 78 498 | 168 | 212 | 0,437776 | 2 634,263507 |

Les blocs successifs sont $[1,10]$, $[11,100]$, $[101,1000]$, etc. Le terme correctif est calculé à partir de l'identité $R_k(x)=xD_k-(\pi(x)-k+1)$, avec $D_k$ en virgule flottante. Il ne s'agit donc pas d'une évaluation indépendante des $2^k$ termes de la somme à cette échelle.

Représentation textuelle des maxima normalisés :

```text
         1–10  ████████████████████  1,0000
       11–100  █████████████████     0,8321
    101–1 000  ███████████           0,5671
 1 001–10 000  █████████             0,4722
10 001–100 000 █████████             0,4630
100 001–1 M    █████████             0,4378
```

La diminution observée sur ces six blocs ne constitue ni une tendance démontrée ni une preuve. Les sommes de Möbius peuvent fluctuer à des échelles très supérieures, et des résultats similaires ont déjà été obtenus par des calculs bien plus vastes dans la littérature. Le rôle de cette expérience est de vérifier notre pipeline, non d'établir un record numérique.

### 11.4 Petit exemple reproductible sans le prototype

Le code suivant illustre le comptage par les résidus et la variance sur une période. Il n'utilise que des entiers et des fractions exactes :

```python
from fractions import Fraction
from math import gcd, prod

primes = [2, 3, 5]
P = prod(primes)
D = Fraction(prod(p - 1 for p in primes), P)

C = 0
R = []
for x in range(P):
    if x > 0 and gcd(x, P) == 1:
        C += 1
    R.append(x * D - C)

mean = sum(R) / P
variance = sum((r - mean)**2 for r in R) / P

assert mean == -D / 2
assert variance == (2**len(primes) * D - D**2) / 12
assert all(R[P - 1 - x] == -D - R[x] for x in range(P))
print(P, D, mean, variance)
# 30 4/15 -2/15 116/675
```

---

## 12. Programme de recherche

### 12.1 Axe A — Décrire les corrélations sur des fenêtres locales

La formule de covariance de la section 7 est valable sur une période complète. Nous devons maintenant mesurer et comprendre sa déformation sur une fenêtre d'entiers $I=[a,a+L-1]$ de longueur $L$.

Pour chaque couple de modules $d,e$, définir la covariance empirique sur $I$ et la comparer à la covariance théorique sur une période complète. La période commune est $\mathrm{ppcm}(d,e)$, où ppcm désigne le plus petit commun multiple. Si la fenêtre contient exactement un nombre entier de périodes communes, les valeurs coïncident ; sinon, un terme de bord apparaît.

Une première borne élémentaire est disponible : pour une fonction périodique $h$ de période $m$ à valeurs dans $[0,1]$, la différence entre sa moyenne sur une fenêtre de longueur $L$ et sa moyenne périodique vaut au plus $\min(1,m/L)$. En effet, on décompose la fenêtre en périodes entières et en un reste de longueur strictement inférieure à $m$ ; seules les contributions de ce reste peuvent différer. Appliquée aux restes normalisés et à leurs produits, cette estimation donne une borne grossière de $3\min(1,\mathrm{ppcm}(d,e)/L)$ pour la différence des covariances. Elle est utile pour les petits modules mais devient insuffisante pour les grands.

**Question A :** les signes de Möbius et les relations entre modules permettent-ils d'améliorer ces bornes de bord après sommation, en exploitant la structure récursive plutôt qu'en additionnant les erreurs absolues ?

### 12.2 Axe B — Étudier la transition entre deux dimensions

La récurrence $R_{k+1}(x)=R_k(x)-R_k(x/q)$ fournit un point de départ naturel. Il faut distinguer trois quantités : la composante moyenne, les oscillations périodiques et les effets de bord associés au seuil $x$.

L'expérience consiste à mesurer les erreurs sur les mêmes fenêtres avant et après l'ajout d'un premier. Elle doit inclure les cas où les deux termes se compensent et ceux où ils se renforcent. Une propriété moyenne ne pourra pas être utilisée comme hypothèse d'induction sans contrôler les cas défavorables.

**Question B :** existe-t-il une quantité auxiliaire, plus informative que la seule variance globale, dont la récurrence contrôle uniformément l'erreur sur les fenêtres pertinentes ?

### 12.3 Axe C — Analyser les fréquences et les changements d'échelle

Les produits finis de filtres peuvent être étudiés par des transformations de Fourier discrètes sur de petites périodes, puis par des transformations de Mellin pondérées sur des intervalles logarithmiques.

Les expériences doivent mesurer à la fois l'atténuation et l'amplification. Le choix de la mesure, des poids, de la normalisation et du domaine est indispensable : une fréquence qui semble atténuée après division par $2^k$ peut correspondre à une amplitude absolue croissante. L'identité de Mellin de la section 8 fournit une référence analytique indépendante pour vérifier les transformations.

**Question C :** des estimations quantitatives sur les interactions entre les longueurs $\log p$ peuvent-elles donner des bornes utiles sur une fonction arithmétique réelle, plutôt que sur le seul produit de filtres normalisé ?

### 12.4 Axe D — Étudier la compensation des signatures de Möbius

L'objectif est de comparer les signatures tronquées $\mu_k$ aux signatures complètes $\mu$, et d'examiner leurs sommes cumulatives, leurs corrélations à différents décalages et les contributions des facteurs premiers manquants.

Mesures proposées :

- Sommes cumulatives et maxima normalisés par $x^{1/2+\varepsilon}$, pour plusieurs valeurs fixées d'epsilon.
- Sommes sur des fenêtres de longueurs variables, avec points de départ choisis systématiquement et aléatoirement.
- Corrélations des signatures sur différents décalages, en indiquant précisément la normalisation utilisée.
- Erreur entre le produit modulaire tronqué et la fonction de Möbius complète.
- Comparaison avec des modèles de référence, notamment des signatures indépendantes de mêmes proportions marginales, sans supposer que ces modèles représentent la réalité arithmétique.

**Question D :** une relation de récurrence ou une décomposition de la somme de Möbius peut-elle conduire à une borne uniforme de type $x^{1/2+\varepsilon}$ ?

### 12.5 Axe E — Rapprochement avec Nyman–Beurling et Báez-Duarte

La récurrence des parties fractionnaires suggère naturellement d'étudier des combinaisons de fonctions $\lbrace\theta/t\rbrace$ avec différents facteurs d'échelle $\theta$. Le critère de Nyman–Beurling reformule déjà l'hypothèse de Riemann comme un problème d'approximation dans un espace de fonctions de carré intégrable. Báez-Duarte a montré que certaines familles discrètes de dilatations suffisent [4, 5].

Une formulation du critère fort consiste à approcher la fonction indicatrice de $(0,1]$ dans $L^2(0,\infty)$ par des combinaisons linéaires finies des fonctions $t\mapsto\lbrace1/(nt)\rbrace$, avec $n$ entier positif. La convergence de la distance minimale vers zéro est équivalente à HR.

La somme $R_k(1/t)$ appartient à cette famille finie, avec des coefficients de Möbius sur les diviseurs de $P_k$. Cela ne signifie pas qu'elle fournit, à elle seule, les coefficients nécessaires à une approximation convergente. Il faut étudier les normes, les coefficients et les conditions de convergence exigées par le critère.

**Question E :** la structure factorisée des coefficients offre-t-elle une nouvelle façon de construire ou d'analyser des approximants de type Nyman–Beurling ?

### 12.6 La discipline de réfutation

Chaque nouvelle conjecture devra être formulée avec ses quantificateurs, son domaine et ses constantes. Le moteur devra ensuite tenter de la réfuter avant de rechercher une preuve. Un contre-exemple est un résultat utile : il permet d'écarter une fausse intuition ou d'identifier une hypothèse manquante.

La démarche ne consiste pas à ajuster une courbe à des données, puis à déclarer que son comportement se prolongera à l'infini. Elle consiste à découvrir une propriété dont on peut rendre compte par un argument mathématique indépendant des données.

---

## 13. Architecture du laboratoire informatique

### 13.1 Vision

L'application proposée est un moteur de découverte mathématique assistée par ordinateur. L'intuition humaine oriente les questions, le calcul numérique explore les propriétés, les agents de raisonnement proposent des conjectures et des lemmes, et un assistant de preuve formelle vérifie les démonstrations.

```mermaid
flowchart TD
    A[Hypothèse de représentation] --> B[Modèle arithmétique modulaire]
    B --> C[Expériences numériques et spectrales]
    C --> D[Conjectures explicites]
    D --> E[Recherche de contre-exemples]
    E -->|Réfutée| F[Révision ou abandon]
    F --> C
    E -->|Survit aux tests| G[Raisonnement symbolique et lemmes]
    G --> H[Vérification formelle Lean 4]
    H -->|Échec| G
    H -->|Validée| I[Théorème et preuve reproductibles]
```

Un résultat qui survit aux tests reste une conjecture. Il ne change de statut qu'une fois sa preuve vérifiée, que ce soit par un raisonnement mathématique rigoureux ou une formalisation adéquate.

### 13.2 Modules et technologies

| Module | Responsabilité | Technologies envisagées |
|---|---|---|
| Arithmétique | Cribles, résidus, primoriels, signatures | Python, calcul entier exact |
| Expériences | Fenêtres locales, corrélations, statistiques | NumPy, Numba, cribles segmentés |
| Spectral | Fourier, Mellin, normes, approximations | NumPy, SciPy, mpmath |
| Symbolique | Simplification, identité, factorisation | SymPy, SageMath |
| Conjectures | Énoncés structurés et pistes de preuve | Agents LLM, méthodes de recherche symbolique |
| Réfutation | Tests exhaustifs bornés et adversariaux | Python, tests de propriétés |
| Validation | Lemmatisation et preuves formelles | Lean 4, Mathlib |
| Orchestration | Planification, exécution et suivi | Perseverance (option), RabbitMQ |
| Traçabilité | Paramètres, résultats, versions | Git, MLflow (option) |
| Interface | Exploration des expériences | Notebook, Streamlit (option) |

Le calcul sur GPU pourra être étudié pour les tâches réellement parallélisables, après mesure des performances. Le calcul entier exact, les cribles segmentés et les vérifications formelles doivent disposer d'une référence CPU fiable. La parallélisation ne résout pas les obstacles théoriques et ne remplace pas l'analyse de complexité.

### 13.3 Structure proposée du dépôt

```text
evolving-modular-arithmetic/
├── README.md
├── CITATION.cff
├── LICENSE
├── research/
│   ├── evolving_modular_arithmetic_en.md
│   └── evolving_modular_arithmetic_fr.md
├── hypothesis/
│   ├── ema_research_hypotheses_en.md  # Hypothèses de recherche
│   └── ema_research_hypotheses_fr.md
├── results/
│   └── ema_validation_results_en.md  # Rapport de validation
├── src/
│   ├── modular_research.py      # Prototype existant
│   ├── arithmetic/              # Modules futurs
│   ├── modular/
│   ├── spectral/
│   └── conjectures/
├── experiments/                 # Proposé à partir d’ici
│   ├── EXP-001-periods/
│   ├── EXP-002-local-covariance/
│   ├── EXP-003-mobius/
│   └── EXP-004-nyman-beurling/
├── tests/
├── lean/                        # Formalisation à développer
└── references/
```

Seuls `README.md`, `CITATION.cff`, `LICENSE`, le dossier `research/`, le dossier `hypothesis/`, `results/ema_validation_results_en.md` et `src/modular_research.py` existent aujourd'hui ; le reste de cette structure est une proposition, pas un dépôt déjà réalisé. Le prototype Python et le présent document sont les seuls livrables dont l'existence et l'exécution ont été vérifiées pour ce cahier.

### 13.4 Formalisation et prévention des fausses preuves

Lean 4 est un assistant de preuve : son noyau contrôle la validité logique d'un terme de preuve relatif à un énoncé formel. Ce n'est pas un solveur qui garantit de découvrir une preuve d'un problème quelconque. Il faut également vérifier que l'énoncé formalisé correspond exactement à l'énoncé mathématique visé.

La formalisation devrait commencer par les propositions les plus accessibles : cardinalité, génération du prochain premier, inclusion-exclusion, récurrence, covariance et variance. Les conjectures plus ambitieuses ne pourront s'appuyer que sur des lemmes effectivement disponibles et correctement démontrés.

Règles de validation : aucune preuve admise ne doit dépendre d'un `sorry`, d'un axiome ajouté pour contourner le résultat à démontrer ou d'une reformulation plus faible que la cible. Les dépendances et axiomes doivent être audités ; les versions des outils et bibliothèques doivent être fixées. Les vérifications numériques peuvent servir de tests, mais ne valent pas preuve universelle.

### 13.5 Feuille de route

| Phase | Livrable et critère de succès | État |
|---|---|---|
| 1. Modèle | Définitions et identités exactes documentées | Réalisé dans ce cahier |
| 2. Prototype | Calculs de référence et reproduction des tables | Réalisé sur le domaine indiqué |
| 3. Revue scientifique | Comparaison précise avec les théorèmes existants | Préliminaire |
| 4. Analyse locale | Mesures reproductibles des erreurs de bord, cas défavorables inclus | À réaliser |
| 5. Analyse spectrale | Normes et transformations validées contre des références analytiques | À réaliser |
| 6. Conjectures | Énoncés explicites, tests et contre-exemples documentés | À réaliser |
| 7. Formalisation | Lemmatisation et compilation Lean, audit des dépendances | À réaliser |
| 8. Résultat de recherche | Nouvelle borne démontrée ou obstacle précisément caractérisé | Objectif, sans garantie |

Le succès du projet ne doit pas être conditionné uniquement à l'obtention d'une nouvelle preuve de Riemann. Un nouveau résultat local, une méthode de calcul utile ou une synthèse pédagogique rigoureuse constitueraient aussi des contributions, selon leur originalité et leur portée.

---

## 14. Travaux antérieurs et positionnement scientifique

Plusieurs composantes de cette démarche appartiennent déjà à la théorie des nombres. Une recherche bibliographique préliminaire a permis d'identifier les rapprochements suivants.

| Sujet | Travaux ou résultats de référence | Relation avec notre modèle |
|---|---|---|
| Crible d'Ératosthène et crible de Legendre | Arithmétique élémentaire et théorie des cribles [6] | Élimination récursive des multiples et comptage exact. |
| Théorème chinois des restes | Résultat classique [6] | Produit de coordonnées modulaires et indépendance sur une période complète. |
| Montgomery et Vaughan (1986) [2] | Distribution des résidus réduits | Référence importante pour les moments et fluctuations des ensembles de survivants. |
| Holt et Rudd (2014) [3] | Dynamique du crible et écarts | Construction par réplication et fusion des cycles d'écarts. |
| Critère de Nyman–Beurling, Báez-Duarte [4, 5] | Approximation par des parties fractionnaires dilatées | Lien direct avec l'approche par changements d'échelle. |
| Von Koch et Littlewood [6] | Équivalences arithmétiques de HR | Cibles de comptage des premiers et de compensation de Möbius. |
| Jean-Louis Nicolas (1983) [11] | Fonction indicatrice d'Euler sur les primoriels | Autre équivalence de HR dans la structure primorielle. |

Le critère de Nicolas est particulièrement proche de l'idée d'une représentation primorielle. Il affirme que HR équivaut à :

$$\frac{P_k}{\varphi(P_k)}>e^\gamma\log\log P_k\quad\text{pour tout }k\ge2.$$

Comme $P_k/\varphi(P_k)=1/D_k$, ce critère porte directement sur la densité de positions libres de notre référentiel. Il constitue une troisième voie possible, complémentaire des deux axes principaux de ce cahier. Il est déjà démontré dans la littérature et n'est pas une conséquence nouvelle de notre exploration.

La revue n'est pas exhaustive. En particulier, il reste à comparer en détail les formules de covariance et de variance de la section 7 aux résultats généraux de la littérature sur les résidus réduits, ainsi qu'aux estimations portant sur des intervalles courts.

La contribution potentielle de notre démarche résiderait dans une articulation utile entre représentation récursive, corrélations modulaires, analyse spectrale et formalisation automatisée, ou dans un résultat nouveau découlant de cette articulation. À ce stade, cette originalité n'est pas établie.

---

## 15. Bilan et conditions de publication

### 15.1 État des résultats

| Affirmation | Statut |
|---|---|
| La primalité ne dépend pas de la base d'écriture. | Fait élémentaire. |
| Le référentiel de résidus se construit par réplication et élimination. | Démontré, reformulation classique. |
| La prochaine dimension première est le plus petit entier libre supérieur à 1. | Démontré, reformulation du crible. |
| Le comptage s'exprime par une somme de restes modulaires. | Démontré, conséquence de l'inclusion-exclusion. |
| La covariance dépend du PGCD des modules. | Démonstration fournie ; originalité non établie. |
| La variance possède une expression fermée sur une période complète. | Démonstration fournie et tests exacts ; originalité non établie. |
| Les changements d'échelle ont une réponse spectrale factorisée. | Identité d'opérateurs finis démontrée. |
| Le terme correctif possède un biais dominant. | Déduit de résultats asymptotiques classiques. |
| Les maxima normalisés de Möbius diminuent sur les six blocs testés. | Observation numérique finie. |
| Les compensations sur les périodes complètes impliquent les bornes locales recherchées. | Non démontré ; ne découle pas des résultats présentés. |
| La démarche conduit à une nouvelle preuve de HR. | Objectif de recherche, non atteint. |

### 15.2 Publication responsable

Le format approprié à ce stade est un cahier de recherche ouvert, accompagné du code et des résultats reproductibles. Un dépôt Git peut conserver la progression des hypothèses et des réfutations. Une archive versionnée peut servir à dater le travail, sans qu'elle soit confondue avec une validation scientifique.

Avant de soumettre un article de recherche, il faut faire relire les énoncés et les preuves par un spécialiste de théorie des nombres, établir précisément leur relation aux travaux antérieurs, et identifier une contribution mathématique ou informatique distincte. Une question ciblée sur une covariance locale, une borne de bord ou la construction d'approximants pourrait aussi faire l'objet d'un échange scientifique.

Le rôle de l'IA doit être explicite : elle a contribué à la formulation mathématique, aux démonstrations proposées, à la rédaction et au code. L'intuition initiale et l'orientation des questions sont humaines. Les résultats doivent être évalués sur leur validité propre, indépendamment de leur origine.

---

## 16. Conclusion

Le point de départ de cette recherche n'est pas une technique particulière de théorie des nombres, mais une interrogation sur les limites des représentations que nous utilisons pour comprendre le monde.

En privilégiant la structure des nombres composés, nous avons déplacé le problème vers un espace modulaire évolutif. Chaque dimension définit une périodicité et élimine une partie des positions disponibles. Les nouveaux premiers émergent des positions non couvertes par les dimensions existantes. La distribution des nombres premiers peut ainsi être décrite à partir de la dynamique d'occupation de l'espace numérique.

Cette représentation permet d'obtenir des identités exactes et de faire apparaître le rôle des corrélations entre les restes. Elle fournit un lien naturel avec les opérateurs de changement d'échelle, la fonction zêta, les signatures de Möbius et des critères classiques équivalents à l'hypothèse de Riemann.

Elle met aussi en évidence ce que nous n'avons pas résolu. La simplicité de la structure sur une période complète ne garantit pas la simplicité de ses fluctuations sur un intervalle partiel. L'écart entre ces deux échelles est le cœur du programme de recherche proposé.

Le laboratoire informatique doit permettre de confronter cette intuition aux mathématiques, en recherchant des propriétés réfutables, en reproduisant les calculs et en vérifiant les preuves. Son ambition est de rendre explicite et contrôlable le passage de l'observation à la démonstration.

Le principe fondateur reste le suivant : **avant de chercher à résoudre un problème dans un référentiel donné, il convient de se demander quelle part de sa difficulté provient du référentiel lui-même.** Un changement de représentation n'abolit pas la complexité intrinsèque d'un problème, mais il peut révéler des relations que les représentations habituelles rendent difficiles à percevoir.

---

## 17. Glossaire

| Terme ou symbole | Définition accessible |
|---|---|
| Nombre premier | Entier supérieur à 1 ayant exactement deux diviseurs positifs. |
| Nombre composé | Entier supérieur à 1 qui peut s'écrire comme produit de deux entiers supérieurs à 1. |
| Modulo, $n\bmod d$ | Reste entier de la division de $n$ par $d$. |
| Résidu réduit | Résidu premier avec le module. |
| PGCD, $\gcd(a,b)$ | Plus grand entier positif divisant à la fois $a$ et $b$. |
| PPCM | Plus petit multiple positif commun à deux entiers. |
| Primoriel, $P_k$ | Produit des $k$ premiers nombres premiers. |
| Indicatrice d'Euler, $\varphi(m)$ | Nombre d'entiers de 1 à $m$ premiers avec $m$. |
| Densité, $D_k$ | Proportion de positions libres dans une période primorielle. |
| Partie entière, $\lfloor x\rfloor$ | Plus grand entier inférieur ou égal à $x$. |
| Partie fractionnaire, $\lbrace x\rbrace$ | Différence entre $x$ et sa partie entière. |
| Crible | Procédé d'élimination des entiers répondant à certaines conditions de divisibilité. |
| Inclusion-exclusion | Méthode de comptage corrigeant les éléments comptés plusieurs fois. |
| Covariance | Mesure de la variation conjointe de deux quantités autour de leur moyenne. |
| Variance | Moyenne du carré de l'écart à la moyenne. |
| $\pi(x)$ | Nombre de nombres premiers inférieurs ou égaux à $x$. |
| $\zeta(s)$ | Fonction complexe dont les propriétés sont liées à la distribution des premiers. |
| $\mu(n)$ | Fonction de Möbius : signature −1, 0 ou +1 déterminée par la factorisation. |
| $M(x)$ | Somme des valeurs de Möbius jusqu'à $x$. |
| $O(g(x))$ | Borne en ordre de grandeur, à une constante multiplicative près. |
| $o(g(x))$ | Quantité dont le rapport à $g(x)$ tend vers zéro. |
| $f(x)\sim g(x)$ | Le rapport $f(x)/g(x)$ tend vers 1. |
| Transformation de Fourier | Représentation d'une fonction par ses composantes fréquentielles. |
| Transformation de Mellin | Transformation adaptée à l'étude des changements d'échelle. |
| Conjecture | Affirmation proposée mais non encore démontrée. |
| Lemme | Résultat mathématique intermédiaire utilisé pour une démonstration. |
| Lean 4 | Langage et assistant permettant de formaliser et vérifier des preuves. |

---

## 18. Références

Les références suivantes servent à situer le modèle et à retrouver les résultats classiques invoqués. Elles ne constituent pas une revue exhaustive de la théorie des nombres.

1. **Clay Mathematics Institute.** [Riemann Hypothesis](https://www.claymath.org/millennium/riemann-hypothesis/). Énoncé, présentation et statut officiel ; consulté le 27 novembre 2026. La page donne également accès à la description officielle d'Enrico Bombieri et au manuscrit de Riemann de 1859.
2. **Montgomery, H. L. ; Vaughan, R. C.** (1986). « On the distribution of reduced residues ». *Annals of Mathematics*, 123(2), 311–333. [Page de l'article](https://annals.math.princeton.edu/1986/123-2/p04).
3. **Holt, F. B. ; Rudd, H.** (2014). « Eratosthenes sieve and the gaps between primes ». [arXiv:1408.6002](https://arxiv.org/abs/1408.6002).
4. **Báez-Duarte, L.** (2003). « A strengthening of the Nyman-Beurling criterion for the Riemann Hypothesis ». *Rendiconti Lincei*, 14, 5–11. [arXiv:math/0202141](https://arxiv.org/abs/math/0202141).
5. **Báez-Duarte, L.** (2002). « New versions of the Nyman-Beurling criterion for the Riemann hypothesis ». *International Journal of Mathematics and Mathematical Sciences*, 31, 242719. [DOI : 10.1155/S0161171203248](https://doi.org/10.1155/S0161171203248). Voir aussi [Arithmetical Aspects of Beurling's Real Variable Reformulation](https://arxiv.org/abs/math/0011254).
6. **Titchmarsh, E. C. ; Heath-Brown, D. R.** (1986). *The Theory of the Riemann Zeta-function*, deuxième édition, Oxford University Press. Référence classique pour les propriétés de zêta et les équivalences arithmétiques, notamment le §14.25 pour Möbius. Pour l'arithmétique élémentaire : **Apostol, T. M.** (1976), *Introduction to Analytic Number Theory*, Springer.
7. **Odlyzko, A. M. ; te Riele, H. J. J.** (1985). « Disproof of the Mertens conjecture ». *Journal für die reine und angewandte Mathematik*, 357, 138–160.
8. **Lean FRO ; Mathlib Initiative.** (21 novembre 2026). [Lean verification of the Riemann Hypothesis](https://leanprover-community.github.io/blog/posts/riemann-hypothesis/). Déclaration commune sur la validation de la preuve formelle annoncée.
9. **Sutherland, A. V.** (novembre 2026). [Verification files for the Lean proof of the Riemann Hypothesis](https://math.mit.edu/~drew/grh/). Journal de vérification indépendant.
10. **Rubinstein, M.** (novembre 2026). [Alpöge/Claude proof of the Generalized Riemann Hypothesis](https://www.math.uwaterloo.ca/~mrubinst/alpoge_claude_grh/). Guides de lecture et vérifications des versions formelles.
11. **Nicolas, J.-L.** (1983). « Petites valeurs de la fonction d'Euler ». *Journal of Number Theory*, 17(3), 375–388. [DOI : 10.1016/0022-314X(83)90055-0](https://doi.org/10.1016/0022-314X(83)90055-0). Voir également [Small values of the Euler function and the Riemann hypothesis](https://arxiv.org/abs/1202.0729).

**Outils :** [Lean 4](https://lean-lang.org/) et [Mathlib](https://leanprover-community.github.io/).

---

*Fin du cahier de recherche. Les hypothèses, démonstrations et expériences sont présentées avec leur statut respectif. Le document utilise Markdown et LaTeX ; GitHub et les éditeurs Markdown compatibles avec les équations permettent de l'afficher, avec prise en charge de Mermaid selon l'éditeur.*
