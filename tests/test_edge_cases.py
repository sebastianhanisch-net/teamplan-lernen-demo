"""Randfälle: eine Runde, eine Aktion je Summe, alle Summen negativ, Startwerte mit Gleichständen, große Seeds."""

import numpy as np
import pytest

import tle_algorithm as A
import tle_constants as C
import tle_evaluation as ev


def test_eine_runde():
    lauf = A.lauf_getrennt(A.startpunkte([1]), runden=1)
    assert lauf.plan.shape == (1, 1) and lauf.gemeinsam[0, 0] == pytest.approx(lauf.plan[0, 0])
    assert lauf.plan_zweite_haelfte.shape == (1,)


def test_alle_summen_nicht_positiv_heisst_halb_halb():
    assert A.mischung_aus_summen(np.array([[0.0, 0.0], [-1.0, -2.0]])).tolist() == [[0.5, 0.5], [0.5, 0.5]]
    assert A.mischung_aus_summen(np.array([[-1.0, 2.0]])).tolist() == [[0.0, 1.0]]


def test_drei_tueren_gleichverteilt():
    assert A.mischung_aus_summen(np.zeros((1, 3))).tolist() == [[pytest.approx(1 / 3)] * 3]


def test_start_genau_gleichmaessig_haelt_gegen_die_beste_antwort_nur_in_der_ersten_runde():
    lauf = A.lauf_getrennt(tuple(np.zeros((1, 2)) for _ in range(3)), "rm", "beste", runden=50)
    assert lauf.plan[0, 0] == pytest.approx(0.25) and np.all(lauf.plan[1:] < 1e-9)


@pytest.mark.parametrize("seed", [0, C.SEED_MAX])
@pytest.mark.parametrize("gegner", list(C.GEGNER))
def test_seeds_an_den_raendern(seed, gegner):
    e = ev.analysiere(seed, gegner)
    assert 0 <= e.getrennt <= 0.5 and 0 <= e.gemeinsam <= 0.5
    for art in C.VERFAHREN:
        v = ev.analysiere_verfahren(seed, gegner, art)
        assert 0 <= v.je_runde <= 0.25 + 1e-12 and len(v.plan_kurve) == C.T


def test_hedge_und_gradient_bleiben_endlich():
    for art in ("hedge", "ogda"):
        lauf = A.lauf_getrennt(A.startpunkte([2]), art)
        assert np.isfinite(lauf.plan).all() and np.isfinite(lauf.gemeinsam).all()
