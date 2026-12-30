"""Findet Lernen den Plan? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Zwei Wachen lernen durch Wiederholen, jede für sich, gegen einen Gegner: Halten sie wenigstens die 1/4, die ein eigener Münzwurf je Wache sicher
bringt? Verglichen wird im selben Maß mit einem einzigen Lerner über beide Türen (wie mit gemeinsamem Los). Alle Rückmeldungen sind Erwartungswerte,
der Zufalls-Seed legt nur die Startwerte fest.

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")       # ein BLAS-Thread vor dem ersten numpy-Import (weniger Rundungsunterschiede)
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import tle_constants as C
import tle_evaluation as ev
from tle_layout import dunkles_design, kopf_css
from tle_pdf_export import bericht
from tle_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from tle_visualization import figur_hauptbild, figur_verfahren

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Findet Lernen den Plan? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False, max_entries=60)
def _analyse(seed, gegner):
    return ev.analysiere(seed, gegner)


@st.cache_data(show_spinner=False, max_entries=60)
def _analyse_verfahren(seed, gegner, art):
    return ev.analysiere_verfahren(seed, gegner, art)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in tle_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🎓 Findet Lernen den Plan?")
st.markdown(
    """
Zwei **Wachen** bewachen zwei Türen. Ein Gegner wählt eine davon, und das Team gewinnt nur, wenn **beide** Wachen an dieser Tür stehen. Mit einem
**gemeinsamen Los** gewinnt das Team so in der Hälfte der Fälle (**0,50**), mit je einem eigenen Münzwurf in jedem vierten (**0,25**). Und wenn die Wachen
durch Wiederholen **lernen**, jede für sich: Halten sie wenigstens die 0,25?

Weiter unten: **🚧 Wo die Annahmen enden** und die **📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert Lernen aus Rückmeldung", expanded=True):
    st.markdown(
        """
1. Nach jeder Runde erfährt jede Wache, **was jede ihrer Türen gebracht hätte**, gerechnet über die Wahrscheinlichkeiten der anderen Wache und des Gegners,
   und zählt je Tür auf, um wie viel sie besser oder schlechter gewesen wäre als das, was sie gespielt hat (Fachwort: *Regret*).
2. In der nächsten Runde wählt sie die Türen **im Verhältnis der positiven Summen**; ist keine positiv, halb-halb. Dieses Verfahren heißt **Regret Matching**. Es ist auch in der
   Demo [Nullsummenspiel](https://sebastianhanisch-nullsummenspiel-demo.streamlit.app) erklärt; wie Lkw aus Rückmeldung ihr Tor wählen lernen, zeigt
   [No-Regret-Lernen](https://sebastianhanisch-noregret-demo.streamlit.app) (dort mit dem verwandten Verfahren Hedge).
3. **Ein Maß für beide Seiten:** Gezählt wird, wie oft jedes Türpaar über alle Runden gespielt wurde (die **gemeinsame Spielweise**), und was diese Häufigkeiten
   wert sind, wenn man mit einem gemeinsamen Los daraus zieht und der Gegner bestmöglich antwortet.
        """
    )
    st.caption("Die Anfangssummen sind Zufallszahlen zwischen 0 und 1; der Zufalls-Seed legt sie fest.")

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1,
                           help="Legt die Anfangssummen der Wachen, des gemeinsamen Lerners und des Gegners fest.")
    gegner = st.radio("Gegner", list(C.GEGNER), format_func=C.GEGNER.get, key="gegner_wahl",
                      help="„lernt mit“: Der Gegner lernt mit demselben Verfahren. „antwortet bestmöglich“: Er wählt jede Runde die Tür, die den Wachen am meisten schadet.")
    st.button("🎲 Neuer Zufalls-Seed", width="stretch", on_click=randomize_seed)

seed = int(seed)
e = _analyse(seed, gegner)

reiter_1, reiter_2 = st.tabs(["Getrennt oder gemeinsam", "Andere Verfahren"])

with reiter_1:
    st.markdown("## 🎯 Ergebnis")
    st.markdown(f"Nach **{ev.tausender(C.T)} Runden** Regret Matching, Gegner **{C.GEGNER[gegner]}**, alle Werte sind die gemeinsame Spielweise.")
    m1, m2, m3 = st.columns(3)
    m1.metric("Getrennte Wachen", ev.komma(e.getrennt), delta=f"{ev.komma(e.getrennt - C.WERT_OHNE_LOS)} zu ohne Los (0,25)",
              delta_color="normal" if abs(e.getrennt - C.WERT_OHNE_LOS) > C.TOLERANZ else "off")
    m2.metric("Gemeinsamer Lerner", ev.komma(e.gemeinsam), help="Ein einziger Lerner wählt das Türpaar beider Wachen, als hätten sie ein gemeinsames Los.")
    m3.metric("Bestwert mit Los", ev.komma(C.WERT_MIT_LOS))
    st.plotly_chart(figur_hauptbild(e.getrennt_kurve, e.gemeinsam_kurve), width="stretch", key="bild_hauptbild")
    st.caption("Wert der gemeinsamen Spielweise bis zur jeweiligen Runde. Die gestrichelten Linien zeigen, was ohne Los (0,25) bzw. mit Los (0,50) höchstens sicher ist.")
    pdf_bereich = st.container()
    st.markdown(ev.letzte_runde_text(e))

    st.markdown("---")
    st.markdown("## ❓ Kernfrage: Halten die getrennten Wachen wenigstens 0,25?")
    verdikte = [ev.verdict_getrennt(e.getrennt), ev.verdict_gemeinsam(e.gemeinsam, e.gemeinsam_je_runde)]
    for art, text in verdikte:
        getattr(st, art)(text)

with reiter_2:
    st.markdown("## Andere Lernverfahren, getrennte Wachen")
    verfahren = st.selectbox("Verfahren", list(C.VERFAHREN), format_func=C.VERFAHREN.get, key="verfahren_wahl",
                             help="Gilt für beide Wachen und für den mitlernenden Gegner.")
    st.caption({
        "rm": "Die Türwahl folgt den positiven Summen, wie im ersten Reiter.",
        "rm_plus": "Wie Regret Matching, nur werden negative Summen sofort auf null gesetzt.",
        "hedge": "Jede Tür bekommt ein Gewicht, das mit ihrem bisherigen Gewinn wächst; die Schrittweite wird mit den Runden kleiner.",
        "ogda": "Ein kleiner Schritt (0,05) in Richtung der besseren Tür, mit Vorgriff aus dem letzten Schritt.",
    }[verfahren])
    v = _analyse_verfahren(seed, gegner, verfahren)
    n1, n2, n3 = st.columns(3)
    n1.metric("Plan je Runde", ev.komma(v.je_runde), help="Mittel der Werte der einzelnen Runden über die zweite Hälfte.")
    n2.metric("Produkt der Mittel", ev.komma(v.produkt), help="Jede Wache spielt für sich, was sie im Mittel gespielt hat.")
    n3.metric("Gemeinsame Spielweise", ev.komma(v.gemeinsam), help="Die gespielten Türpaare als Plan mit gemeinsamem Los.")
    st.plotly_chart(figur_verfahren(v.plan_kurve, v.produkt_kurve, v.gemeinsam_kurve), width="stretch", key="bild_verfahren")
    art, text = ev.verdict_verfahren(v.produkt, v.gemeinsam, v.je_runde)
    getattr(st, art)(text)
    st.caption("Ein guter Mittelwert heißt noch nicht, dass je ein guter Plan gespielt wurde.")

sync_query_params({"seed_input": seed, "gegner_wahl": gegner, "verfahren_wahl": verfahren})

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
Die Zahlen unten sind Mediane über die Zufalls-Seeds 1 bis 100 bei 2 000 Runden.

| Annahme | Was passiert, wenn sie nicht gilt |
|---|---|
| **Der Start ist nicht genau gleichmäßig** | Lernt der Gegner mit und beginnen alle bei genau halb-halb, ändert sich nie etwas: Der Plan ist in jeder Runde 0,25 wert. |
| **Der Gegner lernt mit, gleich schnell** | Antwortet er in jeder Runde bestmöglich, halten die getrennten Wachen im Median rund 0,25 (bei rund 1 von 700 Zufalls-Seeds, etwa Seed 323, bleiben sie aber an einer Tür hängen und kommen auf rund 0), und der gemeinsame Lerner spielt auch je Runde rund 0,49. |
| **Das Verfahren ist Regret Matching** | Bei gleich schnell lernendem Gegner ist die gemeinsame Spielweise getrennter Wachen mit Hedge im Median 0,17 (je Seed 0,04 bis 0,45), mit dem optimistischen Gradienten 0,42; dort ist ein Plan der einzelnen Runde (im Mittel der zweiten Hälfte) aber nur 0,02 wert. |
| **Zwei Türen** | Mit drei Türen (nicht in der App wählbar) und mitlernendem Gegner bleibt die gemeinsame Spielweise getrennter Wachen bei 0,000, der gemeinsame Lerner kommt auf 0,32. |
| **Volle Rückmeldung in Erwartung** | Lernen aus dem eigenen Gewinn allein ist hier nicht gemessen. |
| **Keine Absprache** | Die Wachen reden nicht miteinander und sehen kein gemeinsames Signal. Verfahren, die eine Absprache einbauen, sind nicht gemessen. |

Das Beispiel ist klein und absichtlich symmetrisch. In Vorabmessungen an Zufallsspielen (nicht Teil der Tests dieser Demo) war der Absturz selten so
deutlich. Für Regret Matching ist alles gemessen, nichts bewiesen. Auch der gemeinsame Lerner spielt gegen einen mitlernenden Gegner in der einzelnen Runde selten einen guten Plan: Nur in rund
jeder sechsten Runde der zweiten Hälfte ist sein Plan mehr als 0,25 wert.

Verwandt: [Zwei Wachen](https://sebastianhanisch-zwei-wachen-demo.streamlit.app) (woher 0,25 und 0,50 kommen),
[Jede würfelt für sich](https://sebastianhanisch-ohne-gemeinsames-los-demo.streamlit.app) (ein Rechenverfahren sucht den besten Plan ohne Los),
[Zwei lernen gleichzeitig](https://sebastianhanisch-zwei-lernen-demo.streamlit.app) (getrenntes Lernen ohne Gegner),
[Kreisen abstellen](https://sebastianhanisch-letzte-iteration-demo.streamlit.app) (Kreisen zu zweit).
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind zwei Türen, zwei Wachen und ein Gegner, die über viele Runden lernen. Gesucht ist, was die über alle Runden gespielten
Türpaare gegen die beste Antwort des Gegners wert sind.

| Symbol | Bedeutung |
|---|---|
| $d$ | Tür (1 oder 2) |
| $x_{i,t}(d)$ | Wahrscheinlichkeit, mit der Wache $i$ in Runde $t$ Tür $d$ wählt |
| $y_t(d)$ | Wahrscheinlichkeit des Gegners für Tür $d$ |
| $R_{i,t}(d)$ | Summe: um wie viel Tür $d$ bisher besser gewesen wäre |
| $T$ | Zahl der Runden, hier 2 000 |

**Regret Matching.** Mit $R^+ = \max(R, 0)$:

$$
x_{i,t}(d) = \frac{R_{i,t}(d)^+}{\sum_e R_{i,t}(e)^+} \quad (\text{sonst } \tfrac12), \qquad
R_{i,t+1}(d) = R_{i,t}(d) + g_{i,t}(d) - \sum_e x_{i,t}(e)\, g_{i,t}(e)
$$

mit dem Nutzen $g_{1,t}(d) = y_t(d)\, x_{2,t}(d)$ (für Wache 2 entsprechend). Der Gegner macht dasselbe mit dem Nutzen $-x_{1,t}(d)\, x_{2,t}(d)$.

**Gemessen wird**

$$
\text{Plan der Runde} = \min_d x_{1,t}(d)\, x_{2,t}(d), \qquad
\text{Gemeinsame Spielweise} = \min_d \frac1T \sum_{t=1}^{T} x_{1,t}(d)\, x_{2,t}(d),
$$

$$
\text{Produkt der Mittel} = \min_d \bar x_1(d)\, \bar x_2(d), \quad \bar x_i(d) = \frac1T \sum_{t=1}^{T} x_{i,t}(d).
$$

Der **gemeinsame Lerner** wählt direkt das Türpaar $(d_1, d_2)$ mit demselben Verfahren; sein Nutzen ist $y_t(d)$ für das Paar $(d, d)$ und sonst 0.

**Maßstab.** Ohne Los ist $\max_{p,q} \min(pq, (1-p)(1-q)) = \tfrac14$, erreicht bei $p = q = \tfrac12$. Mit Los ist $\max_z \min(z_{11}, z_{22}) = \tfrac12$.

**Warum die Mitte nicht hält.** Drei Zustände sind Gleichgewichte, an denen keiner allein etwas verbessern kann: alle halbe-halbe (Wert 0,25) und die beiden
„Wachen gemeinsam an einer Tür, Gegner an der anderen“ (Wert 0). Für die stetige Fassung von Hedge (Replikator-Dynamik) hat die Mitte die Wachstumsraten
$-0{,}25$ und $0{,}125 \pm 0{,}331\,i$: ein positiver Realteil, die Mitte stößt ab. Auch für den optimistischen Gradienten mit Schritt 0,05 ist der
Spektralradius größer als 1 (1,012). Für Regret Matching, das Hauptverfahren hier, haben wir kein solches Argument (die Linearisierung greift nicht); dort
ist alles gemessen.

**Von Hand (Regret Matching, alle starten mit den Summen (1; 0)).**

| Runde | Wachen | Gegner an Tür 1 | Teamgewinn | Änderung je Wache (Tür 1; Tür 2) | Änderung Gegner | Summe Gegner danach |
|---|---|---|---|---|---|---|
| 1 | beide Tür 1 | 1 | 1 | (0; −1) | (0; +1) | (1; 1) |
| 2 | beide Tür 1 | 1/2 | 1/2 | (0; −1/2) | (−1/2; +1/2) | (1/2; 3/2) |
| 3 | beide Tür 1 | 1/4 | 1/4 | (0; −1/4) | (−3/4; +1/4) | (−1/4; 7/4) |
| 4 | beide Tür 1 | 0 | 0 | (0; 0) | (−1; 0) | (−5/4; 7/4) |

Die Wache vergleicht Tür 2 mit ihrem Gewinn: An Tür 2 stünde sie allein, weil die andere an Tür 1 steht; das brächte 0. Ab Runde 4 ändert sich für die Wachen
nichts mehr, und der Gegner bleibt an Tür 2. Starten dagegen alle (auch der lernende Gegner) bei genau (0; 0), spielen alle halb-halb, alle Änderungen sind 0
und jede Runde ist 0,25 wert.

**Literatur.** N. Basilico, A. Celli, G. De Nittis, N. Gatti: *Team-maxmin equilibrium: efficiency bounds and algorithms*, AAAI 2017 (arXiv 1611.06134),
Theorem 1: Ein Gleichgewicht, an dem keiner allein etwas ändern will, kann für das Team beliebig viel schlechter sein als der beste Plan ohne gemeinsames Los.
        """
    )

with pdf_bereich:
    zeilen_pdf = [("Zufalls-Seed", seed), ("Gegner", C.GEGNER[gegner]), ("Runden", ev.tausender(C.T)),
                  ("Getrennte Wachen (gemeinsame Spielweise)", ev.komma(e.getrennt)), ("Gemeinsamer Lerner (gemeinsame Spielweise)", ev.komma(e.gemeinsam)),
                  ("Gemeinsamer Lerner, Plan je Runde", ev.komma(e.gemeinsam_je_runde)), ("Ohne Los / mit Los", "0,250 / 0,500")]
    stand = (seed, gegner)
    if st.button("📄 PDF erstellen", key="pdf_knopf"):
        st.session_state["pdf"] = (bericht("Findet Lernen den Plan?", zeilen_pdf, [t for _, t in verdikte]), stand)
    if st.session_state.get("pdf", (None, None))[1] == stand:
        st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="teamplan-lernen.pdf", mime="application/pdf", key="pdf_laden")

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
