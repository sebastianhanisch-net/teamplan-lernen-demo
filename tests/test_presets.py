"""Presets: vollständig, gültig, Standard-Preset gleich Standardeinstellung, jedes liefert sein Verdikt."""

import pytest

import tle_constants as C
import tle_evaluation as ev
import tle_presets as P


def test_jedes_preset_hat_hilfe_und_alle_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_werte_sind_waehlbar():
    for preset in C.PRESETS.values():
        assert 0 <= preset["seed"] <= C.SEED_MAX and preset["gegner"] in C.GEGNER and preset["verfahren"] in C.VERFAHREN


def test_erstes_preset_ist_der_standard():
    erstes = next(iter(C.PRESETS.values()))
    assert erstes == {"seed": C.DEFAULT_SEED, "gegner": C.DEFAULT_GEGNER, "verfahren": C.DEFAULT_VERFAHREN}


def test_setting_specs_decken_jeden_preset_schluessel():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


@pytest.mark.parametrize("name,art", [("Gegner lernt mit", "warning"), ("Gegner antwortet bestmöglich", "info")])
def test_preset_und_verdikt_passen_zusammen(name, art):
    p = C.PRESETS[name]
    e = ev.analysiere(p["seed"], p["gegner"])
    assert ev.verdict_getrennt(e.getrennt)[0] == art
