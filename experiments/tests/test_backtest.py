"""Pruebas de lib/backtest.py con series sintéticas."""

import numpy as np
import pandas as pd
import pytest

from lib.backtest import backtest, performance

C = 0.005  # coste por lado


def panel(**series):
    """Panel a partir de listas (NaN = sin cotización), sobre un calendario común."""
    n = max(len(v) for v in series.values())
    index = pd.bdate_range("2020-01-01", periods=n)
    return pd.DataFrame({s: v + [np.nan] * (n - len(v)) for s, v in series.items()}, index=index, dtype=float)


def geometric(start, step, n):
    """Precios con una rentabilidad simple constante `step` por sesión."""
    return list(start * (1 + step) ** np.arange(n))


def everywhere(close):
    return pd.DataFrame(True, index=close.index, columns=close.columns)


def constant(close, value):
    return pd.DataFrame(value, index=close.index, columns=close.columns, dtype=float)


def test_largo_gana_y_corto_pierde_la_subida():
    close = panel(A=geometric(100, 0.01, 6))
    long = backtest(constant(close, 1), close, everywhere(close), 0)
    short = backtest(constant(close, -1), close, everywhere(close), 0)
    assert long["bruta"].to_numpy() == pytest.approx(0.01)
    assert short["bruta"].to_numpy() == pytest.approx(-0.01)


def test_fuera_del_mercado_no_rinde_ni_paga():
    close = panel(A=geometric(100, 0.01, 6))
    out = backtest(constant(close, 0), close, everywhere(close), C)
    assert (out[["bruta", "coste", "neta", "rotación", "exposición"]] == 0).all().all()


def test_igual_peso_sobre_todo_el_universo():
    # A sube un 1 % y B no opera: A recibe la mitad del capital.
    close = panel(A=geometric(100, 0.01, 6), B=[100.0] * 6)
    signals = close.copy()
    signals["A"], signals["B"] = 1.0, 0.0
    out = backtest(signals, close, everywhere(close), 0)
    assert out["bruta"].to_numpy() == pytest.approx(0.005)
    assert out["exposición"].to_numpy() == pytest.approx(0.5)


def test_coste_en_cada_cambio_de_posicion():
    close = panel(A=[100.0] * 6, B=[100.0] * 6)
    signals = close.copy()
    signals["A"] = [1, 1, -1, 0, 0, 0]  # abre, mantiene, gira (dos lados), cierra
    signals["B"] = 0.0
    out = backtest(signals, close, everywhere(close), C)
    assert out["rotación"].to_numpy() == pytest.approx([0.5, 0, 1, 0.5, 0])
    assert out["coste"].to_numpy() == pytest.approx(C * np.array([0.5, 0, 1, 0.5, 0]))
    assert out["neta"].to_numpy() == pytest.approx(-out["coste"].to_numpy())


def test_retorno_de_t_a_t_mas_1_con_la_senal_de_t():
    close = panel(A=[100, 110, 99, 99])
    signals = constant(close, 0)
    signals.iloc[1] = 1  # largo al cierre de la sesión 1: gana el retorno de 1 a 2
    out = backtest(signals, close, everywhere(close), 0)
    assert list(out.index) == list(close.index[1:])
    assert out["bruta"].to_numpy() == pytest.approx([0, -0.1, 0])


def test_senal_fuera_del_universo_no_opera():
    close = panel(A=geometric(100, 0.01, 6), B=geometric(100, 0.02, 6))
    universe = everywhere(close)
    universe["B"] = False
    out = backtest(constant(close, 1), close, universe, 0)
    assert out["bruta"].to_numpy() == pytest.approx(0.01)  # solo A, con todo el capital


def test_deslistado_cierra_la_posicion_tras_el_ultimo_cierre():
    close = panel(A=[100.0, 101.0, 102.0], B=[100.0] * 6)  # A deja de cotizar en la sesión 2
    signals = constant(close, 0)
    signals["A"] = 1.0
    out = backtest(signals, close, everywhere(close), C)
    assert out["bruta"].iloc[0] == pytest.approx(0.01 / 2)
    assert out["bruta"].iloc[2] == 0  # tras el último cierre de A no hay retorno
    assert out["rotación"].to_numpy() == pytest.approx([0.5, 0, 0, 0.5, 0])  # cierre de la mitad del capital en la sesión 3


def test_posicion_de_varias_sesiones():
    # Una señal +1 en la sesión 0 con posiciones de 3 sesiones: 1/3 del capital hasta la sesión 3, en que se cierra.
    close = panel(A=geometric(100, 0.01, 6))
    signals = constant(close, 0)
    signals.iloc[0] = 1
    out = backtest(signals, close, everywhere(close), C, holding=3)
    assert out["exposición"].to_numpy() == pytest.approx([1 / 3, 1 / 3, 1 / 3, 0, 0])
    assert out["bruta"].to_numpy() == pytest.approx([0.01 / 3, 0.01 / 3, 0.01 / 3, 0, 0])
    assert out["rotación"].to_numpy() == pytest.approx([1 / 3, 0, 0, 1 / 3, 0])


def test_carteras_solapadas_se_compensan():
    # +1 en la sesión 0 y −1 en la 1, con posiciones de 2 sesiones: en la 1, la cartera nueva compensa a la anterior.
    close = panel(A=[100.0] * 6)
    signals = constant(close, 0)
    signals.iloc[0], signals.iloc[1] = 1, -1
    out = backtest(signals, close, everywhere(close), C, holding=2)
    assert out["exposición"].to_numpy() == pytest.approx([0.5, 0, 0.5, 0, 0])
    assert out["rotación"].to_numpy() == pytest.approx([0.5, 0.5, 0.5, 0.5, 0])


def test_senal_no_valida():
    close = panel(A=[100.0] * 4)
    with pytest.raises(ValueError):
        backtest(constant(close, 0.5), close, everywhere(close), 0)


def daily(net, turnover=0.0):
    return pd.DataFrame({"neta": net, "rotación": turnover})


def test_metricas_con_rentabilidad_constante():
    r = 2**-10  # exacto en coma flotante: la desviación típica sale 0 sin errores de redondeo
    m = performance(daily([r] * 252, 0.2))
    assert m["annual_return"] == pytest.approx((1 + r) ** 252 - 1)
    assert np.isnan(m["sharpe"])  # sin variación
    assert m["max_drawdown"] == 0
    assert m["turnover"] == pytest.approx(0.2)


def test_sharpe_anualizado():
    net = [0.02, -0.01] * 126
    m = performance(daily(net))
    assert m["sharpe"] == pytest.approx(np.sqrt(252) * np.mean(net) / np.std(net, ddof=1))


def test_maxima_caida():
    assert performance(daily([0.1, -0.5, 0.2]))["max_drawdown"] == pytest.approx(0.5)
    assert performance(daily([-0.2, 0.1]))["max_drawdown"] == pytest.approx(0.2)  # cae desde el capital inicial
