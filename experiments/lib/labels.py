"""Variables objetivo: signo del retorno y triple barrera.

Todas las funciones reciben el panel ancho de cierres `close` (sesiones × valores, NaN fuera del rango de cotización
de cada valor) y devuelven paneles con la misma forma. Las posiciones son sesiones del calendario común.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def ewma_volatility(close, lam, min_periods=60):
    """σₜ: desviación típica con ponderación exponencial de los retornos logarítmicos hasta t incluido.

    Se conoce al cierre de t, así que puede fijar las barreras de la observación t sin información del futuro.
    """
    log_returns = np.log(close).diff()
    return np.sqrt((log_returns**2).ewm(alpha=1 - lam, min_periods=min_periods).mean())


def _forward_log_returns(close, h):
    """ln(p_{t+k}/p_t) para k = 1…h, como array (h, sesiones, valores); NaN donde falta p_t o p_{t+k}."""
    log_p = np.log(close.to_numpy(dtype=float))
    n = len(log_p)
    paths = np.full((h, *log_p.shape), np.nan)
    for k in range(1, h + 1):
        paths[k - 1, : n - k] = log_p[k:] - log_p[: n - k]
    return paths


def _beyond_sample(close, h):
    """Sesiones t cuyo horizonte t+h pasa del final del calendario: su futuro aún no se conoce."""
    return (np.arange(len(close)) + h >= len(close))[:, None]


def _last_valid(paths):
    """Última k con dato en (t, t+h]: hace de barrera vertical si el valor deja de cotizar o hay huecos.

    Devuelve el índice k − 1 (−1 si no hay ningún dato) y el retorno en esa sesión.
    """
    valid = ~np.isnan(paths)
    h = len(paths)
    last = np.where(valid.any(axis=0), h - 1 - np.argmax(valid[::-1], axis=0), -1)
    ret = np.take_along_axis(paths, np.maximum(last, 0)[None], axis=0)[0]
    return last, np.where(last >= 0, ret, np.nan)


def horizon_returns(close, h):
    """r_{t,h}: retorno logarítmico de t a t+h, el de la etiqueta del signo (y el de sus pesos en la pérdida ponderada).

    Si el valor deja de cotizar antes de t+h se usa su último cierre. NaN si no hay p_t o ningún cierre posterior, y en
    las últimas h sesiones del calendario, cuyo horizonte pasa del final de la muestra.
    """
    _, ret = _last_valid(_forward_log_returns(close, h))
    return pd.DataFrame(np.where(_beyond_sample(close, h), np.nan, ret), index=close.index, columns=close.columns)


def sign_labels(close, h):
    """Etiqueta por el signo del retorno a horizonte h: y = 1[r_{t,h} > 0]; un retorno nulo (empate) es la clase 0.

    NaN donde no hay retorno (`horizon_returns`).
    """
    ret = horizon_returns(close, h)
    return (ret > 0).astype(float).where(ret.notna())


def horizon_t1(close, h):
    """Sesión t + h de cada observación, con la forma de `close` (NaT si pasa del final del calendario).

    Es la sesión en que se resuelve la etiqueta del signo (antes, si el valor deja de cotizar): con ella se purga, como
    con el `t1` de `triple_barrier`.
    """
    end = pd.Series(close.index, index=close.index).shift(-h).to_numpy()
    return pd.DataFrame(np.repeat(end[:, None], close.shape[1], axis=1), index=close.index, columns=close.columns)


def triple_barrier(close, sigma, h, k_up, k_down):
    """Etiquetado por triple barrera (López de Prado, 2018) con tres clases.

    Barreras horizontales en ±k·σₜ·√h sobre el retorno logarítmico y barrera vertical a h sesiones. σₜ es la volatilidad
    diaria y σₜ·√h, la de la rentabilidad a h sesiones si los retornos diarios fueran independientes, así que un mismo k
    significa lo mismo con cualquier horizonte (López de Prado usa σₜ diaria con la barrera vertical a un día). La
    etiqueta es +1 o −1 según la barrera horizontal que se toca primero, y 0 si no se toca ninguna. Si el valor deja de cotizar antes de
    t+h (o hay huecos al final del recorrido), su último cierre hace de barrera vertical. En las últimas h sesiones del
    calendario solo hay etiqueta si se toca una barrera horizontal antes del final de la muestra.

    Devuelve un diccionario de paneles:
      - `label`: −1, 0 o +1 (NaN si falta p_t, σₜ o ningún cierre posterior);
      - `t1`: sesión τₜ en que se toca la primera barrera (o la vertical);
      - `ret`: retorno logarítmico de t a τₜ.
    """
    paths = _forward_log_returns(close, h)
    s = sigma.reindex_like(close).to_numpy(dtype=float) * np.sqrt(h)
    with np.errstate(invalid="ignore"):
        up, down = paths >= k_up * s, paths <= -k_down * s
    hit = up | down  # una sesión no puede tocar las dos: k_up·σ > 0 > −k_down·σ
    first = np.where(hit.any(axis=0), np.argmax(hit, axis=0), -1)
    last, last_ret = _last_valid(paths)

    touched = first >= 0
    k = np.where(touched, first, last)
    ret = np.where(touched, np.take_along_axis(paths, np.maximum(first, 0)[None], axis=0)[0], last_ret)
    label = np.where(touched, np.sign(ret), 0.0)
    missing = (last < 0) | np.isnan(s) | (_beyond_sample(close, h) & ~touched)
    label[missing], ret[missing], k[missing] = np.nan, np.nan, -1

    # τₜ como fecha: posición t + k + 1 en el calendario común (NaT si no hay etiqueta).
    pos = np.arange(len(close))[:, None] + k + 1
    t1 = np.where(k >= 0, close.index.to_numpy()[np.minimum(pos, len(close) - 1)], np.datetime64("NaT", "ns"))

    return {
        name: pd.DataFrame(values, index=close.index, columns=close.columns)
        for name, values in [("label", label), ("t1", t1), ("ret", ret)]
    }
