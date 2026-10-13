"""Backtest de la regla de trading y métricas económicas.

Cartera como Fischer y Krauss (2018), operando según la clase predicha: al cierre de cada sesión t, cada valor del
universo del periodo con cotización recibe 1/Nₜ del capital, largo con +1, corto con −1 y fuera del mercado con 0 o
abstención. La posición dura una sesión (de t a t+1) y se reequilibra a diario; el capital fuera del mercado no rinde
nada. Cada cambio de posición paga el coste por lado: abrir o cerrar, un lado; pasar de largo a corto, dos.

Las funciones reciben paneles anchos (sesiones × valores), como `lib/labels.py`.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def backtest(signals, close, universe, cost_per_side):
    """Serie diaria de la estrategia.

    - `signals`: señal de cada valor al cierre de t (−1, 0 o +1; NaN cuenta como 0).
    - `close`: cierres, para el retorno de t a t+1.
    - `universe`: panel booleano con las observaciones que se pueden operar (como `periods.observation_mask`). Una señal
      fuera de él, o en una sesión sin cotización, cuenta como 0.
    - `cost_per_side`: coste de cada transacción, en fracción (0,005 = 50 pb).

    Si un valor deja de cotizar, su retorno tras el último cierre es 0 y la posición se cierra (con su coste) en la sesión
    siguiente. Las posiciones abiertas en la última sesión no pagan el cierre.

    Devuelve un DataFrame indexado por la sesión en que se obtiene el retorno (t+1), con la rentabilidad `bruta`, el
    `coste` y la `neta` (fracciones del capital), la `rotación` (lados operados en t, en fracción del capital) y la
    `exposición` (capital invertido de t a t+1).
    """
    tradable = universe.reindex_like(close).fillna(False).astype(bool) & close.notna()
    s = signals.reindex_like(close).where(tradable, 0.0).fillna(0.0)
    if not s.isin([-1.0, 0.0, 1.0]).all().all():
        raise ValueError("las señales deben ser −1, 0 o +1")

    n = tradable.sum(axis=1).replace(0, np.nan)
    weights = s.div(n, axis=0).fillna(0.0)
    next_return = (close.shift(-1) / close - 1).fillna(0.0)
    sides = (s - s.shift(fill_value=0.0)).abs().div(n, axis=0).fillna(0.0)

    daily = pd.DataFrame(
        {
            "bruta": (weights * next_return).sum(axis=1),
            "coste": cost_per_side * sides.sum(axis=1),
            "rotación": sides.sum(axis=1),
            "exposición": weights.abs().sum(axis=1),
        }
    )
    daily.insert(2, "neta", daily["bruta"] - daily["coste"])
    # La fila de t recoge el retorno de t a t+1: se indexa por t+1 y la última sesión, sin retorno posterior, sale.
    return daily.iloc[:-1].set_axis(close.index[1:])


def performance(daily, periods_per_year=252):
    """Métricas económicas de la serie diaria de `backtest`, con los nombres de `[metrics]` en `settings.toml`.

    - `annual_return`: rentabilidad neta anualizada (compuesta).
    - `sharpe`: ratio de Sharpe anualizado de la rentabilidad neta, sin tipo sin riesgo (el capital fuera del mercado
      rinde 0); NaN si la rentabilidad no varía.
    - `max_drawdown`: máxima caída del capital desde un máximo anterior (con el capital inicial como primer máximo).
    - `turnover`: rotación media diaria.
    """
    net = daily["neta"]
    wealth = (1 + net).cumprod()
    std = net.std(ddof=1)
    return {
        "annual_return": wealth.iloc[-1] ** (periods_per_year / len(net)) - 1,
        "sharpe": np.sqrt(periods_per_year) * net.mean() / std if std > 0 else np.nan,
        "max_drawdown": (1 - wealth / wealth.cummax().clip(lower=1)).max(),
        "turnover": daily["rotación"].mean(),
    }
