"""Datos de un periodo del experimento completo, comunes a la LSTM y al modelo de control (XGBoost).

`period_data` hace para cualquier periodo lo mismo que 06_pilot.ipynb para el primero y añade la prueba. Los dos
modelos lo usan, así que entrenan, se validan y se prueban con las mismas observaciones: los miembros en el corte que
cotizan y tienen los `window` retornos de entrada.
"""

from __future__ import annotations

from lib.features import at, fit_scaler, lag_features, lstm_inputs, scale, simple_returns
from lib.labels import ewma_volatility, horizon_returns, horizon_t1, sign_labels, triple_barrier
from lib.models import loss_weights
from lib.periods import members_at, observation_mask, purge, validation_split


def period_data(close, tickers, train_window, test_window, *, inputs, window, validation_share, ewma_lambda,
                sign_horizon, horizon, multiplier, lags=None):
    """Entradas, etiquetas y pesos de un periodo.

    - `close`: cierres de toda la muestra (sesiones × valores); `tickers`, el universo (`universe.json`).
    - `train_window`, `test_window`: ventanas del periodo (`periods.train_windows` y `periods.test_windows`).
    - `inputs`: «lstm» (los últimos `window` retornos, con la normalización global ajustada con el entrenamiento) o
      «lags» (las rentabilidades acumuladas a los horizontes de `lags`, sin normalizar).

    El universo son los miembros en el corte con datos hasta él. Las etiquetas (el signo a `sign_horizon` sesiones y la
    triple barrera a `horizon` sesiones y ±`multiplier`·σₜ·√`horizon`) se calculan con los precios hasta el corte, y σₜ
    con el histórico hasta el corte. El entrenamiento se divide en el del modelo y su validación interna (la última
    fracción `validation_share`), cada parte purgada en su final. La prueba son los miembros en el corte en las sesiones
    de `test_window`, mientras cotizan, sin etiquetas: se evalúan después.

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

    dates = sessions[sessions.get_loc(train_start) : sessions.get_loc(test_window[2]) + 1]
    x_all, keys = lstm_inputs(simple_returns(panel), dates, window)
    if inputs == "lstm":
        mean, std = fit_scaler(x_all[at(observation_mask(panel, tickers, [train_window]), keys)])
        x_all = scale(x_all, mean, std)
    elif inputs == "lags":
        x_all = lag_features(panel, lags).reindex(keys).to_numpy()
    else:
        raise ValueError(f"entradas desconocidas: {inputs}")

    def part(w, lab):
        """Observaciones de la ventana con etiqueta, purgadas en su final: la etiqueta se resuelve dentro de la ventana."""
        mask = observation_mask(train_close, tickers, [w]) & has.loc[:cut] & lab["label"].notna()
        return purge(mask, lab["t1"], w[2]).reindex(panel.index, fill_value=False)

    def dataset(mask, lab):
        sel = at(mask, keys)
        k = keys[sel]
        return {"keys": k, "x": x_all[sel], "y": at(lab["label"].reindex(panel.index), k).astype(int),
                "w": loss_weights(at(lab["ret"].reindex(panel.index), k))}

    parts = {
        name: {"entrenamiento": dataset(part(fit_w, lab), lab), "validación interna": dataset(part(inner_w, lab), lab)}
        for name, lab in labels.items()
    }
    predict, predict_keys = {}, {}
    for name, w in [("validación interna", inner_w), ("prueba", test_window)]:
        sel = at(observation_mask(panel, tickers, [w]) & has, keys)
        predict[name], predict_keys[name] = x_all[sel], keys[sel]
    return {"parts": parts, "predict": predict, "keys": predict_keys, "values": panel.shape[1]}
