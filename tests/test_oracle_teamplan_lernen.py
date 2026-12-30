"""Orakel: derselbe Lauf noch einmal auf anderem Weg, ohne die numpy-Funktionen der Demo.

1. Regret Matching mit exakten Brüchen (`fractions`) für die ersten Runden, einschließlich des gemeinsamen Lerners.
2. Eine schlichte Schleife in reinem Python über 2 000 Runden, mit der die gemeinsame Spielweise über die volle Häufigkeitstabelle aller vier
   Türpaare bewertet wird (statt nur über die beiden gleichen Paare).
3. Die Linearisierung der Mitte: die Schrittabbildung des optimistischen Gradienten aus der Demo numerisch abgeleitet, und die Replikator-Dynamik."""

from fractions import Fraction as F

import numpy as np
import pytest

import tle_algorithm as A
import tle_constants as C
import tle_scenario as Sz

H, NULL, EINS = F(1, 2), F(0), F(1)


def mischung(summen):
    pos = [max(r, NULL) for r in summen]
    s = sum(pos)
    return [p / s for p in pos] if s > 0 else [F(1, len(summen))] * len(summen)


def schritt(summen, x, g):
    ev = sum(a * b for a, b in zip(x, g))
    return [r + gg - ev for r, gg in zip(summen, g)]


def exakt_getrennt(starts, runden):
    """(Plan je Runde, gemeinsame Spielweise je Runde) mit Brüchen; Gegner lernt mit."""
    r1, r2, ry = [list(s) for s in starts]
    summe = [NULL, NULL]
    plan, gemeinsam = [], []
    for t in range(1, runden + 1):
        x1, x2, y = mischung(r1), mischung(r2), mischung(ry)
        paar = [x1[d] * x2[d] for d in range(2)]
        summe = [summe[d] + paar[d] for d in range(2)]
        plan.append(min(paar))
        gemeinsam.append(min(s / t for s in summe))
        r1 = schritt(r1, x1, [y[d] * x2[d] for d in range(2)])
        r2 = schritt(r2, x2, [y[d] * x1[d] for d in range(2)])
        ry = schritt(ry, y, [-p for p in paar])
    return plan, gemeinsam


@pytest.mark.parametrize("starts", [
    ([F(1), F(0)], [F(1), F(0)], [F(1), F(0)]),
    ([F(3, 4), F(1, 4)], [F(1, 8), F(5, 8)], [F(1, 2), F(3, 8)]),
    ([F(5, 8), F(3, 8)], [F(1, 4), F(3, 4)], [F(7, 8), F(1, 8)]),
])
def test_numpy_lauf_gegen_brueche(starts):
    n = 8
    plan, gemeinsam = exakt_getrennt(starts, n)
    lauf = A.lauf_getrennt(tuple(np.array([[float(v) for v in s]]) for s in starts), runden=n)
    assert lauf.plan[:, 0].tolist() == pytest.approx([float(v) for v in plan], abs=1e-12)
    assert lauf.gemeinsam[:, 0].tolist() == pytest.approx([float(v) for v in gemeinsam], abs=1e-12)


def test_gemeinsamer_lerner_gegen_brueche():
    start_l, start_y = [F(1, 4), F(1, 2), F(1, 8), F(3, 8)], [F(1, 2), F(1, 4)]
    r, ry = list(start_l), list(start_y)
    summe, erwartet = [NULL, NULL], []
    for t in range(1, 9):
        x, y = mischung(r), mischung(ry)
        paar = [x[0], x[3]]                                             # beide Wachen an Tür 1 bzw. beide an Tür 2
        summe = [summe[d] + paar[d] for d in range(2)]
        erwartet.append(float(min(s / t for s in summe)))
        r = schritt(r, x, [y[0], NULL, NULL, y[1]])
        ry = schritt(ry, y, [-p for p in paar])
    lauf = A.lauf_gemeinsam((np.array([[float(v) for v in start_l]]), np.array([[float(v) for v in start_y]])), runden=8)
    assert lauf.gemeinsam[:, 0].tolist() == pytest.approx(erwartet, abs=1e-12)


def schleife(seed, gegner, runden=C.T):
    """Reines Python: gemeinsame Spielweise über die 2x2-Häufigkeitstabelle aller Türpaare, Gegner bestmöglich oder lernend."""
    z = A.zufallswerte(seed, 6)
    r1, r2, ry = z[:2], z[2:4], z[4:]
    tabelle = [[0.0, 0.0], [0.0, 0.0]]

    def m(summen):
        a, b = max(summen[0], 0.0), max(summen[1], 0.0)
        return [a / (a + b), b / (a + b)] if a + b > 0 else [0.5, 0.5]

    def up(summen, x, g):
        ev = x[0] * g[0] + x[1] * g[1]
        return [summen[0] + (g[0] - ev), summen[1] + (g[1] - ev)]

    letzter = 0.0
    for _ in range(runden):
        x1, x2 = m(r1), m(r2)
        paar = [x1[0] * x2[0], x1[1] * x2[1]]
        y = ([1.0, 0.0] if paar[0] <= paar[1] else [0.0, 1.0]) if gegner == "beste" else m(ry)
        for i in range(2):
            for j in range(2):
                tabelle[i][j] += x1[i] * x2[j]
        letzter = min(paar)
        r1 = up(r1, x1, [y[0] * x2[0], y[1] * x2[1]])
        r2 = up(r2, x2, [y[0] * x1[0], y[1] * x1[1]])
        if gegner != "beste":
            ry = up(ry, y, [-paar[0], -paar[1]])
    # Wert gegen die beste Antwort: über ein Raster gemischter Gegner, nicht nur über die zwei Türen
    wert = min(q / 100 * tabelle[0][0] + (1 - q / 100) * tabelle[1][1] for q in range(101)) / runden
    return wert, letzter


@pytest.mark.parametrize("gegner", list(C.GEGNER))
def test_lauf_ueber_2000_runden_gegen_die_schleife(gegner):
    seeds = [1, 5, 17, 35, 99]
    lauf = A.lauf_getrennt(A.startpunkte(seeds), "rm", gegner)
    for i, seed in enumerate(seeds):
        wert, letzter = schleife(seed, gegner)
        assert lauf.gemeinsam[-1, i] == pytest.approx(wert, abs=1e-5), seed
        assert lauf.plan[-1, i] == pytest.approx(letzter, abs=1e-3), seed


def test_mitte_ist_gleichgewicht_und_genau_drei_gleichgewichte_im_raster():
    def gewinn(p, q, r):
        return r * p * q + (1 - r) * (1 - p) * (1 - q)

    def gleichgewicht(p, q, r):
        basis = gewinn(p, q, r)
        return (all(gewinn(a, q, r) <= basis for a in (NULL, EINS)) and all(gewinn(p, b, r) <= basis for b in (NULL, EINS))
                and all(gewinn(p, q, c) >= basis for c in (NULL, EINS)))

    raster = [F(i, 4) for i in range(5)]
    alle = sorted((p, q, r) for p in raster for q in raster for r in raster if gleichgewicht(p, q, r))
    assert alle == sorted([(H, H, H), (EINS, EINS, NULL), (NULL, NULL, EINS)])
    assert [gewinn(*z) for z in [(H, H, H), (EINS, EINS, NULL), (NULL, NULL, EINS)]] == [F(1, 4), NULL, NULL]


def test_massstab_auf_dem_raster():
    raster = [F(i, 100) for i in range(101)]
    assert max(min(p * q, (1 - p) * (1 - q)) for p in raster for q in raster) == F(1, 4) == F(Sz.wert_ohne_los(2)).limit_denominator()
    assert max(min(z, 1 - z) for z in raster) == H == F(Sz.wert_mit_los(2)).limit_denominator()


def test_linearisierung_des_optimistischen_gradienten():
    """Die Ableitung der Demo-Schrittabbildung in der Mitte, numerisch, ergibt den Spektralradius 1,012 (> 1)."""
    eta = C.ETA_GRADIENT

    def abbildung(z):
        p, q, r, lp, lq, lr = z                                         # Zustände und letzte Rückmeldungen (Differenz Tür 1 minus Tür 2)
        x1, x2, y = (np.array([[v, 1 - v]]) for v in (p, q, r))
        paar = Sz.paarwerte(x1, x2)
        g1, g2 = Sz.nutzen_wachen(x1, x2, y)
        neu = []
        for x, g, alt in ((x1, g1, lp), (x2, g2, lq), (y, -paar, lr)):
            l = A.Lerner("ogda", x, eta)
            l.t = 1
            l.letzte = np.array([[alt / 2, -alt / 2]])                  # nur die Differenz zählt nach der Projektion
            l.lerne(x, g)
            neu.append(l.x[0, 0])
        diff = [float(g1[0, 0] - g1[0, 1]), float(g2[0, 0] - g2[0, 1]), float(-(paar[0, 0] - paar[0, 1]))]
        return np.array(neu + diff)

    mitte = np.array([0.5, 0.5, 0.5, 0.0, 0.0, 0.0])
    assert np.allclose(abbildung(mitte), mitte)
    h = 1e-6
    jac = np.array([(abbildung(mitte + h * e) - abbildung(mitte - h * e)) / (2 * h) for e in np.eye(6)]).T
    rho = max(abs(np.linalg.eigvals(jac)))
    assert rho == pytest.approx(1.012, abs=0.001)


def test_wachstumsraten_der_replikator_dynamik_in_der_mitte():
    def f(z):
        p, q, r = z
        return np.array([p * (1 - p) * (q + r - 1), q * (1 - q) * (p + r - 1), -r * (1 - r) * (p + q - 1)])

    h = 1e-6
    m = np.array([0.5, 0.5, 0.5])
    jac = np.array([(f(m + h * e) - f(m - h * e)) / (2 * h) for e in np.eye(3)]).T
    ew = sorted(np.linalg.eigvals(jac), key=lambda v: (v.real, v.imag))
    assert ew[0] == pytest.approx(-0.25, abs=1e-6)
    for v, erwartet in zip(ew[1:], (0.125 - 0.3307j, 0.125 + 0.3307j)):
        assert v.real == pytest.approx(erwartet.real, abs=1e-4) and v.imag == pytest.approx(erwartet.imag, abs=1e-3)
