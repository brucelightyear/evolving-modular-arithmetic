# Evolving Modular Arithmetic (EMA)

## Hypothèses de recherche sur la représentation des entiers et la distribution des nombres premiers

**Statut :** document de travail — hypothèses à vérifier  
**Objet :** formaliser les intuitions humaines à l’origine du projet et définir les conditions de leur validation ou de leur réfutation.

## 1. Introduction

La distribution des nombres premiers est un problème central de la théorie des nombres. Bien que la primalité soit définie par une propriété élémentaire — un entier supérieur à 1 est premier s’il possède exactement deux diviseurs positifs, 1 et lui-même — la distribution de ces entiers présente des fluctuations difficiles à caractériser.

L’hypothèse de Riemann porte sur les zéros non triviaux de la fonction zêta et possède des formulations équivalentes concernant la précision avec laquelle on peut estimer le nombre de nombres premiers inférieurs à une valeur donnée.

Le projet **Evolving Modular Arithmetic (EMA)** prend comme point de départ une question plus générale : quelle part de la difficulté rencontrée dans l’étude d’un phénomène provient des représentations mathématiques choisies pour le décrire ?

Les systèmes de numération usuels reposent sur une base constante. Ils sont particulièrement adaptés à la représentation positionnelle des entiers, mais ne rendent pas directement visible l’ensemble de leurs relations de divisibilité. Une représentation fondée sur des bases variables, des dimensions évolutives ou des résidus modulaires pourrait rendre certaines de ces relations plus accessibles.

Il ne s’agit pas de supposer que la primalité dépend du système de numération. Les propriétés arithmétiques des entiers sont invariantes sous un changement de représentation fidèle. L’hypothèse est plutôt qu’un autre référentiel pourrait faciliter l’identification et la démonstration de propriétés qui restent difficiles à mettre en évidence dans un cadre donné.

Trois intuitions humaines successives constituent la prémisse de cette démarche. Leur formalisation, leur exploration et leur mise à l’épreuve sont réalisées avec l’appui de l’intelligence artificielle et d’outils mathématiques et computationnels. Les hypothèses suivantes sont des reformulations scientifiques de ces intuitions, et non des citations littérales.

## 2. Hypothèse H1 — Pertinence d’une représentation à bases variables

### Énoncé

> L’irrégularité apparente de la distribution des nombres premiers pourrait être, en partie, liée au choix de notre système de représentation des entiers. Les systèmes de numération positionnels à base constante privilégient une structure fondée sur les puissances d’une même base. Une représentation à bases variables, davantage adaptée à la structure multiplicative des entiers, pourrait révéler des régularités autrement difficiles à observer.

### Fondement mathématique

Dans une base constante $b$, un entier est représenté par :

$$
n=\sum_{j=0}^{m}a_j b^j.
$$

Dans un système positionnel à bases mixtes, les poids peuvent plutôt être définis par :

$$
w_0=1,\qquad w_j=\prod_{i=1}^{j}b_i,\qquad n=\sum_{j=0}^{m}a_jw_j,
$$

avec $b_i\geq 2$ et $0\leq a_j<b_{j+1}$. En choisissant les bases successives comme les nombres premiers, on obtient les poids primoriels : 1, 2, 6, 30, 210, 2310, etc.

Ce système positionnel doit être distingué de la représentation par résidus du projet EMA : les deux exploitent des modules ou des bases variables, mais leurs coordonnées ne sont pas les mêmes.

### Protocole de vérification

- Comparer les représentations à base constante, à bases mixtes primorielles et par résidus sur les mêmes ensembles d’entiers.
- Définir avant l’expérience les régularités recherchées : périodicité, complexité de description des motifs, prédictibilité des positions admissibles ou précision des bornes.
- Mesurer les coûts de construction, de conversion et de calcul, à information arithmétique et budget de ressources comparables.
- Vérifier si les régularités restent utiles sur des domaines plus grands que ceux ayant servi à les découvrir.

### Critère de validation ou de réfutation

H1 serait étayée si une représentation alternative permettait de produire des invariants, des prédictions ou des bornes plus accessibles selon des critères explicites, sans simplement encoder à l’avance les propriétés recherchées. Elle serait affaiblie si les gains disparaissaient après prise en compte de l’information préalable et du coût de conversion, ou si les mêmes résultats étaient obtenus aussi simplement par les méthodes de référence.

### Statut initial

L’existence de représentations à bases variables est établie. Leur supériorité éventuelle pour étudier la distribution des nombres premiers reste à démontrer.

## 3. Hypothèse H2 — Construction récursive d’un référentiel à dimensions premières

### Énoncé

> La représentation des entiers dans un espace multidimensionnel fondé sur leurs facteurs premiers soulève la question du choix du référentiel. Puisque les nombres premiers sont irréductibles dans la structure multiplicative des entiers positifs, ne serait-il pas plus naturel de considérer chacun d’eux comme une nouvelle dimension indépendante, dans un référentiel qui se construit récursivement plutôt que d’être défini a priori ?

### Fondement mathématique

Le théorème fondamental de l’arithmétique permet de représenter chaque entier positif par les exposants de ses facteurs premiers. Dans cette représentation, la multiplication correspond à l’addition des vecteurs d’exposants, et chaque nombre premier correspond à un vecteur unitaire. Cependant, obtenir ces coordonnées nécessite de connaître sa factorisation.

EMA étudie également un référentiel différent, formé de coordonnées modulaires :

$$
E_k=\prod_{i=1}^{k}\mathbb Z/p_i\mathbb Z,\qquad V_k(n)=(n\bmod p_1,\ldots,n\bmod p_k).
$$

Il s’agit d’un produit d’anneaux finis, et non d’un espace vectoriel ordinaire sur un corps commun. Le théorème chinois des restes garantit que chaque combinaison de coordonnées apparaît exactement une fois par période primorielle $P_k$.

En définissant l’ensemble des positions libres par $S_k=\lbrace n\geq 1:\gcd(n,P_k)=1\rbrace$, le prochain nombre premier peut être déterminé par :

$$
p_{k+1}=\min\bigl(S_k\setminus\lbrace 1\rbrace\bigr).
$$

Cette propriété établit la possibilité d’une construction récursive du référentiel. Elle ne constitue pas en elle-même un nouvel algorithme plus efficace que les cribles classiques.

### Protocole de vérification

- Construire le référentiel à partir de 2, sans fournir une liste complète des nombres premiers à l’avance.
- Vérifier les règles de réplication et d’élimination lors de l’ajout de chaque module.
- Démontrer quelles propriétés se conservent ou se transforment lors du passage de $E_k$ à $E_{k+1}$.
- Comparer la complexité et le pouvoir explicatif des invariants obtenus à ceux des cribles d’Ératosthène, de Legendre et des cribles à roue.
- Rechercher des relations de récurrence permettant de contrôler les fluctuations locales sans devoir matérialiser une période primorielle complète.

### Critère de validation ou de réfutation

La construction récursive est déjà établie sur le plan mathématique. L’aspect exploratoire de H2 serait étayé si cette construction permettait d’obtenir des invariants ou des bornes utiles qui ne résultent pas simplement des identités classiques déjà connues. Il serait affaibli si la croissance du référentiel rendait toute exploitation plus coûteuse sans avantage démontrable.

### Statut initial

Construction récursive démontrée ; intérêt supplémentaire pour la théorie de la distribution des nombres premiers non établi.

## 4. Hypothèse H3 — Caractérisation des nombres premiers par les structures modulaires du complément

### Énoncé

> Plutôt que de chercher directement une loi décrivant la distribution des nombres premiers, serait-il possible de caractériser la structure des nombres composés qui les séparent ? L’étude des restes modulaires, de leurs périodicités, de leurs corrélations et de leurs interactions pourrait révéler des invariants permettant de caractériser les nombres premiers comme les positions résiduelles d’une structure arithmétique évolutive.

### Fondement mathématique

Chaque nombre premier engendre une famille périodique de multiples. En excluant le nombre premier lui-même, ces multiples sont des nombres composés. L’union de ces familles couvre exactement les nombres composés supérieurs à 1. Les nombres premiers sont donc les positions restantes parmi les entiers supérieurs à 1.

Pour un nombre premier $p_i$, le reste $n\bmod p_i$ indique la position de $n$ dans le cycle correspondant. Le reste nul traduit la divisibilité par $p_i$.

La fonction d’admissibilité après $k$ modules est définie par :

$$
A_k(n)=\prod_{i=1}^{k}(1-\mathbf{1}_{p_i\mid n}).
$$

Elle vaut 1 lorsqu’aucun des modules retenus ne divise $n$, et 0 sinon. Une position admissible n’est pas nécessairement première tant que tous les facteurs premiers pertinents n’ont pas été considérés.

Pour une période complète, la densité des positions admissibles est exactement :

$$
D_k=\prod_{i=1}^{k}\left(1-\frac{1}{p_i}\right).
$$

La question ouverte porte sur la distribution locale de ces positions et sur les compensations entre les restes, au-delà de cette densité moyenne.

### Protocole de vérification

- Caractériser les signatures de divisibilité des entiers situés entre deux nombres premiers consécutifs.
- Étudier les corrélations des restes sur des périodes complètes, puis sur des intervalles partiels de différentes tailles.
- Rechercher les symétries, récurrences et interactions spectrales qui persistent lorsque de nouveaux modules sont introduits.
- Comparer les observations aux résultats classiques des méthodes de crible et à des modèles de référence explicitement définis.
- Tester les invariants sur des domaines indépendants et rechercher systématiquement des contre-exemples.

### Critère de validation ou de réfutation

H3 serait étayée par une propriété quantitative démontrée de compensation ou de contrôle des fluctuations locales, apportant davantage que les identités de comptage classiques. Elle serait affaiblie si les régularités observées sur des périodes complètes ne se transféraient pas aux intervalles pertinents ou si les modèles proposés échouaient sur des domaines indépendants.

### Statut initial

La caractérisation des composés par la divisibilité et plusieurs identités de corrélation globale sont établies. La maîtrise uniforme des fluctuations locales demeure une question ouverte dans cette démarche.

## 5. Hypothèse de synthèse — H4

> La distribution des nombres premiers pourrait être plus intelligible dans un référentiel modulaire évolutif construit récursivement à partir de leur irréductibilité multiplicative. Plutôt que de rechercher directement une loi de distribution des nombres premiers, cette approche propose d’étudier les structures périodiques des multiples qui engendrent les nombres composés, ainsi que les propriétés de corrélation et de compensation de leurs résidus modulaires.

H4 articule les trois intuitions précédentes. Elle ne constitue pas une proposition mathématique suffisamment précise pour être démontrée telle quelle. Elle définit un programme de recherche dont les conjectures quantitatives devront être formulées, testées et démontrées séparément.

### Cible mathématique en lien avec Riemann

Soit $k=\pi(\sqrt{x})$, où $\pi(x)$ désigne le nombre de nombres premiers inférieurs ou égaux à $x$. Définissons :

$$
R_k(x)=\sum_{d\mid P_k}\mu(d)\left\lbrace\frac{x}{d}\right\rbrace,
$$

où $\mu$ est la fonction de Möbius et les accolades désignent la partie fractionnaire.

Par inclusion-exclusion, on obtient l’identité exacte du crible de Legendre, sous la forme :

$$
\pi(x)=k-1+xD_k-R_k(x)\qquad (x\geq 1).
$$

Une formulation équivalente connue de l’hypothèse de Riemann est :

$$
\pi(x)=\mathrm{Li}(x)+O(\sqrt{x}\log x).
$$

La cible de recherche consiste donc à établir, pour une constante $C>0$ et un seuil $x_0$ indépendants de $x$ :

$$
\left|k-1+xD_k-R_k(x)-\mathrm{Li}(x)\right|\leq C\sqrt{x}\log x
\qquad(x\geq x_0).
$$

Il faut contrôler le terme correctif après prise en compte de son biais systématique, et non supposer que $R_k(x)$ est centré autour de zéro à l’échelle $k=\pi(\sqrt{x})$.

Démontrer cette borne suffirait à établir l’hypothèse de Riemann. Toutefois, cette reformulation ne réduit pas, à elle seule, la difficulté du problème : elle exprime une condition équivalente et non une preuve nouvelle.

## 6. Grille de vérification des hypothèses

| ID | Objet de l’hypothèse | Éléments établis | Résultat recherché | Statut de la partie exploratoire |
| --- | --- | --- | --- | --- |
| H1 | Représentation à bases variables | Existence de systèmes alternatifs | Gain mesurable de pouvoir explicatif ou de calcul | À vérifier |
| H2 | Référentiel à dimensions premières | Construction récursive et structure modulaire | Invariants récursifs utiles au contrôle local | À vérifier |
| H3 | Étude du complément composé | Crible, périodicités et corrélations globales | Loi quantitative de compensation locale | À démontrer |
| H4 | Articulation des trois intuitions | Reformulation équivalente de Riemann | Borne uniforme de l’erreur de distribution | À démontrer |

## 7. Principes de validation scientifique

Le projet distingue quatre niveaux de validation :

1. **Cohérence mathématique :** les objets sont définis avec précision et les identités sont démontrées analytiquement.
2. **Validation computationnelle :** les conséquences des hypothèses sont vérifiées sur des domaines finis, avec des expériences reproductibles et une recherche de contre-exemples.
3. **Validation théorique :** les conjectures quantitatives sont démontrées pour tous les cas prévus dans leur énoncé.
4. **Validation indépendante :** les résultats et leur originalité sont examinés par des spécialistes et, lorsque pertinent, les preuves sont vérifiées dans un assistant de démonstration formelle.

Le rapport de validation EMA et le prototype expérimental constituent des ressources pour les deux premiers niveaux. Un taux de réussite de tests, même de 100 %, ne mesure ni la probabilité que l’hypothèse de Riemann soit vraie ni la proportion de sa preuve qui serait accomplie.

La comparaison avec la littérature sur les cribles, le théorème chinois des restes, les résidus réduits et les critères de Nyman–Beurling et de Báez-Duarte est nécessaire avant toute revendication d’originalité.

## 8. Conclusion

EMA ne postule pas que les représentations usuelles sont erronées. Il propose de vérifier si un changement de référentiel peut rendre des structures arithmétiques plus intelligibles et conduire à des résultats quantitatifs utiles.

Les trois hypothèses initiales proviennent de l’intuition humaine : remettre en question les bases numériques, repenser le référentiel et inverser l’objet d’étude. L’intelligence artificielle intervient en appui à leur formalisation, à leur exploration et à leur mise à l’épreuve. L’autorité scientifique demeure celle des démonstrations et des résultats reproductibles, indépendamment de l’outil utilisé pour les produire.

**L’intuition humaine comme prémisse, l’intelligence artificielle comme levier, la démonstration mathématique comme critère de validation.**
