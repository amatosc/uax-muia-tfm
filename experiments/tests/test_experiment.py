"""Pruebas de lib/experiment.py con cierres y un universo sintéticos."""

import numpy as np
import pandas as pd
import pytest

from lib import periods as lp
from lib.experiment import period_data, period_labels
from lib.features import at
from lib.periods import study_periods, train_windows

SESSIONS = pd.bdate_range("2020-01-01", periods=120)
TICKERS = {
    "A": [{"start": "2019-01-01", "end": None}],  # siempre en el índice
    "B": [{"start": "2019-01-01", "end": "2020-05-01"}],  # sale tras el corte: se mantiene en la prueba
    "C": [{"start": "2020-05-01", "end": None}],  # entra tras el corte: fuera del periodo
}
RULES = dict(window=10, validation_share=0.25, ewma_lambda=0.94, sign_horizon=3, horizon=3, multiplier=1.0)
LAGS = [1, 2, 5, 10]


def closes(seed=0):
    rng = np.random.default_rng(seed)
    return pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.02, (len(SESSIONS), 3)), axis=0)), index=SESSIONS, columns=list(TICKERS))


def windows(close):
    # Corte en la sesión 79: entrenamiento de 40 sesiones (30 + 10 de validación interna) y prueba de 20.
    p = study_periods(close.index, SESSIONS[79], 40, 20, 20)
    return train_windows(p)[0], lp.test_windows(p)[0]


def data(close, inputs="lstm"):
    train_w, test_w = windows(close)
    return period_data(close, TICKERS, train_w, test_w, inputs=inputs, lags=LAGS, **RULES)


def test_partes_sin_solaparse_y_purgadas():
    close = closes()
    (cut, start, _), (_, test_start, test_end) = windows(close)
    d = data(close)
    for name, lab in d["parts"].items():
        fit, inner = (lab[part]["keys"].get_level_values("fecha") for part in ("entrenamiento", "validación interna"))
        assert fit.min() >= start and fit.max() < inner.min()
        if name == "signo":
            # Purga: la etiqueta del signo se resuelve 3 sesiones después y no llega a la parte siguiente.
            assert SESSIONS.get_loc(fit.max()) + 3 < SESSIONS.get_loc(inner.min())
            assert SESSIONS.get_loc(inner.max()) + 3 == SESSIONS.get_loc(cut)
    test = d["keys"]["prueba"].get_level_values("fecha")
    assert test.min() == test_start and test.max() == test_end
    assert d["keys"]["validación interna"].get_level_values("fecha").max() == cut


def test_universo_de_los_miembros_en_el_corte():
    d = data(closes())
    assert d["values"] == 2
    assert set(d["keys"]["prueba"].get_level_values("ticker")) == {"A", "B"}


def test_lstm_y_xgboost_con_las_mismas_observaciones():
    close = closes()
    lstm, lags = data(close), data(close, "lags")
    for name in ("validación interna", "prueba"):
        assert lstm["keys"][name].equals(lags["keys"][name])
        assert lstm["predict"][name].shape == (len(lstm["keys"][name]), RULES["window"], 1)
        assert lags["predict"][name].shape == (len(lags["keys"][name]), len(LAGS))
    for label in lstm["parts"]:
        for name in ("entrenamiento", "validación interna"):
            a, b = lstm["parts"][label][name], lags["parts"][label][name]
            assert a["keys"].equals(b["keys"])
            assert np.array_equal(a["y"], b["y"]) and np.allclose(a["w"], b["w"])
    assert not np.isnan(lags["predict"]["prueba"]).any()


def test_entrenamiento_no_ve_la_prueba():
    # Otros precios después del corte no cambian nada del entrenamiento: ni etiquetas, ni pesos, ni la normalización.
    close = closes()
    (cut, _, _), _ = windows(close)
    other = close.copy()
    other.loc[other.index > cut] *= np.exp(np.random.default_rng(1).normal(0, 0.1, other.loc[other.index > cut].shape))
    a, b = data(close), data(other)
    for label in a["parts"]:
        for name in ("entrenamiento", "validación interna"):
            pa, pb = a["parts"][label][name], b["parts"][label][name]
            assert pa["keys"].equals(pb["keys"])
            assert np.array_equal(pa["x"], pb["x"]) and np.array_equal(pa["y"], pb["y"]) and np.array_equal(pa["w"], pb["w"])
    assert not np.array_equal(a["predict"]["prueba"], b["predict"]["prueba"])


def test_clases_y_pesos():
    d = data(closes())
    assert set(np.unique(d["parts"]["signo"]["entrenamiento"]["y"])) <= {0, 1}
    assert set(np.unique(d["parts"]["triple barrera"]["entrenamiento"]["y"])) <= {-1, 0, 1}
    assert d["parts"]["triple barrera"]["entrenamiento"]["w"].mean() == pytest.approx(1)


def test_entradas_desconocidas():
    with pytest.raises(ValueError):
        data(closes(), "otra")


def labels_of(close):
    train_w, test_w = windows(close)
    return period_labels(close, TICKERS, train_w, test_w, **RULES)


def test_partes_de_period_labels_son_las_de_period_data():
    close = closes()
    d, pl = data(close), labels_of(close)
    for label, masks in pl["parts"].items():
        for name, mask in masks.items():
            keys = d["parts"][label][name]["keys"]
            assert at(mask, keys).all()  # cada observación de la parte está en la máscara
            # y la máscara no tiene más que las que tienen entradas completas
            assert mask.to_numpy().sum() >= len(keys)
    inner = at(pl["parts"]["signo"]["validación interna"], d["keys"]["validación interna"])
    assert inner.sum() == len(d["parts"]["signo"]["validación interna"]["keys"])


def test_etiquetas_de_prueba_con_precios_posteriores():
    close = closes()
    (cut, _, _), (_, test_start, test_end) = windows(close)
    pl = labels_of(close)
    test = pl["test_labels"]
    # Hasta el corte coinciden con las del entrenamiento salvo las que este no resuelve (las últimas sesiones).
    sign = pl["labels"]["signo"]["label"]
    both = sign.notna()
    assert test["signo"].loc[:cut][both].equals(sign[both])
    # En la prueba hay etiqueta en todas las sesiones: la muestra sigue tras el final de la prueba.
    assert test["signo"].loc[test_start:test_end, "A"].notna().all()
    assert test["triple barrera"].loc[test_start:test_end, "A"].notna().all()
    assert ((test["retorno"] > 0) == (test["signo"] == 1))[test["retorno"].notna()].all().all()
    assert set(pl["panel"].columns) == {"A", "B"}
