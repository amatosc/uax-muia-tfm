"""Periodos de estudio de entrenamiento y prueba, universo de cada uno (como Fischer y Krauss, 2018) y división para el
ajuste de hiperparámetros.

Una ventana de observaciones es una terna (corte, inicio, fin): los miembros del índice en la fecha de corte, en las
sesiones de inicio a fin (ambas incluidas).
"""

from __future__ import annotations

import pandas as pd


def study_periods(sessions, start, train_sessions, test_sessions, step_sessions):
    """Periodos sobre el calendario de sesiones: inicio del entrenamiento, corte e inicio y fin de la prueba.

    El primer corte es la primera sesión desde `start`; cada periodo avanza `step_sessions`. El entrenamiento son las
    `train_sessions` sesiones que acaban en el corte y la prueba, las `test_sessions` siguientes (recortadas al final
    del calendario).
    """
    first_cut = sessions.searchsorted(pd.Timestamp(start))
    periods = pd.DataFrame(
        [
            {
                "inicio_entrenamiento": sessions[cut - train_sessions + 1],
                "corte": sessions[cut],
                "inicio_prueba": sessions[cut + 1],
                "fin_prueba": sessions[min(cut + test_sessions, len(sessions) - 1)],
                "sesiones_prueba": min(test_sessions, len(sessions) - 1 - cut),
            }
            for cut in range(first_cut, len(sessions) - 1, step_sessions)
        ]
    )
    periods.index = pd.RangeIndex(1, len(periods) + 1, name="periodo")
    return periods


def members_at(tickers, date):
    """Tickers con una ventana de pertenencia al índice que contiene `date` (`tickers` como en `universe.json`)."""
    date = pd.Timestamp(date)
    return [
        s
        for s, windows in tickers.items()
        if any(pd.Timestamp(w["start"]) <= date and (w["end"] is None or date < pd.Timestamp(w["end"])) for w in windows)
    ]


def train_windows(periods):
    """Ventanas de entrenamiento de cada periodo."""
    return list(zip(periods["corte"], periods["inicio_entrenamiento"], periods["corte"]))


def test_windows(periods):
    """Ventanas de prueba de cada periodo: los miembros en el corte, en las sesiones posteriores."""
    return list(zip(periods["corte"], periods["inicio_prueba"], periods["fin_prueba"]))


def tuning_windows(sessions, periods, period, train_sessions, validation_sessions):
    """División del entrenamiento de un periodo para ajustar hiperparámetros: las primeras `train_sessions` sesiones para
    entrenar y las `validation_sessions` siguientes, que acaban en el corte, para validar. Universo: los miembros en ese
    corte, el mismo del periodo.

    Devuelve las ventanas de entrenamiento y de validación.
    """
    p = periods.loc[period]
    start, cut = sessions.get_loc(p["inicio_entrenamiento"]), sessions.get_loc(p["corte"])
    if train_sessions + validation_sessions != cut - start + 1:
        raise ValueError(
            f"{train_sessions} + {validation_sessions} sesiones no cubren las {cut - start + 1} del entrenamiento del periodo {period}"
        )
    split = start + train_sessions
    return (p["corte"], sessions[start], sessions[split - 1]), (p["corte"], sessions[split], sessions[cut])


def validation_split(sessions, window, share):
    """Divide una ventana de entrenamiento en dos, en orden cronológico: la última fracción `share` de sus sesiones es la
    validación interna (parada temprana y umbral de abstención) y el resto, el entrenamiento del modelo.

    Devuelve las dos ventanas, con el mismo corte (el mismo universo).
    """
    cut, start, end = window
    first, last = sessions.get_loc(start), sessions.get_loc(end)
    split = last + 1 - round(share * (last - first + 1))
    return (cut, sessions[first], sessions[split - 1]), (cut, sessions[split], sessions[last])


def observation_mask(close, tickers, windows):
    """Panel booleano con la forma de `close`: True en las observaciones (sesión, valor) de alguna de las ventanas."""
    mask = pd.DataFrame(False, index=close.index, columns=close.columns)
    for cut, start, end in windows:
        members = [s for s in members_at(tickers, cut) if s in mask.columns]
        mask.loc[start:end, members] = True
    return mask


def purge(mask, t1, cut):
    """Purga (López de Prado, 2018): quita de `mask` las observaciones cuya etiqueta se resuelve después de `cut`.

    `t1` es el panel de sesiones en que se resuelve cada etiqueta (como el de `labels.triple_barrier`). Una observación de
    entrenamiento con t1 posterior al corte usaría precios del periodo de prueba; sin t1 (sin etiqueta) también se quita.
    """
    return mask & (t1.reindex_like(mask) <= pd.Timestamp(cut))
