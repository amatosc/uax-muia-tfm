"""Pruebas de lib/features.py con series sintéticas."""

import numpy as np
import pandas as pd
import pytest

from lib.features import at, fit_scaler, lag_features, lstm_inputs, scale, simple_returns, to_panel

WINDOW = 4


@pytest.fixture
def close():
    index = pd.bdate_range("2020-01-01", periods=10)
    a = 100 * np.cumprod([1, 1.01, 0.98, 1.02, 1.03, 0.99, 1.01, 1.0, 1.02, 0.97])
    b = [np.nan, np.nan, 50, 51, 52, 53, 54, 55, 56, 57]  # empieza a cotizar en la posición 2
    return pd.DataFrame({"A": a, "B": b}, index=index)


def test_retornos_simples(close):
    r = simple_returns(close)
    assert r["A"].iloc[1] == pytest.approx(0.01)
    assert np.isnan(r["B"].iloc[2])  # primera sesión de B: sin retorno


def test_secuencias_lstm(close):
    r = simple_returns(close)
    x, keys = lstm_inputs(r, close.index[WINDOW:], WINDOW)
    # A tiene ventana completa desde la posición 4; B, desde la 6 (primer retorno en la 3).
    assert x.shape == (6 + 4, WINDOW, 1)
    assert x.dtype == np.float32
    assert ("2020-01-07", "B") not in keys  # posición 4: la ventana de B incluye NaN
    i = keys.get_loc((close.index[-1], "A"))
    assert x[i, -1, 0] == pytest.approx(r["A"].iloc[-1])  # la última fila es r_t
    np.testing.assert_allclose(x[i, :, 0], r["A"].iloc[-WINDOW:], rtol=1e-6)


def test_secuencias_sin_informacion_del_futuro(close):
    r = simple_returns(close)
    changed = r.copy()
    changed.iloc[7:] = 0.5
    t = close.index[6]
    x1, _ = lstm_inputs(r, [t], WINDOW)
    x2, _ = lstm_inputs(changed, [t], WINDOW)
    np.testing.assert_array_equal(x1, x2)


def test_rentabilidades_acumuladas(close):
    f = lag_features(close, [1, 3])
    row = f.loc[(close.index[5], "A")]
    assert row["r1"] == pytest.approx(close["A"].iloc[5] / close["A"].iloc[4] - 1)
    assert row["r3"] == pytest.approx(close["A"].iloc[5] / close["A"].iloc[2] - 1)
    assert (close.index[4], "B") not in f.index  # B no tiene p_{t−3}
    assert not f.isna().any().any()


def test_escalado_con_el_entrenamiento():
    train, test = np.array([1.0, 2.0, 3.0, np.nan]), np.array([5.0])
    mean, std = fit_scaler(train)
    assert (mean, std) == pytest.approx((2.0, np.std([1, 2, 3])))
    assert scale(test, mean, std)[0] == pytest.approx((5 - 2) / std)


def test_valores_de_un_panel_y_vuelta(close):
    keys = pd.MultiIndex.from_tuples([(close.index[3], "B"), (close.index[0], "A")])
    np.testing.assert_allclose(at(close, keys), [51, 100])
    back = to_panel([1.0, -1.0], keys, close)
    assert back.shape == close.shape
    assert back.loc[close.index[3], "B"] == 1 and back.loc[close.index[0], "A"] == -1
    assert back.notna().to_numpy().sum() == 2
    with pytest.raises(KeyError):
        at(close, pd.MultiIndex.from_tuples([(close.index[0], "Z")]))
