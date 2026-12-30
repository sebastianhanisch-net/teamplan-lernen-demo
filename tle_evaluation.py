"""Kennzahlen eines Zufalls-Seeds und die Verdikte der App als reine Funktionen (Art, Text)."""

from dataclasses import dataclass

import numpy as np

import tle_algorithm as A
import tle_constants as C


def komma(x: float, stellen: int = 3) -> str:
    """Zahl mit Dezimalkomma; winzige Werte erscheinen als 0,000 statt als -0,000."""
    text = f"{x:.{stellen}f}".replace(".", ",")
    return text.lstrip("-") if float(text.replace(",", ".")) == 0 else text


def tausender(n: int) -> str:
    return f"{n:,}".replace(",", " ")


@dataclass(frozen=True)
class Ergebnis:
    """Reiter 1: getrennte Wachen und der gemeinsame Lerner unter demselben Gegner."""

    getrennt_kurve: np.ndarray      # gemeinsame Spielweise bis zur Runde
    gemeinsam_kurve: np.ndarray
    getrennt: float                 # gemeinsame Spielweise nach allen Runden
    gemeinsam: float
    getrennt_je_runde: float        # Mittel der Rundenwerte über die zweite Hälfte
    gemeinsam_je_runde: float
    getrennt_letzte: float          # Plan der letzten Runde
    gemeinsam_letzte: float
    anteil_ueber: float             # Runden der zweiten Hälfte, in denen der gemeinsame Lerner mehr als 1/4 wert spielt
    wache1: float                   # Wahrscheinlichkeit für Tür 1 in der letzten Runde
    wache2: float
    gegner: float


def analysiere(seed: int, gegner: str) -> Ergebnis:
    g = A.lauf_getrennt(A.startpunkte([seed]), "rm", gegner)
    j = A.lauf_gemeinsam(A.startpunkte_gemeinsam([seed]), "rm", gegner)
    x1, x2, y = g.letzte
    return Ergebnis(
        g.gemeinsam[:, 0], j.gemeinsam[:, 0], float(g.gemeinsam[-1, 0]), float(j.gemeinsam[-1, 0]),
        float(g.plan_zweite_haelfte[0]), float(j.plan_zweite_haelfte[0]), float(g.plan[-1, 0]), float(j.plan[-1, 0]),
        float(j.anteil_ueber_ohne_los[0]), float(x1[0, 0]), float(x2[0, 0]), float(y[0, 0]),
    )


@dataclass(frozen=True)
class VerfahrenErgebnis:
    """Reiter 2: getrennte Wachen mit einem wählbaren Verfahren."""

    plan_kurve: np.ndarray          # Plan jeder Runde
    produkt_kurve: np.ndarray       # Produkt der Mittel je Wache bis zur Runde
    gemeinsam_kurve: np.ndarray     # gemeinsame Spielweise bis zur Runde
    produkt: float
    gemeinsam: float
    je_runde: float                 # Mittel der Rundenwerte über die zweite Hälfte


def analysiere_verfahren(seed: int, gegner: str, art: str) -> VerfahrenErgebnis:
    g = A.lauf_getrennt(A.startpunkte([seed]), art, gegner)
    return VerfahrenErgebnis(g.plan[:, 0], g.produkt[:, 0], g.gemeinsam[:, 0], float(g.produkt[-1, 0]), float(g.gemeinsam[-1, 0]), float(g.plan_zweite_haelfte[0]))


def tuer_text(p1: float) -> str:
    """Mischung einer Seite in Worten; p1 = Wahrscheinlichkeit für Tür 1."""
    if p1 >= 0.995:
        return "an Tür 1"
    if p1 <= 0.005:
        return "an Tür 2"
    return f"an Tür 1 mit {100 * p1:.0f} %, sonst an Tür 2"


def letzte_runde_text(e: Ergebnis, runden: int = C.T) -> str:
    return (f"**Runde {tausender(runden)}** (getrennte Wachen): Wache 1 steht {tuer_text(e.wache1)}; Wache 2 steht {tuer_text(e.wache2)}; "
            f"der Gegner steht {tuer_text(e.gegner)}. Der Plan dieser Runde ist **{komma(e.getrennt_letzte)}** wert, beim gemeinsamen Lerner "
            f"**{komma(e.gemeinsam_letzte)}**.")


def verdict_getrennt(wert: float) -> tuple[str, str]:
    """Frage der Demo: halten getrennte Wachen wenigstens die 1/4, die ein eigener Münzwurf je Wache sicher bringt?"""
    if wert < C.WERT_OHNE_LOS - C.TOLERANZ:
        return "warning", (f"**Nein.** Was die getrennten Wachen über alle Runden zusammen gespielt haben, ist nur **{komma(wert)}** wert. "
                           "Ein eigener Münzwurf je Wache hätte sicher **0,25** gebracht.")
    if wert <= C.WERT_OHNE_LOS + C.TOLERANZ:
        return "info", (f"**Ungefähr ja.** Was die getrennten Wachen über alle Runden zusammen gespielt haben, ist **{komma(wert)}** wert, "
                        "also rund die 0,25 aus einem eigenen Münzwurf je Wache.")
    return "success", (f"**Ja.** Was die getrennten Wachen über alle Runden zusammen gespielt haben, ist **{komma(wert)}** wert, mehr als die 0,25 ohne Los. "
                       "Dieser Wert gilt nur, wenn man den Verlauf mit gemeinsamem Los nachspielt; eine einzelne Runde kann trotzdem nichts wert sein.")


def verdict_gemeinsam(wert: float, je_runde: float) -> tuple[str, str]:
    """Der gemeinsame Lerner: Verlauf gegen einzelne Runde."""
    if je_runde <= C.WERT_OHNE_LOS:
        return "info", (f"Der gemeinsame Lerner kommt über alle Runden auf **{komma(wert)}** (mit Los höchstens 0,50). In der einzelnen Runde spielt er "
                        f"aber keinen guten Plan: im Mittel der zweiten Hälfte nur **{komma(je_runde)}**. Der gute Wert steckt im Verlauf, nicht in einer Runde.")
    return "success", (f"Der gemeinsame Lerner kommt über alle Runden auf **{komma(wert)}** (mit Los höchstens 0,50) und spielt auch in der einzelnen Runde "
                       f"gut: im Mittel der zweiten Hälfte **{komma(je_runde)}**.")


def verdict_verfahren(produkt: float, gemeinsam: float, je_runde: float) -> tuple[str, str]:
    """Sagen die Mittelwerte etwas über die gespielten Runden?"""
    bestes = max(produkt, gemeinsam)
    if bestes - je_runde > C.SCHERE:
        return "warning", (f"**Mittelwerte höher als die einzelnen Runden:** Die gemeinsame Spielweise ist **{komma(gemeinsam)}** wert, das Produkt der Mittel "
                           f"**{komma(produkt)}**, ein Plan einer einzelnen Runde im Mittel aber nur **{komma(je_runde)}**.")
    if bestes < C.SCHERE:
        return "warning", (f"**Alles klein:** gemeinsame Spielweise **{komma(gemeinsam)}**, Produkt der Mittel **{komma(produkt)}**, "
                           f"Plan je Runde **{komma(je_runde)}**, alle unter 0,1.")
    return "info", (f"Der bessere Mittelwert (**{komma(bestes)}**) liegt höchstens 0,1 über dem Plan je Runde (**{komma(je_runde)}**): "
                    f"gemeinsame Spielweise **{komma(gemeinsam)}**, Produkt der Mittel **{komma(produkt)}**.")
