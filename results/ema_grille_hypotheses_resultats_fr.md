# EMA · Grille des hypothèses et résultats

**Portée.** Tableau récapitulatif, un identifiant par ligne, de toutes les expérimentations menées (phases 1 à 4 + continuations). Chaque ligne renvoie au rapport de phase qui contient la fiche complète (Question/Données/Méthode/Résultat/Conclusion) et le script avec son SHA-256. **Rien ici ne constitue ni ne revendique une preuve ou une réfutation de l'hypothèse de Riemann** — statut explicite rappelé en en-tête de ce dépôt.

**Légende des statuts**

| Symbole | Signification |
|---|---|
| ✅ Démontré | Preuve algébrique complète (pas seulement vérifiée sur un domaine fini) |
| ✅ Vérifié | Vérification exhaustive ou statistiquement puissante sur un domaine fini, avec contrôle indépendant |
| ⚠️ Négatif/nuancé | Résultat honnête mais non flatteur pour EMA (gain absent, biais expliqué, signal réductible au classique) |
| 🔢 Numérique | Observation quantitative sans borne ni preuve revendiquée |
| ⛔ Bloqué | Non commencé, dépendance manquante (toolchain, données, définitions) |
| — | Sans objet (condition préalable non remplie) |

---

## 2 · EMA-CORE — représentations

| ID | Hypothèse / question | Résultat | Statut | Rapport |
|---|---|---|---|---|
| C01 | Le choix de représentation (binaire / base mixte primorielle / résidus) donne-t-il un gain net sur une tâche de masque de positions libres ? | La boucle résidus naïve est **plus lente** que `gcd` natif (surcoût interpréteur) ; le gain (×3,2) n'existe que vectorisé par tranches, comme `sieve()` le fait déjà. La base mixte n'apporte rien pour cette tâche. | ⚠️ Négatif/nuancé | Phase 3 |
| C02 | La génération récursive par la roue (plus petit entier libre, élimination) coïncide-t-elle avec un crible indépendant ? | Accord exact sur 2000 premiers successifs, aucune exception. | ✅ Vérifié | Phase 1 |
| C03 | Réflexion $R_k(P_k{-}1{-}x)=-D_k-R_k(x)$ ; cardinalité, moyenne, variance, covariance exactes. | Dérivation algébrique complète (symétrie $n\leftrightarrow P_k-n$) + vérification exhaustive sur 8 périodes primorielles. | ✅ Démontré | Phase 1 |
| C04 | À partir de quelle taille la roue matérialisée devient-elle plus coûteuse que le traitement direct d'une fenêtre ? | Seuil identifié : rentable seulement quand $L\gtrsim P_k$, jamais pour $L\ll P_k$ (couvre les cas d'usage locaux R01/R02). | ✅ Vérifié | Phase 3 |
| C05 | Le plus petit facteur premier (SPF) des composés entre deux premiers consécutifs suit-il un motif explicite ? | Dominance des petits SPF confirmée ; deux biais identifiés et expliqués par le conditionnement sur « composé » (fait classique). | ⚠️ Négatif/nuancé (biais expliqué) | Phase 3 |
| C06 | Démonstrateur 1–50 : peut-on prévoir le sort de 49 (libre à 30, éliminé à 49) ? | [Démonstrateur interactif](https://claude.ai/artifact/HZ4pYFDdYkaFzsgGTyhzm7) livré, masque vérifié par crible indépendant JS. | ✅ Vérifié | Phase 3 |

## 3 · EMA-RIEMANN — fenêtres locales

| ID | Hypothèse / question | Résultat | Statut | Rapport |
|---|---|---|---|---|
| R01 | Covariance locale de $(n\bmod d)/d,(n\bmod e)/e$ : retrouve-t-on la valeur de pleine période sur fenêtre complète, et comment l'erreur se comporte-t-elle hors période ? | Exact sur fenêtres complètes ; erreur décroît avec $L$, jamais au-dessus de la borne $3\min(1,\mathrm{ppcm}/L)$ testée (0 contre-exemple sur domaine étendu, cf. aussi LAB). | ✅ Vérifié | Phases 1–2 |
| R02 | Récurrence $R_{k+1}(x)=R_k(x)-R_k(x/q)$ lors de l'ajout d'une dimension. | Démontré par inclusion-exclusion + périodicité exacte de $R_k$ ; vérifié exhaustivement sur 6 périodes complètes. | ✅ Démontré | Phase 2 |
| R03 | Le spectre discret de l'indicatrice coprime-à-$P_k$ coïncide-t-il avec la somme de Ramanujan ? | Identité confirmée exactement (écart = erreur flottante FFT seule). | ✅ Démontré | Phase 4 |
| R03-Mellin | Identité du cahier (8.4) $\int_0^\infty R_k(x)x^{-s-1}dx=-\zeta(s)/s\prod(1-p_j^{-s})$, $0<\mathrm{Re}(s)<1$. | Vérifiée numériquement (mpmath, résolution par zêta de Hurwitz) pour $k=1..4$ et plusieurs $s$ réels/complexes (écart relatif $<10^{-10}$), et aux deux premiers zéros non triviaux exacts de $\zeta$ (annulation reproduite à ${\sim}10^{-24}$). | ✅ Vérifié | Phase 4 (suite) |
| R04 | Que devient l'annulation en $\sqrt x$ de $M(x)$ quand $\mu$ est tronqué aux $k$ premiers facteurs ? | Troncature **détruit** l'annulation (max normalisé ×100) ; $\mu$ complet ≈ témoin mélangé (marche aléatoire), $\mu_k$ tronqué croît quasi-linéairement. | 🔢 Numérique (résultat net) | Phase 4 |
| R05 | Coefficients de Möbius imposés vs optimisés pour approcher 1 par $\mathrm{frac}(u/n)$, $n\mid P_k$ — et peut-on dépasser $k=6$ de façon robuste, jusqu'où ? | $k\le6$ : mal-conditionnement catastrophique (cond $\sim10^{52}$) des équations normales. **Étendu à $k=14$** (16 384 diviseurs) via SVD directe : distance optimisée décroît régulièrement (0,129→0,061), distance imposée stagne. Mur de précision flottante caractérisé : atteint dès $k=5$, plat ensuite, confirmé par un second seuil de rang indépendant. Portée : base ≠ suite classique de Báez-Duarte. | 🔢 Numérique + ⚠️ limite méthodo. résolue et caractérisée | Phase 4 + suite ×2 |
| R06 | $E(x)=R_k(x)-[k{-}1+xD_k-\mathrm{Li}(x)]$ se réduit-il à l'erreur classique $\mathrm{Li}(x)-\pi(x)$ ? | Réduction algébrique exacte démontrée ; vérifiée jusqu'à $x=10^7$, contrôle indépendant par crible direct jusqu'à $10^5$. | ✅ Démontré | Phase 4 |
| R07 | Marge $1/D_k - e^\gamma\log\log P_k$ (piste de Nicolas, équivalente à RH) : reste-t-elle positive ? | Positive sur les 500 valeurs testées, décroissant de 1,961 à 0,066. Cohérent avec la littérature ; aucune borne asymptotique revendiquée. | 🔢 Numérique | Phase 4 |

## 4 · EMA-FACTORIZATION — information portée par les résidus

| ID | Hypothèse / question | Résultat | Statut | Rapport |
|---|---|---|---|---|
| F01 | Corpus reproductible de semi-premiers pédagogiques (facteurs proches/éloignés/petits/carrés + témoins). | Corpus construit, facteurs conservés, étiquettes ne révélant pas les facteurs. | ✅ Vérifié | Phase 3 |
| F02 | Dépendances entre dimensions résiduelles persistant sur lot réservé, après correction de la loi nulle (conditionnement sur non-divisibilité). | Une dépendance résiduelle détectée (catégorie « carré »). | ⚠️ Négatif/nuancé | Phase 3 |
| F03 | Gain marginal par dimension ajoutée, ordre publié indépendant des facteurs. | Le signal observé **s'explique entièrement par le crible** élémentaire. | ⚠️ Négatif (conclusion du volet) | Phase 3 |
| F04 | Un invariant (symétrie, covariance, récurrence) énoncé avant ouverture du lot tient-il ? | L'anomalie « carré » s'explique par les résidus quadratiques (symbole de Legendre) — fait classique, pas spécifique à EMA. | ⚠️ Négatif/nuancé (expliqué) | Phase 3 |
| F05 | Comparaison EMA vs Fermat/Pollard rho à budget d'information égal. | Tableau classique confirmé (Fermat : proches/carrés ; Pollard rho : robuste sauf témoins premiers ; essai de division EMA ≈ crible ordinaire). | ⚠️ Négatif (équivalence documentée) | Phase 3 |
| F06 | Démonstrateur d'une règle explicite candidate. | Sans objet : F03/F04 n'ont produit aucune règle candidate au-delà du crible classique. | — | — |
| F07 | Profil de coût selon la taille binaire $b$, 8 à 64 bits. | Non entrepris (dépend de F06). | ⛔ Bloqué (sans objet) | — |
| F08 | Rejeu du protocole par une implémentation indépendante, facteurs masqués. | Non entrepris (dépend d'une règle candidate issue de F04/F06). | ⛔ Bloqué (sans objet) | — |

## 5 · EMA-SHA — trajectoires et modèle miniature

| ID | Hypothèse / question | Résultat | Statut | Rapport |
|---|---|---|---|---|
| MINI-01 | V de Cramér (modules 2,3,5,7,11) aux rondes 1,2,4,8 sur le modèle miniature reconstruit, avec témoins par permutation. | Reproduit ; dépendance résiduelle comparable au bruit témoin dès peu de rondes. | ✅ Vérifié (modèle reconstruit) | Phase 3 |
| MINI-02 | Dépendance dimension isolée vs couples de dimensions. | Mesuré avec effectifs par classe et témoins de même occupation. | ✅ Vérifié | Phase 3 |
| MINI-03 | Même propriété de diffusion en binaire vs en résidus, à information comparable. | Diffusion binaire parfaite dès 1 ronde pour ce choix de S-box ; résidus mod 3,5,7,11 ≈ comportement d'une permutation aléatoire générique — aucun avantage spécifique d'EMA identifié. | ⚠️ Négatif/nuancé | Phase 3 |
| MINI-04 | Robustesse du comportement selon la taille des mots ($w=3..6$ bits). | Comportement qualitatif identique à chaque taille ; coût négligeable jusqu'à $w=6$. | ✅ Vérifié | Phase 4 |
| MINI-04 (suite) | Même question, étendue à $w=7,8$ ; intervalle témoin à 95 % et écart au témoin de même taille. | Comportement toujours stable ; l'intervalle témoin se resserre nettement avec $w$ (ex. $p=7$ : largeur 0,082→0,038 de $w=4$ à $w=8$) — ce resserrement explique les détections de MINI-05 (suite) à grand $w$. | ✅ Vérifié | Phase 4 (suite) |
| MINI-05 | Comparaison de familles (S-box non linéaire / rotation+XOR linéaire / permutation aléatoire témoin), $w=4$. | Famille linéaire : dépendance résiduelle forte et détectable dès la ronde 1 (spécifique à l'absence de mélange non linéaire), dissipée à la ronde 4. | ✅ Vérifié (propriété isolée) | Phase 4 |
| MINI-05 (suite) | Même question à $w=6,7,8$, avec décision corrigée (Bonferroni, $m=5$) et témoin séparé de la calibration. | **Nuance la Phase 4** : à $w\ge6$, la famille linéaire reste significative (corrigée) à la ronde 4 sur la plupart des modules, mais sa taille d'effet chute d'un facteur 8–10. La famille non linéaire montre des écarts significatifs mais minuscules (0,01–0,03) sur 21/60 combinaisons, en partie expliqués ($\mathrm{odd\_mult}\equiv0\bmod3$ pour $w$ pair) et en partie attribuables au resserrement de MINI-04 (suite). Le témoin aléatoire ne déclenche jamais le seuil (validation de la procédure). | ⚠️ Négatif/nuancé | Phase 4 (suite) |
| MINI-06 | Coût du partitionnement selon $N$ et le module. | Coût $O(N)$ confirmé, indépendant du module testé. | ✅ Vérifié | Phase 4 |
| MINI-06 (suite) | Même question, coût décomposé en 4 phases chronométrées séparément (génération, résidus, contingence, témoins), mémoire mesurée. | La campagne de témoins domine le coût total d'un facteur ${\sim}60$ (2,01 s contre 0,034 s pour le partitionnement lui-même) ; $O(N)$ et absence de dépendance à $p$ confirmés indépendamment, cohérent avec la lecture du code (`Counter`, pas de tableau dense $p\times p$). | ✅ Vérifié | Phase 4 (suite) |
| TRACE-02 | Description des 64 rondes d'une trajectoire SHA-256 reconstruite (couverture des résidus, répétitions). | Rondes 0–4 identiques (octet différent hors du mot utilisé), transition à la ronde 5. | ✅ Vérifié (modèle reconstruit) | Phase 4 |
| TRACE-03 | Glissement/« pas constant » sur un triplet d'entrées consécutives. | Transition brutale ronde 5 (43/44 modules), structure perdue dès la ronde 6. Observation sur **un seul** triplet. | ✅ Vérifié (anecdote unique) | Phase 4 |
| TRACE-04 | La transition de TRACE-02/03 est-elle stable, et la ronde de divergence est-elle prédictible exactement ? | **1000 essais aléatoires** : ronde de divergence = $\lfloor b/4\rfloor+1$ sans contre-exemple (identité structurelle) ; perte de structure exactement 1 ronde après dans 93,8 % des cas. | ✅ Vérifié (1000 essais, remplace l'anecdote) | Phase 4 (suite) |

## 6 · Preuves formelles, extension algébrique, validation indépendante

| ID | Hypothèse / question | Résultat | Statut | Rapport |
|---|---|---|---|---|
| LEAN EMA-01–06 | Formalisation Lean 4 du référentiel, de la périodicité, du comptage, du modèle de coût. | Non commencé : aucun toolchain `lean`/`lake` installé ; décision explicite utilisateur requise avant d'installer (changement d'environnement substantiel). | ⛔ Bloqué | — |
| ALG | Généraliser la projection CRT à $\mathbb Z^n$ / anneau polynomial. | CRT polynomial démontré sur exemple calculable à la main ; identique au CRT classique (aucun gain nouveau attribuable à EMA). | ✅ Démontré (équivalence classique) | Phase 4 |
| LAB | Une commande rejoue résultat positif + contre-exemple + référence CPU + essai GPU, avec export complet. | `src/lab.py` livré : `verify` OK, 0 contre-exemple sur 6 paires R01, CPU 4,4 s, GPU ×28,1 identique au CPU. Export dans `results/lab_run.json`. | ✅ Vérifié | Phase 4 (LAB) |
| REV | Antériorité : chaque énoncé EMA comparé à son équivalent classique. | 11 correspondances tabulées ; **aucun résultat nouveau en théorie des nombres** — chaque énoncé est une reformulation exacte d'un fait classique, ou un résultat numérique fini cohérent avec la littérature. | ✅ Vérifié (synthèse) | Phase 4 |

---

## 7 · EMA-IA — mesures EMA comme signal de détection

| ID | Hypothèse / question | Résultat | Statut | Rapport |
|---|---|---|---|---|
| EMA-IA-01 | À taux de fausses alertes égal (5 %), un modèle détecte-t-il mieux un biais de répartition entre groupes quand on lui ajoute des mesures de résidus EMA (V de Cramér) aux statistiques usuelles, sur des programmes inédits ? | Oui, de façon reproductible sur deux tirages à grande échelle (800 programmes test chacun) : 56,0 % de détection (stats usuelles seules) → 67,75 % (+ EMA), contre 59,25 % pour un témoin chi² simple non appris — IC à 95 % de l'ajout EMA ([63,0 % ; 72,1 %]) au-dessus des deux autres. Surcoût de calcul ×6,8–8,1. | ✅ Vérifié (preuve de concept) | Phase 4 (suite) |
| EMA-IA-02 | Ce gain se transfère-t-il à de nouveaux biais — face à un témoin appris générique plutôt qu'à des statistiques nues, et à une famille de défaut entièrement exclue de l'entraînement, notamment sans structure résiduelle ? | Non, sur les trois volets testés : (1) information — à données égales, aucun gain net des résidus EMA sur un témoin générique (tranches id/temps), même sur la famille qui reproduit IA-01 à l'identique, dès que le modèle doit aussi apprendre d'autres familles de défaut ; (2) apprentissage — un test direct sur les résidus seuls reste nettement sous les modèles appris (8 % contre 19–28 %) ; (3) transfert — le contraste principal préenregistré (familles sans structure résiduelle, exclues de l'entraînement) reste négatif sur deux tirages indépendants, significatif sur celui qui respecte la condition de comparabilité prévue, non concluant sur l'autre. Contrôle d'intégrité (histogramme des groupes préservé pour 3 des 4 familles injectées) confirmé exactement. | ⚠️ Négatif (bien caractérisé) | Phase 4 (suite) |

---

## Synthèse chiffrée

| Statut | Nombre d'items |
|---|---|
| ✅ Démontré / Vérifié | 24 |
| ⚠️ Négatif ou nuancé (honnête, documenté) | 9 |
| 🔢 Numérique sans borne revendiquée | 3 |
| ⛔ Bloqué / — sans objet | 4 |
| **Total** | **40** |

**Lecture d'ensemble.** Sur les 40 items du programme, aucun ne constitue un résultat nouveau en théorie des nombres (conclusion de REV) ; la valeur du travail est dans la vérification systématique — exhaustive quand c'était possible, statistiquement puissante sinon (TRACE-04, F02, R03-Mellin, MINI-05 suite, EMA-IA-01, EMA-IA-02) — et dans la mise en évidence honnête des limites plutôt que leur dissimulation (C01, C04, C05, F02–F05, MINI-03, MINI-05 suite, R05, EMA-IA-02). **EMA-IA-01 et EMA-IA-02 sont les premiers items du programme qui sortent du registre « reformulation/vérification d'un fait classique » : un usage pratique mesuré (pas prouvé) des mesures de résidus, hors théorie des nombres elle-même — IA-01 en trouve un bénéfice circonscrit, IA-02 montre qu'il ne se transfère pas dès que le cadre devient plus réaliste (base de comparaison plus juste, défauts multiples, famille de défaut inédite).**

**Ce qui reste ouvert** : LEAN (décision utilisateur requise), F06–F08 (sans objet tant qu'aucune règle candidate n'émerge). R05 (étendu à $k=14$), le volet Mellin de R03 et MINI-04–06 (étendus à $w=7,8$) ont tous été traités avec leur limite numérique ou statistique caractérisée explicitement plutôt que masquée — mur de précision flottante (R05), degré de quadrature insuffisant près d'un zéro exact (Mellin), correction des comparaisons multiples et resserrement du bruit avec la taille du domaine (MINI-05 suite) ; aucun ne porte sur RH. EMA-IA-02 referme, plutôt qu'il n'ouvre, la piste de détection d'anomalie : le gain d'IA-01 ne s'est pas transféré, et rien dans ce dispositif n'indique qu'une extension (plus de familles, plus d'échelle) changerait la conclusion sans un changement de méthode (un témoin spécifiquement adapté à chaque type de structure, plutôt qu'un seul modèle à capacité partagée).
