"""Konstanten: feste Annahmen, Verfahren, Farben und Presets."""

M = 2                        # Türen (die App zeigt 2; der Kern rechnet auch mit mehr, siehe Tests)
T = 2000                     # Runden je Lauf, fest
SEED_MAX, DEFAULT_SEED = 999999, 35

WERT_OHNE_LOS = 0.25         # beide Wachen je halb-halb
WERT_MIT_LOS = 0.5           # beide gemeinsam auf Tür 1 oder Tür 2, je halb
TOLERANZ = 0.01              # bis hierhin gilt ein Wert als „ungefähr 1/4“
SCHERE = 0.1                 # ab diesem Abstand zwischen Mittelwert und einzelner Runde heißt es „Mittelwerte höher als die einzelnen Runden“
ETA_GRADIENT = 0.05          # Schrittweite des optimistischen Gradienten

GEGNER = {"lernt": "lernt mit", "beste": "antwortet bestmöglich"}
DEFAULT_GEGNER = "lernt"
VERFAHREN = {"rm": "Regret Matching", "rm_plus": "Regret Matching+", "hedge": "Hedge", "ogda": "Optimistischer Gradient"}
DEFAULT_VERFAHREN = "rm"

FARBE_GETRENNT = "#d1495b"
FARBE_GEMEINSAM = "#2F6B65"
FARBE_RUNDE = "rgba(237,139,0,0.55)"
FARBE_PRODUKT = "#4c78a8"
FARBE_HILFSLINIE = "rgba(128,128,128,0.9)"

PRESETS = {
    "Gegner lernt mit": {"seed": DEFAULT_SEED, "gegner": "lernt", "verfahren": DEFAULT_VERFAHREN},
    "Gegner antwortet bestmöglich": {"seed": DEFAULT_SEED, "gegner": "beste", "verfahren": DEFAULT_VERFAHREN},
}
PRESET_HELP = {
    "Gegner lernt mit": "Der Gegner lernt mit demselben Verfahren und gleich schnell wie die Wachen.",
    "Gegner antwortet bestmöglich": "Der Gegner spielt in jeder Runde die Tür, die den Wachen am meisten schadet.",
}
