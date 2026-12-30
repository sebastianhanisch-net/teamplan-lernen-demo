"""Verdikte an von Hand gesetzten Werten: jede Zahl im Text und jede Schwelle steht hier."""

import tle_evaluation as ev


def test_komma():
    assert ev.komma(0.4849) == "0,485" and ev.komma(-0.00001) == "0,000" and ev.komma(-0.25) == "-0,250"
    assert ev.tausender(2000) == "2 000"


def test_getrennt_unter_einem_viertel():
    art, text = ev.verdict_getrennt(0.0004)
    assert art == "warning" and "**Nein.**" in text and "**0,000**" in text and "**0,25**" in text


def test_getrennt_schwellen():
    assert ev.verdict_getrennt(0.2399)[0] == "warning"
    assert ev.verdict_getrennt(0.24)[0] == "info"                       # 0,25 - 0,01 gehört noch zum Band
    assert ev.verdict_getrennt(0.25)[0] == "info"
    assert ev.verdict_getrennt(0.26)[0] == "info"
    art, text = ev.verdict_getrennt(0.30)
    assert art == "success" and "**0,300**" in text and "nur, wenn man den Verlauf mit gemeinsamem Los nachspielt" in text


def test_gemeinsam_gut_im_verlauf_schlecht_je_runde():
    art, text = ev.verdict_gemeinsam(0.491, 0.077)
    assert art == "info" and "**0,491**" in text and "**0,077**" in text and "0,50" in text
    assert ev.verdict_gemeinsam(0.4, 0.25)[0] == "info"                 # genau 0,25 gilt noch nicht als gut
    art, text = ev.verdict_gemeinsam(0.494, 0.4935)
    assert art == "success" and "**0,493**" in text or "**0,494**" in text


def test_verfahren_gute_mittel_schlechte_runden():
    art, text = ev.verdict_verfahren(0.24, 0.42, 0.024)
    assert art == "warning" and "Mittelwerte höher als die einzelnen Runden" in text
    for zahl in ("0,420", "0,240", "0,024"):
        assert zahl in text


def test_verfahren_alles_klein():
    art, text = ev.verdict_verfahren(0.0, 0.0003, 0.0)
    assert art == "warning" and "Alles klein" in text


def test_verfahren_nah_beieinander():
    art, text = ev.verdict_verfahren(0.2499, 0.2503, 0.2434)
    assert art == "info" and "**0,250**" in text and "**0,243**" in text


def test_verfahren_schwellen():
    assert "Mittelwerte höher" in ev.verdict_verfahren(0.0, 0.2, 0.0999)[1]
    assert "höchstens 0,1" in ev.verdict_verfahren(0.0, 0.2, 0.1)[1]        # genau 0,1 zählt noch als nah
    assert "Alles klein" in ev.verdict_verfahren(0.0, 0.0999, 0.0)[1]


def test_tuer_text_und_letzte_runde():
    assert ev.tuer_text(1.0) == "an Tür 1" and ev.tuer_text(0.0) == "an Tür 2"
    assert ev.tuer_text(0.48) == "an Tür 1 mit 48 %, sonst an Tür 2"
    e = ev.analysiere(35, "lernt")
    text = ev.letzte_runde_text(e)
    assert "Runde 2 000" in text and "Wache 1 steht an Tür 1" in text and "der Gegner steht an Tür 2" in text and "**0,000**" in text
