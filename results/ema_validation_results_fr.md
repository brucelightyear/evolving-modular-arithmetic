# Evolving Modular Arithmetic (EMA)

## Résultats de validation mathématique et computationnelle

**Type de rapport :** rapport préliminaire de validation de recherche  
**Date de validation :** 28 novembre 2026  
**Portée :** représentation modulaire évolutive des entiers, corrélations des résidus modulaires, dynamique du crible, et leur relation avec l'hypothèse de Riemann (HR).

## 1. Résumé

L'arithmétique modulaire évolutive (EMA) cherche à savoir si un changement de représentation des entiers peut révéler des structures utiles dans la distribution des nombres premiers. Plutôt que d'étudier les premiers directement, l'approche examine les contraintes périodiques engendrées par les diviseurs premiers, les entiers composés qu'ils couvrent, et les résidus modulaires qui décrivent les positions restantes.

Le prototype Python a été réexécuté pour ce rapport. Il a réalisé **2 381 contrôles calculatoires explicites sans aucun échec**, examiné **543 098 positions sur sept périodes primorielles complètes**, et exploré la fonction de Möbius jusqu'à **1 000 000 d'entiers**.

| Indicateur clé | Résultat |
|---|---:|
| Contrôles calculatoires explicites | 2 381 |
| Contrôles réussis | 2 381 |
| Contrôles échoués | 0 |
| Taux de réussite sur les contrôles exécutés | 100 % |
| Périodes primorielles complètes examinées | 7 |
| Positions modulaires examinées | 543 098 |
| Plus grande période primorielle complète | 510 510 |
| Entiers explorés dans le balayage de Möbius | 1 000 000 |
| Vérification formelle Lean | Non réalisée |
| Revue mathématique indépendante | Non établie |
| Preuve de l'hypothèse de Riemann | Non obtenue |

**Interprétation :** les résultats étayent une preuve de concept mathématique et computationnelle pour la représentation modulaire. Ils n'établissent ni une nouvelle preuve de HR, ni une probabilité que HR soit vraie, ni un pourcentage de HR qui serait résolu.

## 2. Tableau de vérification computationnelle

| Vérification | Contrôles | Réussis | Échoués | Taux de réussite |
|---|---:|---:|---:|---:|
| Cardinalité des espaces modulaires | 7 | 7 | 0 | 100 % |
| Moyenne des sommes de résidus modulaires | 7 | 7 | 0 | 100 % |
| Variance globale des sommes de résidus modulaires | 7 | 7 | 0 | 100 % |
| Identité des restes modulaires | 638 | 638 | 0 | 100 % |
| Récurrence sous changements d'échelle | 638 | 638 | 0 | 100 % |
| Covariance entre résidus normalisés | 84 | 84 | 0 | 100 % |
| Möbius contre factorisation d'essai indépendante | 1 000 | 1 000 | 0 | 100 % |
| **Total** | **2 381** | **2 381** | **0** | **100 %** |

Le taux de réussite est le nombre de contrôles explicites réussis divisé par le nombre exécuté. Les décomptes ont été reconstitués à partir des boucles de vérification du prototype ; le programme n'imprime pas lui-même un nombre d'assertions.

### Couverture et méthode de comptage

- Cardinalité, moyenne et variance : un contrôle de chaque par période primorielle, pour sept périodes.
- Identité des restes et récurrence d'échelle : exhaustif pour les quatre premières périodes (248 positions), puis 130 positions choisies dans chacune des trois suivantes (390 positions), pour 638 contrôles de chaque identité.
- Covariance : toutes les paires ordonnées de diviseurs pour les trois premiers primoriels, soit $4+16+64=84$ contrôles.
- Fonction de Möbius : comparaison par factorisation d'essai indépendante pour les entiers de 1 à 1 000.
- Les 543 098 positions modulaires examinées sont la somme des sept longueurs primorielles. Ces positions contribuent à des calculs agrégés et ne doivent pas être ajoutées au nombre d'assertions. Le décompte n'est pas un décompte d'entiers distincts à travers les périodes.

Tous les contrôles explicites ont réussi lors de la réexécution. Les contrôles d'identité des restes, de récurrence et de covariance utilisent une arithmétique rationnelle ou entière exacte. La couverture est finie et ne constitue pas une validation exhaustive pour des primoriels arbitraires.

## 3. Résultats exacts de variance modulaire

### 3.1 Modèle mathématique

Soit $p_i$ le $i$-ème nombre premier, $P_k$ le produit des $k$ premiers nombres premiers, et $D_k$ la densité des résidus premiers avec ce produit :

$$
P_k=\prod_{i=1}^{k}p_i,\qquad D_k=\prod_{i=1}^{k}\left(1-\frac{1}{p_i}\right).
$$

Définissons la somme signée des résidus modulaires, pour un entier $x$, par

$$
R_k(x)=\sum_{d\mid P_k}\mu(d)\frac{x\bmod d}{d}.
$$

Ici $\mu$ est la fonction de Möbius. Sous une distribution uniforme de $x$ sur une période complète, $x=0,\ldots,P_k-1$, les identités analytiques pour $k\geq1$ sont :

$$
\mathrm{E}[R_k]=-\frac{D_k}{2}
$$

$$
\boxed{\mathrm{Var}(R_k)=\frac{2^kD_k-D_k^2}{12}.}
$$

En langage courant, la moyenne et la variance décrivent le décalage moyen et la dispersion des résidus modulaires combinés sur un cycle complet. La formule exprime la dispersion sans avoir à calculer individuellement chaque interaction par paire.

### 3.2 Résultats mesurés

| Dimensions | Période primorielle | Densité (exacte) | Variance (exacte) | Variance théorique | Variance mesurée | Résultat |
|---:|---:|---:|---:|---:|---:|---|
| 1 | 2 | 1/2 | 1/16 | 0,062500000 | 0,062500000 | CONFORME |
| 2 | 6 | 1/3 | 11/108 | 0,101851852 | 0,101851852 | CONFORME |
| 3 | 30 | 4/15 | 116/675 | 0,171851852 | 0,171851852 | CONFORME |
| 4 | 210 | 8/35 | 368/1225 | 0,300408163 | 0,300408163 | CONFORME |
| 5 | 2 310 | 16/77 | 3264/5929 | 0,550514421 | 0,550514421 | CONFORME |
| 6 | 30 030 | 192/1001 | 1021952/1002001 | 1,019911158 | 1,019911158 | CONFORME |
| 7 | 510 510 | 3072/17017 | 556826624/289578289 | 1,922888024 | 1,922888024 | CONFORME |

Les variances exactes mesurées et théoriques coïncident en tant que nombres rationnels ; les valeurs décimales affichées sont arrondies pour la lisibilité. Les sept contrôles de cardinalité et de moyenne ont également réussi.

**Limite importante :** ces statistiques portent sur des périodes primorielles complètes. HR exige le contrôle des fluctuations arithmétiques à une autre échelle, y compris sur des périodes incomplètes. La variance globale exacte, à elle seule, ne peut fournir la borne uniforme requise.

## 4. Expérience de compensation de Möbius

### 4.1 Objectif

La fonction de Möbius attribue $+1$ ou $-1$ aux entiers sans facteur carré selon la parité de leur nombre de facteurs premiers distincts, et zéro aux entiers divisibles par un carré premier. Par convention, $\mu(1)=1$.

Sa fonction sommatoire est

$$
M(x)=\sum_{n\leq x}\mu(n).
$$

Une équivalence classique de l'hypothèse de Riemann est

$$
\boxed{M(x)=O(x^{1/2+\varepsilon})\quad\text{pour tout }\varepsilon>0.}
$$

Autrement dit, pour tout epsilon positif, il doit exister une constante dépendant d'epsilon telle que la valeur absolue de la somme cumulée soit bornée par cette constante multipliée par la puissance indiquée de $x$, pour tout $x$ suffisamment grand.

L'expérience mesure l'efficacité avec laquelle les valeurs positives et négatives de Möbius se compensent sur un domaine fini. Deux quantités normalisées sont enregistrées :

$$
\frac{|M(n)|}{\sqrt n},\qquad \frac{|M(n)|}{n^{1/2+\varepsilon}}.
$$

La seconde quantité utilise $\varepsilon=0{,}05$ dans cette exécution. Les deux quantités sont évaluées numériquement en virgule flottante ; les valeurs de Möbius et les valeurs sommatoires sont calculées comme des entiers.

### 4.2 Résultats expérimentaux

Chaque ligne rapporte le maximum dans son propre bloc disjoint, borne supérieure incluse. Le comptage des premiers et la valeur sommatoire de Möbius sont évalués à la borne supérieure.

| Bloc d'entiers | Comptage cumulé des premiers | $M(x)$ à la borne supérieure | Maximum de abs(M(n))/sqrt(n) | Maximum de abs(M(n))/n^0,55 |
|---|---:|---:|---:|---:|
| 1–10 | 4 | -1 | 1,000000000 | 1,000000000 |
| 11–100 | 25 | 1 | 0,832050294 | 0,731901119 |
| 101–1 000 | 168 | 2 | 0,567104964 | 0,443459111 |
| 1 001–10 000 | 1 229 | -23 | 0,472202693 | 0,317502614 |
| 10 001–100 000 | 9 592 | -48 | 0,462977036 | 0,279500215 |
| 100 001–1 000 000 | 78 498 | 212 | 0,437776206 | 0,233000173 |

### 4.3 Synthèse de la compensation observée

| Mesure | Résultat |
|---|---:|
| Entiers balayés | 1 000 000 |
| Maximum du bloc initial, normalisation racine carrée | 1,000000000 |
| Maximum du bloc final, normalisation racine carrée | 0,437776206 |
| Réduction relative entre le premier et le dernier maximum de bloc | 56,22 % |
| Maximum global observé, normalisation racine carrée | 1,000000000 |
| Valeur sommatoire finale de Möbius | 212 |

Les maxima de bloc diminuent sur les six blocs testés. Cela décrit l'échantillon fini choisi uniquement ; en particulier, le premier bloc contient $n=1$, et son maximum n'est pas une base asymptotique représentative.

Les observations sont compatibles avec HR mais ne fournissent ni preuve ni indice d'une nouvelle borne au-delà des résultats connus. Une borne universelle $|M(n)|\leq\sqrt n$ serait plus forte que HR et correspond à la forme non stricte de la conjecture de Mertens, historiquement réfutée. La valeur 1 n'est donc qu'une référence expérimentale, pas un seuil HR universel.

## 5. Tableau de validation mathématique

Le terme **dérivation analytique** ci-dessous désigne un argument mathématique développé dans les notes de recherche ou un théorème classique utilisé par le modèle. Il se distingue de la vérification formelle par un assistant de preuve et de la relecture indépendante par les pairs.

| Proposition mathématique | Statut analytique | Statut computationnel | Statut global |
|---|---|---|---|
| Représentation modulaire évolutive | Établie par le théorème des restes chinois | Testée indirectement via cardinalité et identités des restes | Structure établie |
| Construction récursive des dimensions modulaires | Dérivée | Appui indirect par les calculs de période | Résultat analytique |
| Émergence du premier suivant comme première position libre au-dessus de 1 | Dérivée | Aucun test dédié dans cette exécution | Résultat analytique |
| Densité des positions libres | Dérivée | 7 contrôles de cardinalité réussis | Vérifiée sur le domaine testé |
| Covariance des résidus modulaires normalisés | Dérivée | 84 contrôles réussis | Vérifiée sur le domaine testé |
| Moyenne des sommes signées de résidus modulaires | Dérivée | 7 contrôles réussis | Vérifiée sur le domaine testé |
| Variance globale | Dérivée | 7 contrôles réussis | Vérifiée sur le domaine testé |
| Identité exacte de la somme des restes | Dérivée | 638 contrôles réussis | Vérifiée sur le domaine testé |
| Récurrence sous changements d'échelle | Dérivée | 638 contrôles réussis | Vérifiée sur le domaine testé |
| Réponse fréquentielle factorisée de l'opérateur d'échelle | Dérivée algébriquement | Non testée dans cette exécution | Résultat analytique |
| Incommensurabilité des périodes logarithmiques des premiers | Dérivée par l'unicité de la factorisation | Non requise pour l'argument | Résultat analytique |
| Biais asymptotique des sommes de résidus modulaires au seuil du crible à la racine | Dérivé des théorèmes classiques des nombres premiers et du produit de Mertens | Exploration numérique limitée | Résultat analytique |
| Reformulation équivalente de HR | Établie à partir d'une équivalence classique de HR | Non requise pour l'équivalence | Reformulation établie |
| Borne universelle de compensation de Möbius | Non prouvée par ce projet | Balayage fini seulement | Objectif de recherche ouvert |
| Hypothèse de Riemann via EMA | Non prouvée par ce projet | Tests finis insuffisants | Non obtenue |

Aucune affirmation n'est faite que les identités établies soient des contributions originales. Les dérivations et leurs liens avec la littérature existante justifient encore une relecture indépendante par des spécialistes.

## 6. Évaluation de la maturité scientifique

| Critère | Évaluation |
|---|---|
| Cohérence mathématique du modèle modulaire | Étayée par des dérivations analytiques et des résultats classiques |
| Reproductibilité computationnelle | Commandes et prototype disponibles ; réexécution réussie |
| Accord entre théorie et calcul | 100 % des contrôles explicites exécutés |
| Pertinence pour l'hypothèse de Riemann | Reformulation équivalente établie à l'aide de théorèmes connus |
| Contribution scientifique originale | Non établie |
| Revue indépendante par des mathématiciens | Non établie |
| Certification formelle en Lean 4 | Non réalisée |
| Généralisation des observations finies | Non démontrée |
| Résolution de HR par cette approche | Non obtenue |

### Avancement des jalons

| Jalon | Indicateur d'achèvement |
|---|---:|
| Construction du modèle modulaire préliminaire | 100 % |
| Réussite des contrôles calculatoires explicites de cette exécution | 100 % |
| Dérivation de la reformulation modulaire équivalente de HR | 100 % |
| Validation formelle en Lean 4 | 0 % |
| Validation scientifique indépendante | 0 % documenté |

Ces pourcentages sont des indicateurs binaires ou fondés sur des tests pour les jalons définis. Ils ne constituent pas un score composite de maturité scientifique et ne doivent pas être interprétés comme un pourcentage de progression vers la résolution de HR. Aucun pourcentage objectif ne peut actuellement être attribué à cet objectif.

## 7. Reproductibilité

### Logiciel et environnement

- Prototype : [`src/modular_research.py`](../src/modular_research.py)
- Runtime utilisé pour ce rapport : Python 3.13.5
- Runtime minimal indiqué par le prototype : Python 3.10+
- Dépendances : bibliothèque standard de Python uniquement
- SHA-256 de la source Python exacte réexécutée pour ce rapport :

```text
499f9c1d89ffdfadb4d4b569e1bec05be4721e8c312aa3d44f8bc4f3332d37af
```

Depuis la racine du dépôt :

```bash
python src/modular_research.py verify --k 7
python src/modular_research.py scan --limit 1000000 --epsilon 0.05
```

Le programme imprime une sortie séparée par des points-virgules avec des en-têtes de colonnes en français ; les décimales sont imprimées avec un point (convention Python). Les extraits ci-dessous reproduisent cette sortie telle quelle.

### Sortie de vérification modulaire exacte

```text
k;primoriel;densite;variance_exacte;variance_decimale;statut
1;2;1/2;1/16;0.062500000;OK
2;6;1/3;11/108;0.101851852;OK
3;30;4/15;116/675;0.171851852;OK
4;210;8/35;368/1225;0.300408163;OK
5;2310;16/77;3264/5929;0.550514421;OK
6;30030;192/1001;1021952/1002001;1.019911158;OK
7;510510;3072/17017;556826624/289578289;1.922888024;OK
```

### Sortie du balayage de Möbius

```text
x;pi(x);k;M(x);max_bloc_abs_M_sur_racine;max_bloc_abs_M_sur_x_puissance;Rk(x)_approx
10;4;2;-1;1.000000000;1.000000000;0.333333333
100;25;4;1;0.832050294;0.731901119;0.857142857
1000;168;11;2;0.567104964;0.443459111;-5.147848611
10000;1229;25;-23;0.472202693;0.317502614;-1.827095251
100000;9592;65;-48;0.462977036;0.279500215;123.938696906
1000000;78498;168;212;0.437776206;0.233000173;2634.263506843
```

Ici, `k` est le nombre de premiers n'excédant pas la racine carrée de `x`. La dernière colonne est approximative car le produit de densité est évalué en virgule flottante. Elle est reconstruite à partir du comptage des premiers et n'est pas un test indépendant de ce comptage.

## 8. Défi de recherche restant

Le cadre modulaire fournit une expression exacte de la fonction de comptage des premiers pour $x\geq 4$, avec $k=\pi(\sqrt{x})$ :

$$
\pi(x)=k-1+xD_k-R_k(x).
$$

En utilisant la formulation classique de HR par le comptage des premiers, la cible de recherche peut s'énoncer comme la recherche de constantes $C>0$ et $x_0$ telles que pour tout $x\geq x_0$,

$$
\boxed{\left|k-1+xD_k-R_k(x)-\mathrm{Li}(x)\right|\leq C\sqrt{x}\ln x.}
$$

Les expériences finies et les statistiques de période complète n'établissent pas cette inégalité. De plus, la somme des restes ne peut pas être simplement traitée comme une petite erreur à moyenne nulle au seuil du crible à la racine : sa composante systématique asymptotique doit être prise en compte.

Le défi central est d'obtenir des estimations rigoureuses de compensation sur des périodes incomplètes, ou de dériver une borne universelle pour la fonction sommatoire de Möbius. Formaliser un énoncé équivalent ne rend pas, à soi seul, sa preuve plus facile ; c'est la question mathématique que le programme de recherche EMA cherche à étudier.

## 9. Conclusion

Le cadre préliminaire EMA a réussi tous les contrôles calculatoires explicites exécutés dans ce rapport. La formule de variance modulaire exacte coïncide avec les calculs agrégés directs sur sept périodes primorielles complètes, et le balayage de Möbius présente une compensation sur le domaine fini testé.

Ces résultats constituent une preuve de concept mathématique et computationnelle pour une représentation modulaire évolutive des entiers. Ils établissent des contrôles reproductibles du modèle, pas une preuve de HR ni une certification scientifique indépendante. L'originalité de l'approche et l'existence d'une loi de compensation universelle utile restent à établir.
