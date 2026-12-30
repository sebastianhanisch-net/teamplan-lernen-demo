"""Die gemessenen Zahlen aus App und README, neu gerechnet: Zufalls-Seeds 1 bis 100, 2 000 Runden, als Bänder (plattformfest).
Die Zahlen des Fachteils zur Mitte (Wachstumsraten, Spektralradius) prüft test_oracle_teamplan_lernen.py."""

from functools import lru_cache
from pathlib import Path

import numpy as np
import pytest

import tle_algorithm as A
import tle_constants as C
import tle_evaluation as ev

ROOT = Path(__file__).resolve().parent.parent
SEEDS = range(1, 101)


@lru_cache(maxsize=None)
def getrennt(gegner="lernt", art="rm"):
    return A.lauf_getrennt(A.startpunkte(SEEDS), art, gegner)


@lru_cache(maxsize=None)
def gemeinsam(gegner="lernt"):
    return A.lauf_gemeinsam(A.startpunkte_gemeinsam(SEEDS), "rm", gegner)


def med(v):
    return float(np.median(v))


def test_runden_und_massstab():
    assert C.T == 2000 and (C.WERT_OHNE_LOS, C.WERT_MIT_LOS) == (0.25, 0.5)


def test_getrennte_wachen_gegen_lernenden_gegner_sind_nichts_wert():
    b = getrennt().gemeinsam[-1]
    assert med(b) < 0.0005 and b.max() < 0.01                               # Median 0,000, höchstens 0,008
    assert b.max() == pytest.approx(0.0081, abs=0.0006)
    assert np.all(getrennt().plan[-1] < 1e-3) and getrennt().plan_zweite_haelfte.max() < 1e-3


def test_in_100_von_100_beide_an_derselben_tuer_und_der_gegner_an_der_anderen():
    x1, x2, y = getrennt().letzte
    d = np.argmax(x1, axis=1)
    r = np.arange(len(d))
    fest = (x1[r, d] > 0.999) & (x2[r, d] > 0.999) & (y[r, 1 - d] > 0.999)
    assert int(fest.sum()) == 100


def test_gemeinsamer_lerner_nach_allen_runden():
    b = gemeinsam().gemeinsam[-1]
    assert med(b) == pytest.approx(0.49, abs=0.005)
    assert b.min() > 0.47 and b.max() <= 0.5
    assert (round(float(b.min()), 2), round(float(b.max()), 2)) == (0.48, 0.5)


def test_gemeinsamer_lerner_in_der_einzelnen_runde():
    j = gemeinsam()
    assert med(j.plan_zweite_haelfte) == pytest.approx(0.077, abs=0.004)
    assert j.plan_zweite_haelfte.max() < 0.25
    anteil = j.anteil_ueber_ohne_los                                        # „nur in rund jeder sechsten Runde mehr als 0,25“
    assert med(anteil) == pytest.approx(1 / 6, abs=0.01) and anteil.max() < 0.2


def test_gegen_die_beste_antwort():
    b = getrennt("beste").gemeinsam[-1]
    assert b.min() > 0.23 and b.max() < 0.26 and med(b) == pytest.approx(0.25, abs=0.002)
    j = gemeinsam("beste")
    assert med(j.gemeinsam[-1]) == pytest.approx(0.49, abs=0.005) and med(j.plan_zweite_haelfte) == pytest.approx(0.49, abs=0.005)
    assert med(getrennt("beste").plan_zweite_haelfte) == pytest.approx(0.24, abs=0.01)


def test_einzelne_seeds_bleiben_gegen_die_beste_antwort_an_einer_tuer_haengen():
    """„bei rund 1 von 700 Zufalls-Seeds, etwa Seed 323“: gezählt über die Seeds 0 bis 99 999 sind es 141; hier nur zwei Belege."""
    for seed in (323, 581):
        lauf = A.lauf_getrennt(A.startpunkte([seed]), "rm", "beste")
        x1, x2, _ = lauf.letzte
        assert lauf.gemeinsam[-1, 0] < 0.002 and np.argmax(x1[0]) == np.argmax(x2[0]) and x1[0].max() > 0.999 and x2[0].max() > 0.999


def test_andere_verfahren_gegen_lernenden_gegner():
    hedge = getrennt(art="hedge")
    b = hedge.gemeinsam[-1]
    assert med(b) == pytest.approx(0.17, abs=0.03)                          # „Hedge im Median 0,17 (je Seed 0,04 bis 0,45)“
    assert b.min() == pytest.approx(0.04, abs=0.015) and b.max() == pytest.approx(0.45, abs=0.04)
    assert med(hedge.plan_zweite_haelfte) < 0.005
    ogda = getrennt(art="ogda")
    assert med(ogda.gemeinsam[-1]) == pytest.approx(0.42, abs=0.02) and ogda.gemeinsam[-1].min() > 0.3
    assert med(ogda.plan_zweite_haelfte) == pytest.approx(0.02, abs=0.01) and ogda.plan_zweite_haelfte.max() < 0.08
    assert med(ogda.produkt[-1]) == pytest.approx(0.24, abs=0.02)
    plus = getrennt(art="rm_plus")
    assert med(plus.gemeinsam[-1]) < 0.0005 and plus.gemeinsam[-1].max() < 0.01


def test_gegen_beste_antwort_alle_verfahren_bei_einem_viertel():
    for art in C.VERFAHREN:
        lauf = getrennt("beste", art)
        for v in (lauf.gemeinsam[-1], lauf.produkt[-1], lauf.plan_zweite_haelfte):
            assert v.min() > 0.2 and v.max() < 0.26, art


def test_drei_tueren():
    g = A.lauf_getrennt(A.startpunkte(SEEDS, 3))
    j = A.lauf_gemeinsam(A.startpunkte_gemeinsam(SEEDS, 3))
    assert med(g.gemeinsam[-1]) < 0.0005 and g.gemeinsam[-1].max() < 0.01
    assert med(j.gemeinsam[-1]) == pytest.approx(0.32, abs=0.01)


def test_verdikte_auf_allen_seeds():
    for b in getrennt().gemeinsam[-1]:
        assert ev.verdict_getrennt(float(b))[0] == "warning"
    for b in getrennt("beste").gemeinsam[-1]:
        assert ev.verdict_getrennt(float(b))[0] == "info"
    for gegner, art in (("lernt", "info"), ("beste", "success")):
        j = gemeinsam(gegner)
        for w, d in zip(j.gemeinsam[-1], j.plan_zweite_haelfte):
            assert ev.verdict_gemeinsam(float(w), float(d))[0] == art


@pytest.mark.parametrize("art,erwartet", [("rm", "Alles klein"), ("rm_plus", "Alles klein"), ("ogda", "Mittelwerte höher")])
def test_verdikt_reiter_2_gegen_lernenden_gegner(art, erwartet):
    lauf = getrennt(art=art)
    for a, b, d in zip(lauf.produkt[-1], lauf.gemeinsam[-1], lauf.plan_zweite_haelfte):
        assert erwartet in ev.verdict_verfahren(float(a), float(b), float(d))[1]


def test_readme_nennt_die_gemessenen_werte():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for zahl in ("0,000", "0,008", "0,49", "0,48", "0,50", "0,077", "0,25", "100 von 100", "0,17", "0,42", "0,02", "0,32", "2 000"):
        assert zahl in text, zahl


def test_standardseed_wie_in_app_und_handrechnung():
    e = ev.analysiere(C.DEFAULT_SEED, "lernt")
    assert e.getrennt < 0.001 and 0.48 < e.gemeinsam < 0.5
    assert (e.wache1, e.wache2, e.gegner) == (1.0, 1.0, 0.0)
