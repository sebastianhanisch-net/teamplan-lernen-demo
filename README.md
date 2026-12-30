# Findet Lernen den Plan? – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-teamplan-lernen-demo.streamlit.app/)**

Konzepte-Demo der Reihe „Team gegen Gegner“ für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Zwei Wachen bewachen zwei Türen, ein Gegner wählt eine davon, und das Team gewinnt nur, wenn **beide** Wachen an dieser Tür stehen. Mit einem gemeinsamen Los gewinnt das Team so in der Hälfte der Fälle (0,50), mit je einem eigenen Münzwurf in jedem vierten (0,25). Die Demo fragt: **Zwei Wachen lernen durch Wiederholen, jede für sich. Halten sie wenigstens die 0,25?**

## Warum dieses Problem

Lernen aus Rückmeldung ist ein beliebter Weg zu einem Plan: spielen, sehen, was die eigenen Möglichkeiten gebracht hätten, anpassen. Bei einem Team gegen einen Gegner kann das schiefgehen, und zwar so, dass das Team am Ende weniger hat als ohne jede Absprache.

## Modell

- Zwei Türen, zwei Wachen, ein Gegner. Das Team gewinnt, wenn beide Wachen die Tür des Gegners treffen. Bewertet wird gegen einen Gegner, der die Wahrscheinlichkeiten kennt, nicht den Ausgang.
- Rückmeldung nach jeder Runde: was jede eigene Tür in Erwartung gebracht hätte, bei den Wahrscheinlichkeiten der anderen (volle Rückmeldung).
- Die Startsummen der Lerner sind Zufallszahlen zwischen 0 und 1 aus dem Zufalls-Seed (SplitMix64). Alle aktualisieren gleichzeitig, 2 000 Runden.
- Gegner: lernt mit demselben Verfahren und gleich schnell, oder antwortet in jeder Runde bestmöglich (bei Gleichstand die Tür mit der kleineren Nummer).

**Das Maß, für beide Seiten dasselbe:** *gemeinsame Spielweise* = wie oft jedes Türpaar über alle Runden gespielt wurde; ihr Wert ist die Gewinnwahrscheinlichkeit, wenn man mit gemeinsamem Los daraus zieht und der Gegner bestmöglich antwortet. Formeln im 📐-Expander der App.

## Methodik

- **Getrennte Wachen:** jede für sich mit Regret Matching (die Türen im Verhältnis der positiven Summen „um wie viel wäre diese Tür besser gewesen“).
- **Gemeinsamer Lerner:** ein einziger Lerner wählt das Türpaar beider Wachen (wie mit gemeinsamem Los), mit demselben Verfahren.
- **Andere Verfahren** (zweiter Reiter, getrennte Wachen): Regret Matching+, Hedge (Schrittweite sinkt mit der Rundenzahl) und der optimistische Gradient mit Schrittweite 0,05.

## Befunde (gemessen, keine Behauptungen)

Zufalls-Seeds 1 bis 100, 2 000 Runden, Mediane, wenn nicht anders gesagt. Die Zahlen dieser Tabelle prüft `tests/test_claims.py`; die Häufigkeit „1 von 700“ ist über die Zufalls-Seeds 0 bis 99 999 gezählt (141), der Test prüft davon die Seeds 323 und 581.

| Frage | Befund |
|---|---|
| Was ist der gemeinsame Verlauf getrennter Wachen wert, wenn der Gegner mitlernt? | **0,000** (höchstens 0,008). Ein eigener Münzwurf je Wache bringt sicher 0,25. |
| Wie endet ein Lauf gegen den mitlernenden Gegner? | In 100 von 100 Läufen stehen in der letzten Runde beide Wachen an derselben Tür und der Gegner an der anderen. |
| Und der gemeinsame Lerner, Gegner lernt mit? | **0,49** (0,48 bis 0,50), bestmöglich mit Los wäre 0,50. |
| Spielt er in der einzelnen Runde gut? | Nein: Der Plan einer Runde ist im Mittel der zweiten Hälfte nur 0,077 wert, und nur in rund jeder sechsten Runde mehr als 0,25. |
| Gegner antwortet jede Runde bestmöglich | Getrennte Wachen im Median rund 0,25 (bei rund 1 von 700 Zufalls-Seeds bleiben sie an einer Tür hängen und kommen auf rund 0, etwa Seed 323), gemeinsamer Lerner 0,49, dieser auch in der einzelnen Runde. |
| Anderes Verfahren, mitlernender Gegner | Gemeinsame Spielweise getrennter Wachen: Hedge 0,17 (0,04 bis 0,45), optimistischer Gradient 0,42. Ein Plan der einzelnen Runde ist beim optimistischen Gradienten im Mittel der zweiten Hälfte aber nur 0,02 wert. |
| Drei Türen, mitlernender Gegner (nicht in der App wählbar) | Getrennte Wachen 0,000, gemeinsamer Lerner 0,32. |

## Ehrliche Grenzen

- Gezeigt ist ein kleines, absichtlich symmetrisches Beispiel. In Vorabmessungen an Zufallsspielen (nicht Teil dieser Tests) war der Absturz selten so deutlich.
- Volle Rückmeldung in Erwartung. Gezogene Züge und reines Lernen aus dem eigenen Gewinn sind hier nicht getestet.
- Die Lerner reden nicht miteinander und sehen kein gemeinsames Signal. Verfahren, die eine Absprache einbauen, sind nicht gemessen.
- Für Regret Matching ist alles gemessen, nichts bewiesen. Für die stetige Fassung von Hedge und für den optimistischen Gradienten lässt sich zeigen, dass die Mitte (alle halb-halb) abstößt (Fachteil der App).
- Auch der gemeinsame Lerner spielt gegen einen mitlernenden Gegner in der einzelnen Runde meist keinen guten Plan.

## Verifikation

- **Kern:** die ersten vier Runden gegen eine Handrechnung; Eigenschaften (Werte in den Grenzen, Plan einer Runde nie über 0,25, Vertauschen der Türnamen vertauscht den Verlauf, genau gleichmäßiger Start bleibt bei 0,25; die letzten beiden mit mitlernendem Gegner).
- **Orakel:** die ersten 8 Runden mit exakten Brüchen (`fractions`); die getrennten Wachen (Regret Matching, 5 Zufalls-Seeds) in einer reinen Python-Schleife über 2 000 Runden mit voller Türpaar-Tabelle; die drei Gleichgewichte auf einem Raster; die Linearisierung der Mitte numerisch (`tests/test_oracle_teamplan_lernen.py`).
- **Aussagen:** `tests/test_claims.py` rechnet die gemessenen Zahlen der App und dieser README über die Zufalls-Seeds 1 bis 100 neu, als Bänder (plattformfest); die Zahlen des Fachteils zur Mitte prüft der Orakel-Test.
- **Oberfläche:** AppTest-Rauchtests (jeder Knopf, jede Auswahl, Permalink, PDF), Layout, Footer, Presets, Laufzeit-Importe.
- **Testzahl:** 117 Tests (`pytest --collect-only -q tests`).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `requirements-dev.txt` / `requirements.txt` | Laufzeit plus pytest / Laufzeit |
| `tle_algorithm.py` | Lernverfahren und Läufe |
| `tle_constants.py` | feste Annahmen, Farben, Presets |
| `tle_evaluation.py` | Kennzahlen und Verdikte |
| `tle_layout.py` | fester Kopf (Stylesheet) |
| `tle_pdf_export.py` | PDF-Bericht |
| `tle_presets.py` | Permalink, Presets, Zufalls-Seed-Knopf |
| `tle_rng.py` | SplitMix64 |
| `tle_scenario.py` | das Spiel: Gewinn, Rückmeldung, beste Antwort |
| `tle_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `tests/` | siehe Verifikation |

## Bewusst nicht umgesetzt

- Das Beispiel „eine Wache reicht“: Ob Lerner den Plan finden, hängt dort am Verfahren (Vormessung mit 20 000 Runden, nicht Teil dieser Tests), das macht die Aussage uneindeutig.
- Ein Regler für die Rundenzahl: fest 2 000.
- Verfahren mit gemeinsamem Signal oder Absprache.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
