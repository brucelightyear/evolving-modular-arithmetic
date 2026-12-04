#!/usr/bin/env python3
"""Fonctions statistiques génériques partagées entre expériences.

Helpers sans dépendance au reste du programme : V de Cramér (mesure
d'association entre deux variables catégorielles) et quantile empirique.
Utilisés notamment par les expériences de détection d'anomalie (EMA-IA).
"""
import math
from collections import Counter


def cramers_v(pairs, r_classes, c_classes):
    """V de Cramér pour une liste de couples (ligne, colonne)."""
    table = Counter(pairs)
    n = len(pairs)
    row_tot = Counter(a for a, b in pairs)
    col_tot = Counter(b for a, b in pairs)
    chi2 = 0.0
    for a in r_classes:
        for b in c_classes:
            observed = table.get((a, b), 0)
            expected = row_tot.get(a, 0) * col_tot.get(b, 0) / n
            if expected > 0:
                chi2 += (observed-expected)**2 / expected
    k = min(len(r_classes), len(c_classes))
    if k <= 1 or n == 0:
        return 0.0
    return math.sqrt((chi2/n) / (k-1))


def quantile(sorted_vals, q):
    """Quantile empirique d'une liste DÉJÀ triée (plus proche rang)."""
    idx = min(len(sorted_vals)-1, max(0, int(round(q*(len(sorted_vals)-1)))))
    return sorted_vals[idx]
