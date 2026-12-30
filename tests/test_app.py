"""End-to-end mit Streamlits AppTest: Start, jedes Preset und jeder Knopf, jede Auswahl jedes Reglers, Permalink, PDF."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import tle_constants as C
import tle_presets as P

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer
ARTEN = ("selectbox", "radio", "number_input")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for name, wert in query.items():
        at.query_params[name] = wert
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _regler(at, key):
    for art in ARTEN:
        try:
            return getattr(at, art)(key=key)
        except KeyError:
            continue
    raise AssertionError("Regler fehlt: " + key)


def test_app_loads_without_exception():
    at = _app()
    assert at.title[0].value and len(at.metric) == 6 and len(at.tabs) == 2


def test_every_button_click_does_not_raise():
    anzahl = len(_app().button)
    assert anzahl >= 4
    for i in range(anzahl):
        at = _app()
        at.button[i].click().run()
        assert not at.exception, [str(e) for e in at.exception]


@pytest.mark.parametrize("key", list(P.SETTING_SPECS))
def test_every_choice_of_every_control_does_not_raise(key):
    spec = P.SETTING_SPECS[key]
    for wert in (spec.wahl or (spec.lo, spec.hi)):
        at = _app()
        _regler(at, key).set_value(wert).run()
        assert not at.exception, (key, wert, [str(e) for e in at.exception])


@pytest.mark.parametrize("verfahren", list(C.VERFAHREN))
def test_jedes_verfahren_gegen_beide_gegner(verfahren):
    for gegner in C.GEGNER:
        at = _app(gegner=gegner, verfahren=verfahren)
        assert at.session_state["verfahren_wahl"] == verfahren and at.session_state["gegner_wahl"] == gegner


def test_permalink_wird_uebernommen_und_begrenzt():
    at = _app(seed="5000000", gegner="beste", verfahren="hedge")
    assert at.session_state["seed_input"] == C.SEED_MAX and at.session_state["gegner_wahl"] == "beste" and at.session_state["verfahren_wahl"] == "hedge"
    at = _app(seed="quatsch", gegner="niemand", verfahren="exp3")
    assert at.session_state["seed_input"] == C.DEFAULT_SEED and at.session_state["gegner_wahl"] == "lernt" and at.session_state["verfahren_wahl"] == "rm"


def test_permalink_folgt_den_reglern():
    at = _app()
    at.radio(key="gegner_wahl").set_value("beste").run()
    assert at.query_params["gegner"] in ("beste", ["beste"])                    # je nach Streamlit-Version Text oder Liste


def test_pdf_button_offers_a_download():
    at = _app()
    at.button(key="pdf_knopf").click().run()
    assert not at.exception and at.session_state["pdf"][0][:4] == b"%PDF"


def test_verdikte_und_kennzahlen_je_gegner():
    at = _app()
    assert any("**Nein.**" in w.value for w in at.warning)
    assert at.metric[0].value == "0,000" and at.metric[2].value == "0,500"
    assert at.metric[0].delta.startswith("-")                                  # st.metric erkennt nur das ASCII-Minus
    at.radio(key="gegner_wahl").set_value("beste").run()
    assert any("**Ungefähr ja.**" in i.value for i in at.info)
