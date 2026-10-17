"""Variables de entrada, como Fischer y Krauss (2018): solo retornos, con normalización global.

Las funciones reciben paneles anchos (sesiones × valores, NaN fuera del rango de cotización de cada valor).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def simple_returns(close):
    """Rentabilidades diarias simples, p_t/p_{t−1} − 1; NaN si falta la sesión o la anterior."""
    return close.pct_change(fill_method=None)


def lstm_inputs(returns, dates, window):
    """Secuencias de entrada de la LSTM: los últimos `window` retornos de cada valor, de t−window+1 a t.

    Solo para los pares (fecha, valor) con los `window` retornos presentes. Devuelve un array float32
    (n, window, 1) y un MultiIndex (fecha, ticker) para unirlo con las etiquetas.
    """
    values = returns.to_numpy(dtype=np.float32)
    positions = returns.index.get_indexer(pd.DatetimeIndex(dates))
    if (positions < 0).any():
        raise KeyError("Fechas fuera del índice de los retornos")
    blocks, keys = [], []
    for p in positions:
        if p + 1 < window:
            continue
        block = values[p - window + 1 : p + 1]
        ok = ~np.isnan(block).any(axis=0)
        blocks.append(block[:, ok].T)
        keys.extend((returns.index[p], s) for s in returns.columns[ok])
    x = np.concatenate(blocks)[..., None] if blocks else np.empty((0, window, 1), dtype=np.float32)
    return x, pd.MultiIndex.from_tuples(keys, names=["fecha", "ticker"])


def at(panel, keys):
    """Valores de un panel ancho en los pares (fecha, ticker) de `keys`, como array (para etiquetas, pesos o máscaras)."""
    rows = panel.index.get_indexer(keys.get_level_values(0))
    cols = panel.columns.get_indexer(keys.get_level_values(1))
    if (rows < 0).any() or (cols < 0).any():
        raise KeyError("Pares (fecha, ticker) fuera del panel")
    return panel.to_numpy()[rows, cols]


def to_panel(values, keys, like):
    """Panel ancho con la forma de `like`, con `values` en los pares de `keys` y NaN en el resto (lo contrario de `at`).

    Sirve para pasar las señales de cada observación al backtest.
    """
    panel = np.full(like.shape, np.nan)
    panel[like.index.get_indexer(keys.get_level_values(0)), like.columns.get_indexer(keys.get_level_values(1))] = values
    return pd.DataFrame(panel, index=like.index, columns=like.columns)


def lag_features(close, lags):
    """Rentabilidades acumuladas p_t/p_{t−m} − 1 para cada m de `lags` (Krauss et al., 2017), en formato largo.

    Devuelve un DataFrame con índice (fecha, ticker) y una columna por horizonte, solo con las filas completas.
    """
    wide = {f"r{m}": close / close.shift(m) - 1 for m in lags}
    long = pd.concat({name: df.stack() for name, df in wide.items()}, axis=1)
    long.index.names = ["fecha", "ticker"]
    return long.dropna()


def fit_scaler(values):
    """Normalización global: una media y una desviación típica de todas las entradas del entrenamiento."""
    return float(np.nanmean(values)), float(np.nanstd(values))


def scale(values, mean, std):
    """Aplica la normalización ajustada en el entrenamiento (también a la prueba)."""
    return (values - mean) / std
