"""Gemeinsame Fixtures: die Handstartwerte, an denen der Lauf Runde für Runde nachgerechnet wird."""

import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def hand_start():
    """Alle drei (Wache 1, Wache 2, Gegner) starten mit den Summen (1; 0), bevorzugen also Tür 1."""
    s = np.array([[1.0, 0.0]])
    return s, s.copy(), s.copy()
