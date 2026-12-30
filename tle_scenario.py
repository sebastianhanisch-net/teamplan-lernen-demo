"""Das Spiel: zwei Wachen und ein Gegner an m Türen; das Team gewinnt nur, wenn beide Wachen an der Tür des Gegners stehen.

Alle Größen sind Felder der Form (Läufe, m). `x1`, `x2` sind die Mischungen der Wachen, `y` die des Gegners."""

import numpy as np


def paarwerte(x1: np.ndarray, x2: np.ndarray) -> np.ndarray:
    """Teamgewinn je Tür des Gegners: beide Wachen stehen dort."""
    return x1 * x2


def nutzen_wachen(x1: np.ndarray, x2: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Was jede eigene Tür in Erwartung gebracht hätte, bei dem Plan der anderen Wache und dem des Gegners."""
    return y * x2, y * x1


def beste_antwort(paar: np.ndarray) -> np.ndarray:
    """Der Gegner spielt die Tür mit dem kleinsten Teamgewinn; bei Gleichstand die mit der kleineren Nummer."""
    y = np.zeros_like(paar)
    y[np.arange(len(paar)), np.argmin(paar, axis=1)] = 1.0
    return y


def wert(paar: np.ndarray) -> np.ndarray:
    """Gewinnwahrscheinlichkeit gegen den besten Gegner: das Minimum über seine Türen."""
    return paar.min(axis=-1)


def gemeinsame_matrix(m: int) -> np.ndarray:
    """Spiel des gemeinsamen Lerners: Zeile = Tür des Gegners, Spalte = Türpaar (Wache 1, Wache 2); 1, wenn beide die Tür treffen."""
    g = np.zeros((m, m * m))
    for d in range(m):
        g[d, d * m + d] = 1.0
    return g


def wert_ohne_los(m: int) -> float:
    """Ohne gemeinsames Los: jede Wache wählt jede Tür mit 1/m; der Teamgewinn je Tür ist 1/m²."""
    return 1.0 / (m * m)


def wert_mit_los(m: int) -> float:
    """Mit gemeinsamem Los: beide an dieselbe, gleichverteilt gezogene Tür."""
    return 1.0 / m
