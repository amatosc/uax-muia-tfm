"""Pruebas de lib/labels.py con series sintéticas."""

import numpy as np
import pandas as pd
import pytest

from lib.labels import ewma_volatility, horizon_returns, horizon_t1, sign_labels, triple_barrier

H = 5
SIGMA = 0.01  # σ constante: las barreras quedan en ±k·√H·1 %


def panel(**series):
    """Panel de cierres a partir de listas de precios (NaN = sin cotización)."""
    n = max(len(v) for v in series.values())
    index = pd.bdate_range("2020-01-01", periods=n)
    return pd.DataFrame({s: v + [np.nan] * (n - len(v)) for s, v in series.items()}, index=index, dtype=float)


def barrier(close, k=1 / np.sqrt(H)):
    """Triple barrera con σ constante; con el k por defecto, las barreras quedan en ±1 %."""
    sigma = pd.DataFrame(SIGMA, index=close.index, columns=close.columns)
    return triple_barrier(close, sigma, H, k, k)


def geometric(start, step, n):
    """Precios con un retorno logarítmico constante `step` por sesión."""
    return list(start * np.exp(step * np.arange(n)))


def test_subida_toca_la_barrera_superior():
    close = panel(A=geometric(100, 0.004, 20))  # +0,4 % por sesión: la barrera del 1 % se toca en k = 3
    out = barrier(close)
    assert out["label"]["A"].iloc[0] == 1
    assert out["t1"]["A"].iloc[0] == close.index[3]
    assert out["ret"]["A"].iloc[0] == pytest.approx(0.012)


def test_bajada_toca_la_barrera_inferior():
    close = panel(A=geometric(100, -0.006, 20))
    out = barrier(close)
    assert out["label"]["A"].iloc[0] == -1
    assert out["t1"]["A"].iloc[0] == close.index[2]


def test_serie_plana_es_lateral_en_la_vertical():
    close = panel(A=[100.0] * 20)
    out = barrier(close)
    assert out["label"]["A"].iloc[0] == 0
    assert out["t1"]["A"].iloc[0] == close.index[H]
    assert out["ret"]["A"].iloc[0] == 0


def test_decide_la_primera_barrera_tocada():
    # Baja un 2 % en la primera sesión y luego sube un 5 %: cuenta la bajada.
    close = panel(A=[100, 98, 103, 103, 103, 103, 103, 103])
    assert barrier(close)["label"]["A"].iloc[0] == -1


def test_deslistado_usa_la_ultima_sesion_como_vertical():
    close = panel(A=[100.0, 100.2, 100.1, 100.3], B=[100.0] * 10)  # A deja de cotizar en la posición 3
    out = barrier(close)
    assert out["label"]["A"].iloc[0] == 0
    assert out["t1"]["A"].iloc[0] == close.index[3]
    assert out["ret"]["A"].iloc[0] == pytest.approx(np.log(100.3 / 100))
    assert np.isnan(out["label"]["A"].iloc[3])  # última sesión: sin cierres posteriores


def test_hueco_no_rompe_el_recorrido():
    close = panel(A=[100, 100.2, np.nan, 102, 102, 102, 102, 102])
    out = barrier(close)
    assert out["label"]["A"].iloc[0] == 1
    assert out["t1"]["A"].iloc[0] == close.index[3]


def test_la_barrera_crece_con_la_raiz_del_horizonte():
    close = panel(A=geometric(100, 0.006, 20))  # +0,6 % por sesión
    sigma = pd.DataFrame(SIGMA, index=close.index, columns=close.columns)
    # h = 1: barrera del 1 %, que una sesión no alcanza (lateral).
    assert triple_barrier(close, sigma, 1, 1, 1)["label"]["A"].iloc[0] == 0
    # h = 4: barrera del 2 %, que se toca en la cuarta sesión (2,4 %).
    out = triple_barrier(close, sigma, 4, 1, 1)
    assert out["label"]["A"].iloc[0] == 1
    assert out["t1"]["A"].iloc[0] == close.index[4]


def test_sin_sigma_no_hay_etiqueta():
    close = panel(A=geometric(100, 0.004, 20))
    sigma = pd.DataFrame(np.nan, index=close.index, columns=close.columns)
    assert triple_barrier(close, sigma, H, 1, 1)["label"]["A"].isna().all()


def test_signo_empate_es_clase_cero():
    close = panel(A=[100, 101, 99, 100, 100, 100])
    y = sign_labels(close, 3)["A"]
    assert y.iloc[0] == 0  # 100 → 100: empate
    assert y.iloc[1] == 0  # 101 → 100
    assert y.iloc[2] == 1  # 99 → 100


def test_signo_deslistado_usa_el_ultimo_cierre():
    close = panel(A=[100, 101, 102], B=[100.0] * 10)
    y = sign_labels(close, 5)["A"]
    assert y.iloc[0] == 1
    assert np.isnan(y.iloc[2])


def test_signo_no_mira_mas_alla_del_horizonte():
    a = panel(A=[100, 101, 102, 103, 104, 105])
    b = a.copy()
    b.iloc[4:] = 1.0  # cambia el precio después de t+h para t = 0
    assert sign_labels(a, 3)["A"].iloc[0] == sign_labels(b, 3)["A"].iloc[0]


def test_retorno_de_la_etiqueta_del_signo():
    close = panel(A=[100.0, 101.0, 99.0, 102.0, 98.0], B=[100.0, 103.0])  # B deja de cotizar en la sesión 2
    ret = horizon_returns(close, 2)
    assert ret["A"].iloc[:3].to_numpy() == pytest.approx(np.log([99 / 100, 102 / 101, 98 / 99]))
    assert ret["A"].iloc[3:].isna().all()  # el horizonte pasa del final de la muestra
    assert ret["B"].iloc[0] == pytest.approx(np.log(103 / 100))  # último cierre
    assert (sign_labels(close, 2).dropna() == (ret > 0).astype(float).where(ret.notna()).dropna()).all().all()


def test_fin_de_la_etiqueta_del_signo():
    close = panel(A=[100.0] * 8, B=[100.0] * 8)
    t1 = horizon_t1(close, 3)
    assert t1.shape == close.shape
    assert (t1.iloc[0] == close.index[3]).all()
    assert t1.iloc[5:].isna().all().all()  # t + h pasa del final del calendario


def test_ewma_con_retorno_absoluto_constante():
    close = panel(A=geometric(100, 0.01, 200))
    sigma = ewma_volatility(close, 0.94, min_periods=10)
    assert np.isnan(sigma["A"].iloc[5])
    assert sigma["A"].iloc[-1] == pytest.approx(0.01)


def test_ewma_sin_informacion_del_futuro():
    close = panel(A=geometric(100, 0.01, 100))
    changed = close.copy()
    changed.iloc[60:] *= 2
    pd.testing.assert_series_equal(
        ewma_volatility(close, 0.94, 10)["A"].iloc[:60], ewma_volatility(changed, 0.94, 10)["A"].iloc[:60]
    )


def test_final_de_la_muestra_sin_etiqueta():
    close = panel(A=[100.0] * 8)  # serie plana: no se toca ninguna barrera
    out = barrier(close)
    assert out["label"]["A"].iloc[: 8 - H].eq(0).all()
    assert out["label"]["A"].iloc[8 - H :].isna().all()  # horizonte más allá del final del calendario
    assert sign_labels(close, H)["A"].iloc[8 - H :].isna().all()


def test_final_de_la_muestra_con_barrera_tocada():
    close = panel(A=[100, 100, 100, 100, 100, 100, 103, 103])
    assert barrier(close)["label"]["A"].iloc[5] == 1  # toca la superior antes del final
