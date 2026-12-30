"""Kern gegen die Handrechnung (Tabelle im Fachteil) und gegen Eigenschaften, die für jeden Start gelten müssen."""

import numpy as np
import pytest

import tle_algorithm as A
import tle_constants as C
import tle_scenario as Sz

#            x1 = x2     Gegner an Tür 1   Teamgewinn   Summe Gegner danach
HANDTABELLE = [
    (1, 1.0, 1.0, (1.0, 1.0)),
    (2, 0.5, 0.5, (0.5, 1.5)),
    (3, 0.25, 0.25, (-0.25, 1.75)),
    (4, 0.0, 0.0, (-1.25, 1.75)),
]


def test_handrechnung_runde_fuer_runde(hand_start):
    s1, s2, sy = hand_start
    w1, w2, g = A.Lerner("rm", s1), A.Lerner("rm", s2), A.Lerner("rm", sy)
    for _, gegner_tuer1, gewinn, summe_gegner in HANDTABELLE:
        x1, x2, y = w1.strategie(), w2.strategie(), g.strategie()
        assert x1[0].tolist() == [1.0, 0.0] and x2[0].tolist() == [1.0, 0.0]
        assert y[0, 0] == pytest.approx(gegner_tuer1)
        paar = Sz.paarwerte(x1, x2)
        assert float((y * paar).sum()) == pytest.approx(gewinn)
        g1, g2 = Sz.nutzen_wachen(x1, x2, y)
        w1.lerne(x1, g1)
        w2.lerne(x2, g2)
        g.lerne(y, -paar)
        assert g.summen[0].tolist() == pytest.approx(summe_gegner)


def test_nach_runde_4_aendert_sich_fuer_die_wachen_nichts(hand_start):
    lauf = A.lauf_getrennt(hand_start, runden=20)
    assert np.all(lauf.plan == 0.0)                                     # ein reiner Plan ist gegen die beste Antwort nichts wert
    x1, x2, y = lauf.letzte
    assert x1[0].tolist() == [1.0, 0.0] and x2[0].tolist() == [1.0, 0.0] and y[0].tolist() == [0.0, 1.0]


@pytest.mark.parametrize("art", list(C.VERFAHREN))
def test_genau_gleichmaessiger_start_bleibt_bei_einem_viertel(art):
    start = tuple(np.zeros((1, 2)) for _ in range(3))
    lauf = A.lauf_getrennt(start, art, runden=200)
    assert np.allclose(lauf.plan, 0.25, atol=1e-9) and np.allclose(lauf.gemeinsam, 0.25, atol=1e-9) and np.allclose(lauf.produkt, 0.25, atol=1e-9)


@pytest.mark.parametrize("art", list(C.VERFAHREN))
@pytest.mark.parametrize("gegner", list(C.GEGNER))
def test_werte_bleiben_in_den_grenzen(art, gegner):
    lauf = A.lauf_getrennt(A.startpunkte(range(1, 21)), art, gegner, runden=300)
    for feld in (lauf.plan, lauf.gemeinsam, lauf.produkt):
        assert feld.min() >= -1e-12 and feld.max() <= 0.5 + 1e-12
    assert lauf.plan.max() <= 0.25 + 1e-12                              # ohne Los ist ein Plan höchstens 1/4 wert
    assert lauf.produkt.max() <= 0.25 + 1e-12


@pytest.mark.parametrize("art", ["rm", "rm_plus", "hedge", "ogda"])
def test_vertauschen_der_tuernamen_vertauscht_den_verlauf(art):
    s1, s2, sy = A.startpunkte(range(1, 6))
    normal = A.lauf_getrennt((s1, s2, sy), art, runden=200)
    getauscht = A.lauf_getrennt((s1[:, ::-1], s2[:, ::-1], sy[:, ::-1]), art, runden=200)
    for a, b in zip((normal.plan, normal.gemeinsam, normal.produkt), (getauscht.plan, getauscht.gemeinsam, getauscht.produkt)):
        assert np.allclose(a, b, atol=1e-9)
    for a, b in zip(normal.letzte, getauscht.letzte):
        assert np.allclose(a, b[:, ::-1], atol=1e-9)


def test_viele_startpunkte_nebeneinander_rechnen_wie_einzeln():
    viele = A.lauf_getrennt(A.startpunkte([3, 7, 9]), runden=200)
    for i, seed in enumerate((3, 7, 9)):
        einer = A.lauf_getrennt(A.startpunkte([seed]), runden=200)
        assert np.allclose(einer.gemeinsam[:, 0], viele.gemeinsam[:, i]) and np.allclose(einer.plan[:, 0], viele.plan[:, i])
    joint = A.lauf_gemeinsam(A.startpunkte_gemeinsam([3, 7]), runden=200)
    einzeln = A.lauf_gemeinsam(A.startpunkte_gemeinsam([7]), runden=200)
    assert np.allclose(einzeln.gemeinsam[:, 0], joint.gemeinsam[:, 1])


def test_startwerte_kommen_aus_dem_seed():
    s1, s2, sy = A.startpunkte([35])
    z = A.zufallswerte(35, 6)
    assert [*s1[0], *s2[0], *sy[0]] == z
    assert all(0 <= v < 1 for v in z)
    sl, sg = A.startpunkte_gemeinsam([35])
    assert [*sl[0], *sg[0]] == z and sl.shape == (1, 4) and sg.shape == (1, 2)


def test_beste_antwort_bei_gleichstand_nimmt_die_kleinere_tuer():
    paar = np.array([[0.2, 0.2], [0.3, 0.1]])
    assert Sz.beste_antwort(paar).tolist() == [[1.0, 0.0], [0.0, 1.0]]


def test_gemeinsame_matrix_trifft_nur_die_gleiche_tuer():
    assert Sz.gemeinsame_matrix(2).tolist() == [[1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def test_simplex_projektion_bleibt_im_simplex():
    v = np.array([[1.4, -0.2], [0.5, 0.5], [0.0, 0.0], [3.0, 1.0]])
    p = A.simplex_projektion(v)
    assert np.allclose(p.sum(axis=1), 1) and p.min() >= 0
    assert p[0].tolist() == pytest.approx([1.0, 0.0]) and p[2].tolist() == pytest.approx([0.5, 0.5])


def test_unbekanntes_verfahren_wird_abgelehnt():
    with pytest.raises(ValueError):
        A.Lerner("exp3", np.zeros((1, 2)))
