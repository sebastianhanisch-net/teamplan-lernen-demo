"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import numpy as np
import plotly.graph_objects as go

import tle_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=380):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=-0.22, x=0),
                      plot_bgcolor="rgba(0,0,0,0)", hovermode="x unified", separators=", ")   # Dezimalkomma an Achsen und Hinweisen
    fig.update_xaxes(title_text="Runde")
    return lock_axes(fig)


def _hilfslinien(fig):
    """0,25 (ohne Los) und 0,5 (mit Los) als gestrichelte Linien; die Beschriftung steht über der Linie am rechten Rand."""
    for y, text in ((C.WERT_OHNE_LOS, "ohne Los: 0,25"), (C.WERT_MIT_LOS, "mit Los: 0,50")):
        fig.add_hline(y=y, line=dict(color=C.FARBE_HILFSLINIE, width=1.5, dash="dash"),
                      annotation_text=text, annotation_position="top right")


def _linie(x, y, name, farbe, breite=3, hover="%{y:.3f}"):
    return go.Scatter(x=x, y=y, mode="lines", name=name, line=dict(color=farbe, width=breite), hovertemplate=hover + "<extra>" + name + "</extra>")


def figur_hauptbild(getrennt: np.ndarray, gemeinsam: np.ndarray):
    """Wert der gemeinsamen Spielweise bis zur jeweiligen Runde, getrennt gegen gemeinsam."""
    x = np.arange(1, len(getrennt) + 1)
    fig = go.Figure()
    fig.add_trace(_linie(x, getrennt, "getrennte Wachen", C.FARBE_GETRENNT))
    fig.add_trace(_linie(x, gemeinsam, "gemeinsamer Lerner", C.FARBE_GEMEINSAM))
    _hilfslinien(fig)
    fig.update_yaxes(title_text="Wert der gemeinsamen Spielweise", range=[-0.02, 0.58])
    return _base(fig)


def figur_verfahren(plan: np.ndarray, produkt: np.ndarray, gemeinsam: np.ndarray):
    """Plan jeder Runde, Produkt der Mittel und gemeinsame Spielweise (getrennte Wachen)."""
    x = np.arange(1, len(plan) + 1)
    fig = go.Figure()
    fig.add_trace(_linie(x, plan, "Plan der Runde", C.FARBE_RUNDE, breite=1.2))
    fig.add_trace(_linie(x, produkt, "Produkt der Mittel", C.FARBE_PRODUKT))
    fig.add_trace(_linie(x, gemeinsam, "gemeinsame Spielweise", C.FARBE_GETRENNT))
    _hilfslinien(fig)
    fig.update_yaxes(title_text="Gewinnwahrscheinlichkeit", range=[-0.02, 0.58])
    return _base(fig)
