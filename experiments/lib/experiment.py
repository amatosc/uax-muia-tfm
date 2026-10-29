"""Datos de un periodo del experimento completo, comunes a la LSTM y al modelo de control (XGBoost), y etiquetas con que
se evalúan sus predicciones.

`period_data` hace para cualquier periodo lo mismo que 06_pilot.ipynb para el primero y añade la prueba. Los dos
modelos lo usan, así que entrenan, se validan y se prueban con las mismas observaciones: los miembros en el corte que
cotizan y tienen los `window` retornos de entrada. `period_labels` da sus etiquetas y partes sin construir las entradas,
y las etiquetas de la prueba, para evaluar (08_evaluation.ipynb).
"""

from __future__ import annotations

from lib.features import at, fit_scaler, lag_features, lstm_inputs, scale, simple_returns
from lib.labels import ewma_volatility, horizon_returns, horizon_t1, sign_labels, triple_barrier
from lib.models import loss_weights
from lib.periods import members_at, observation_mask, purge, validation_split


def period_labels(close, tickers, train_window, test_window, *, window, validation_share, ewma_lambda, sign_horizon,
                  horizon, multiplier):
    """Panel, etiquetas y partes de un periodo, sin las entradas de los modelos.

    Los argumentos son los de `period_data`. El universo son los miembros en el corte con datos hasta él. Las etiquetas
    del entrenamiento (el signo a `sign_horizon` sesiones y la triple barrera a `horizon` sesiones y
    ±`multiplier`·σₜ·√`horizon`) se calculan con los precios hasta el corte, y σₜ con el histórico hasta el corte. Las de
    la prueba, con los precios posteriores, que solo se usan para evaluar: sin etiqueta en las sesiones cuyo horizonte
    pasa del final de la muestra.

    Devuelve un diccionario con:
      - `panel`: cierres del universo, desde `window` sesiones antes del entrenamiento hasta el final de la prueba;
      - `labels`: {etiqueta: {"label", "t1", "ret"}}, paneles hasta el corte, con etiqueta «signo» o «triple barrera»;
      - `parts`: {etiqueta: {parte: máscara}}, con parte «entrenamiento» o «validación interna»: observaciones con
        etiqueta, purgadas en el final de la parte, como paneles con la forma de `panel`;
      - `windows`: {parte: ventana}, con las dos partes y «prueba»;
      - `test_labels`: paneles con la forma de `panel`, etiquetas con los precios posteriores al corte: «signo», «triple
        barrera» y «retorno», el retorno logarítmico a `sign_horizon` sesiones (el que define el signo).
    """
    sessions = close.index
    cut, train_start, _ = train_window
    fit_w, inner_w = validation_split(sessions, train_window, validation_share)

    # Panel del periodo: desde `window` sesiones antes del entrenamiento, la historia de las primeras entradas, hasta el
    # final de la prueba. Las etiquetas solo ven el panel hasta el corte.
    members = [s for s in members_at(tickers, cut) if s in close.columns]
    first = sessions[sessions.get_loc(train_start) - window]
    panel = close.loc[first : test_window[2], members]
    panel = panel.loc[:, panel.loc[:cut].notna().any()]
    train_close = panel.loc[:cut]
    sigma = ewma_volatility(close.loc[:cut, panel.columns], ewma_lambda).loc[first:]
    labels = {
        "signo": {
            "label": sign_labels(train_close, sign_horizon),
            "t1": horizon_t1(train_close, sign_horizon),
            "ret": horizon_returns(train_close, sign_horizon),
        },
        "triple barrera": triple_barrier(train_close, sigma, horizon, multiplier, multiplier),
    }
    has = panel.notna()

    def part(w, lab):
        """Observaciones de la ventana con etiqueta, purgadas en su final: la etiqueta se resuelve dentro de la ventana."""
        mask = observation_mask(train_close, tickers, [w]) & has.loc[:cut] & lab["label"].notna()
        return purge(mask, lab["t1"], w[2]).reindex(panel.index, fill_value=False)

    parts = {name: {"entrenamiento": part(fit_w, lab), "validación interna": part(inner_w, lab)} for name, lab in labels.items()}

    # Etiquetas de la prueba: precios hasta el horizonte más largo tras el final de la prueba (σₜ solo usa el pasado).
    end = sessions[min(sessions.get_loc(test_window[2]) + max(sign_horizon, horizon), len(sessions) - 1)]
    later = close.loc[first:end, panel.columns]
    later_sigma = ewma_volatility(close.loc[:end, panel.columns], ewma_lambda).loc[first:]
    test_labels = {
        "signo": sign_labels(later, sign_horizon),
        "triple barrera": triple_barrier(later, later_sigma, horizon, multiplier, multiplier)["label"],
        "retorno": horizon_returns(later, sign_horizon),
    }
    return {
        "panel": panel,
        "labels": labels,
        "parts": parts,
        "windows": {"entrenamiento": fit_w, "validación interna": inner_w, "prueba": test_window},
        "test_labels": {name: lab.reindex(panel.index) for name, lab in test_labels.items()},
    }


def period_data(close, tickers, train_window, test_window, *, inputs, window, validation_share, ewma_lambda,
                sign_horizon, horizon, multiplier, lags=None):
    """Entradas, etiquetas y pesos de un periodo.

    - `close`: cierres de toda la muestra (sesiones × valores); `tickers`, el universo (`universe.json`).
    - `train_window`, `test_window`: ventanas del periodo (`periods.train_windows` y `periods.test_windows`).
    - `inputs`: «lstm» (los últimos `window` retornos, con la normalización global ajustada con el entrenamiento) o
      «lags» (las rentabilidades acumuladas a los horizontes de `lags`, sin normalizar).

    El universo, las etiquetas y las partes son los de `period_labels`. El entrenamiento se divide en el del modelo y
    su validación interna (la última fracción `validation_share`), cada parte purgada en su final. La prueba son los
    miembros en el corte en las sesiones de `test_window`, mientras cotizan, sin etiquetas: se evalúan después.

    Devuelve un diccionario con:
      - `parts`: {etiqueta: {parte: {"keys", "x", "y", "w"}}}, con etiqueta «signo» o «triple barrera», parte
        «entrenamiento» o «validación interna» y `w` los pesos de la pérdida ponderada (normalizados a media 1 en la
        parte), que se pasan o no según la configuración;
      - `predict`: {"validación interna", "prueba"}: entradas de todas las observaciones de cada conjunto, también las
        de la validación interna sin etiqueta (el backtest solo necesita la señal);
      - `keys`: los pares (fecha, ticker) de cada conjunto de `predict`, en el mismo orden;
      - `values`: número de valores del periodo.
    """
    sessions = close.index
    pl = period_labels(close, tickers, train_window, test_window, window=window, validation_share=validation_share,
                       ewma_lambda=ewma_lambda, sign_horizon=sign_horizon, horizon=horizon, multiplier=multiplier)
    panel, labels = pl["panel"], pl["labels"]
    has = panel.notna()

    dates = sessions[sessions.get_loc(train_window[1]) : sessions.get_loc(test_window[2]) + 1]
    x_all, keys = lstm_inputs(simple_returns(panel), dates, window)
    if inputs == "lstm":
        mean, std = fit_scaler(x_all[at(observation_mask(panel, tickers, [train_window]), keys)])
        x_all = scale(x_all, mean, std)
    elif inputs == "lags":
        x_all = lag_features(panel, lags).reindex(keys).to_numpy()
    else:
        raise ValueError(f"entradas desconocidas: {inputs}")

    def dataset(mask, lab):
        sel = at(mask, keys)
        k = keys[sel]
        return {"keys": k, "x": x_all[sel], "y": at(lab["label"].reindex(panel.index), k).astype(int),
                "w": loss_weights(at(lab["ret"].reindex(panel.index), k))}

    parts = {name: {p: dataset(mask, labels[name]) for p, mask in masks.items()} for name, masks in pl["parts"].items()}
    predict, predict_keys = {}, {}
    for name in ("validación interna", "prueba"):
        sel = at(observation_mask(panel, tickers, [pl["windows"][name]]) & has, keys)
        predict[name], predict_keys[name] = x_all[sel], keys[sel]
    return {"parts": parts, "predict": predict, "keys": predict_keys, "values": panel.shape[1]}
