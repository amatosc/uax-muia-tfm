"""Pruebas del formato de números de lib/report.py."""

import numpy as np
import pytest

from lib.report import num, pct


@pytest.mark.parametrize(
    ("x", "decimals", "expected"),
    [
        (1234.5, 1, "1.234,5"),
        (-0.25, 2, "−0,25"),
        (0.0004, 3, "0,000"),
        (-0.0004, 3, "0,000"),  # redondea a cero: sin signo menos
        (-0.004, 2, "0,00"),
        (np.float64(-0.0001), 3, "0,000"),
        (-0.0006, 3, "−0,001"),
        (2590158, 0, "2.590.158"),
    ],
)
def test_num(x, decimals, expected):
    assert num(x, decimals) == expected


def test_num_missing():
    assert num(np.nan) == "—"


def test_pct():
    assert pct(-0.04) == "0,0 %"
    assert pct(53.7) == "53,7 %"
    assert pct(np.nan) == "—"
