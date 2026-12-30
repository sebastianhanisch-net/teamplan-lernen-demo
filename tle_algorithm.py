"""Lernverfahren und Läufe (nur numpy). Ein Lauf hat `S` unabhängige Startpunkte nebeneinander (in der App einen, in den Tests viele).

Jede Rückmeldung ist der Erwartungswert „was hätte jede meiner Aktionen gebracht“ bei den Plänen der anderen; alle aktualisieren gleichzeitig.
Die Startwerte kommen aus SplitMix64 (Zufalls-Seed), in der Reihenfolge Wache 1, Wache 2, Gegner."""

from dataclasses import dataclass

import numpy as np

import tle_constants as C
import tle_scenario as Sz
from tle_rng import SplitMix64


def mischung_aus_summen(r: np.ndarray) -> np.ndarray:
    """Regret Matching: Aktionen im Verhältnis der positiven Summen; ist keine positiv, gleichverteilt."""
    pos = np.maximum(r, 0.0)
    s = pos.sum(axis=1, keepdims=True)
    return np.where(s > 0, pos / np.where(s > 0, s, 1.0), 1.0 / r.shape[1])


def softmax(g: np.ndarray) -> np.ndarray:
    e = np.exp(g - g.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def simplex_projektion(v: np.ndarray) -> np.ndarray:
    """Nächster Punkt im Simplex (je Zeile)."""
    u = -np.sort(-v, axis=1)
    css = np.cumsum(u, axis=1) - 1.0
    k = v.shape[1]
    rho = k - 1 - np.argmax((u * np.arange(1, k + 1) > css)[:, ::-1], axis=1)
    theta = css[np.arange(len(v)), rho] / (rho + 1.0)
    return np.maximum(v - theta[:, None], 0.0)


class Lerner:
    """Ein Lerner über k eigene Aktionen; `strategie()` liefert die nächste Mischung, `lerne(x, g)` nimmt die Rückmeldung.

    Verfahren: "rm" (Regret Matching), "rm_plus" (Regret Matching+, negative Summen werden auf null gesetzt), "hedge" (Schrittweite
    sqrt(8 ln k / t) auf die aufsummierten Gewinne), "ogda" (optimistischer Gradient mit Projektion, Start = normierte Startwerte)."""

    def __init__(self, art: str, start: np.ndarray, eta: float = C.ETA_GRADIENT):
        if art not in C.VERFAHREN:
            raise ValueError(f"unbekanntes Verfahren {art!r}")
        self.art = art
        self.eta = eta
        self.t = 0
        self.summen = np.array(start, dtype=float)
        self.letzte = np.zeros_like(self.summen)
        self.x = None
        if art == "ogda":
            s = self.summen.sum(axis=1, keepdims=True)
            self.x = np.where(s > 0, self.summen / np.where(s > 0, s, 1.0), 1.0 / self.summen.shape[1])

    def strategie(self) -> np.ndarray:
        if self.art in ("rm", "rm_plus"):
            return mischung_aus_summen(self.summen)
        if self.art == "hedge":
            schritt = np.sqrt(8 * np.log(self.summen.shape[1]) / (self.t + 1))
            return softmax(schritt * self.summen)
        return self.x

    def lerne(self, x: np.ndarray, g: np.ndarray) -> None:
        self.t += 1
        if self.art == "rm":
            self.summen = self.summen + (g - (x * g).sum(axis=1, keepdims=True))
        elif self.art == "rm_plus":
            self.summen = np.maximum(self.summen + (g - (x * g).sum(axis=1, keepdims=True)), 0.0)
        elif self.art == "hedge":
            self.summen = self.summen + g
        else:
            self.x = simplex_projektion(self.x + self.eta * (2 * g - (self.letzte if self.t > 1 else g)))
        self.letzte = g


def zufallswerte(seed: int, anzahl: int) -> list[float]:
    rng = SplitMix64(seed)
    return [rng.random() for _ in range(anzahl)]


def startpunkte(seeds, m: int = C.M) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Startwerte (Summen) für Wache 1, Wache 2 und Gegner: je Seed 3·m Zahlen in [0, 1)."""
    z = np.array([zufallswerte(s, 3 * m) for s in seeds])
    return z[:, :m], z[:, m:2 * m], z[:, 2 * m:]


def startpunkte_gemeinsam(seeds, m: int = C.M) -> tuple[np.ndarray, np.ndarray]:
    """Startwerte des gemeinsamen Lerners (m² Türpaare) und seines Gegners (m Türen)."""
    z = np.array([zufallswerte(s, m * m + m) for s in seeds])
    return z[:, :m * m], z[:, m * m:]


@dataclass(frozen=True)
class Lauf:
    plan: np.ndarray        # (T, S): Wert des Plans jeder Runde
    gemeinsam: np.ndarray   # (T, S): Wert der gemeinsamen Spielweise bis zur Runde
    produkt: np.ndarray     # (T, S): Wert des Produkts der Mittel bis zur Runde (beim gemeinsamen Lerner leer)
    letzte: tuple           # Mischungen der letzten Runde: (x1, x2, y) bzw. (x, y), je (S, ·)

    @property
    def plan_zweite_haelfte(self) -> np.ndarray:
        """Mittel der Rundenwerte über die zweite Hälfte, je Startpunkt."""
        t = len(self.plan)
        return self.plan[t // 2:].mean(axis=0)

    @property
    def anteil_ueber_ohne_los(self) -> np.ndarray:
        """Anteil der Runden der zweiten Hälfte, in denen der Plan mehr als 1/4 wert ist."""
        t = len(self.plan)
        return (self.plan[t // 2:] > C.WERT_OHNE_LOS).mean(axis=0)


def lauf_getrennt(start, art: str = "rm", gegner: str = "lernt", runden: int = C.T) -> Lauf:
    """Zwei Wachen lernen jede für sich; der Gegner lernt mit demselben Verfahren oder antwortet in jeder Runde bestmöglich."""
    s1, s2, sy = start
    w1, w2, g = Lerner(art, s1), Lerner(art, s2), Lerner(art, sy)
    n, m = s1.shape
    plan, gemeinsam, produkt = np.empty((runden, n)), np.empty((runden, n)), np.empty((runden, n))
    summe_paar, summe1, summe2 = np.zeros((n, m)), np.zeros((n, m)), np.zeros((n, m))
    for t in range(1, runden + 1):
        x1, x2 = w1.strategie(), w2.strategie()
        paar = Sz.paarwerte(x1, x2)
        y = Sz.beste_antwort(paar) if gegner == "beste" else g.strategie()
        summe_paar += paar
        summe1 += x1
        summe2 += x2
        plan[t - 1] = Sz.wert(paar)
        gemeinsam[t - 1] = Sz.wert(summe_paar / t)
        produkt[t - 1] = Sz.wert(Sz.paarwerte(summe1 / t, summe2 / t))
        g1, g2 = Sz.nutzen_wachen(x1, x2, y)
        w1.lerne(x1, g1)
        w2.lerne(x2, g2)
        if gegner != "beste":
            g.lerne(y, -paar)
    return Lauf(plan, gemeinsam, produkt, (x1, x2, y))


def lauf_gemeinsam(start, art: str = "rm", gegner: str = "lernt", runden: int = C.T) -> Lauf:
    """Ein einziger Lerner wählt das Türpaar beider Wachen (wie mit gemeinsamem Los); der Gegner lernt mit oder antwortet bestmöglich."""
    sl, sy = start
    lerner, g = Lerner(art, sl), Lerner(art, sy)
    n, m = sy.shape
    matrix = Sz.gemeinsame_matrix(m)
    plan, gemeinsam = np.empty((runden, n)), np.empty((runden, n))
    summe = np.zeros((n, m))
    for t in range(1, runden + 1):
        x = lerner.strategie()
        paar = x @ matrix.T
        y = Sz.beste_antwort(paar) if gegner == "beste" else g.strategie()
        summe += paar
        plan[t - 1] = Sz.wert(paar)
        gemeinsam[t - 1] = Sz.wert(summe / t)
        lerner.lerne(x, y @ matrix)
        if gegner != "beste":
            g.lerne(y, -paar)
    return Lauf(plan, gemeinsam, np.empty((0, n)), (x, y))
