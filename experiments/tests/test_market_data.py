"""Pruebas de lib/market_data.py con un CSV sintético."""

import pandas as pd

from lib.market_data import load_ohlcv

ROWS = [
    ("2020-01-02 05:00:00+00:00", 10.0),
    ("2020-01-02 05:00:00+00:00", 11.0),  # duplicado antes del corte
    ("2020-01-03 05:00:00+00:00", 12.0),
    ("2020-01-06 05:00:00+00:00", 13.0),
    ("2020-01-06 05:00:00+00:00", 14.0),  # duplicado después del corte
]


def write_csv(tmp_path):
    df = pd.DataFrame(ROWS, columns=["timestamp", "close"])
    for column in ["open", "high", "low"]:
        df[column] = df["close"]
    df["volume"] = 100
    path = tmp_path / "X_day_yfinance.csv"
    df.to_csv(path, index=False)
    return path


def test_fecha_de_sesion_y_duplicados_conservando_el_ultimo(tmp_path):
    df, duplicated = load_ohlcv(write_csv(tmp_path), "day")
    assert duplicated == 2
    assert list(df.index) == list(pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"]))
    assert df.loc["2020-01-02", "close"] == 11.0


def test_corte_antes_de_contar_duplicados(tmp_path):
    df, duplicated = load_ohlcv(write_csv(tmp_path), "day", end="2020-01-03")
    assert duplicated == 1  # el posterior al corte no cuenta
    assert df.index.max() == pd.Timestamp("2020-01-03")
