"""Pruebas de lib/models.py con datos sintéticos pequeños."""

import numpy as np
import pytest

from lib.models import (
    GBMClassifier,
    LSTMClassifier,
    SelectiveLSTM,
    confidence,
    coverage_threshold,
    fit_cached,
    fit_many,
    loss_weights,
    machine_info,
    to_signals,
)

WINDOW = 8
FAST = dict(units=8, dropout=0.0, learning_rate=1e-2, batch_size=64, max_epochs=30, patience=5)


def sequences(n, seed):
    """Secuencias (n, WINDOW, 1) cuyo último valor decide la clase."""
    return np.random.default_rng(seed).normal(size=(n, WINDOW, 1)).astype("float32")


def sign_of_last(x):
    return (x[:, -1, 0] > 0).astype(int)


def three_classes(x):
    last = x[:, -1, 0]
    return np.where(last > 0.5, 1, np.where(last < -0.5, -1, 0))


def test_pesos_con_media_uno():
    w = loss_weights([-0.02, 0.01, 0.03, 0.0])
    assert w.mean() == pytest.approx(1)
    assert w == pytest.approx([4 / 3, 2 / 3, 2, 0])


def test_lstm_aprende_una_regla_binaria():
    x, x_val, x_test = sequences(600, 0), sequences(200, 1), sequences(200, 2)
    model = LSTMClassifier(**FAST).fit(x, sign_of_last(x), x_val, sign_of_last(x_val))
    proba = model.predict_proba(x_test)
    assert list(model.classes_) == [0, 1]
    assert proba.shape == (200, 2)
    assert (proba.argmax(axis=1) == sign_of_last(x_test)).mean() > 0.9


def test_lstm_con_tres_clases():
    x, x_val = sequences(600, 0), sequences(200, 1)
    model = LSTMClassifier(**FAST).fit(x, three_classes(x), x_val, three_classes(x_val))
    proba = model.predict_proba(x_val)
    assert list(model.classes_) == [-1, 0, 1]
    assert proba.shape == (200, 3)
    assert proba.sum(axis=1) == pytest.approx(1, abs=1e-5)


def test_parada_temprana_restaura_la_mejor_epoca():
    x, x_val = sequences(600, 0), sequences(200, 1)
    y, y_val = sign_of_last(x), sign_of_last(x_val)
    model = LSTMClassifier(**FAST).fit(x, y, x_val, y_val)
    restored = model.model_.evaluate(x_val, y_val, batch_size=64, verbose=0)
    assert restored == pytest.approx(min(model.history_["val_loss"]), rel=1e-4)


def test_observaciones_con_peso_nulo_no_cuentan():
    x, x_val = sequences(600, 0), sequences(200, 1)
    y, y_val = sign_of_last(x), sign_of_last(x_val)
    w = np.where(np.arange(600) % 3 == 0, 0.0, 1.5)
    flipped = np.where(w == 0, 1 - y, y)  # cambiar la etiqueta de las de peso 0 no cambia el modelo
    a = LSTMClassifier(**FAST).fit(x, y, x_val, y_val, w=w).predict_proba(x_val)
    b = LSTMClassifier(**FAST).fit(x, flipped, x_val, y_val, w=w).predict_proba(x_val)
    np.testing.assert_allclose(a, b, atol=1e-6)


def test_selectivenet():
    x, x_val = sequences(600, 0), sequences(200, 1)
    y, y_val = three_classes(x), three_classes(x_val)
    model = SelectiveLSTM(coverage=0.5, **FAST).fit(x, y, x_val, y_val, w=loss_weights(x[:, -1, 0]))
    proba, g = model.predict_selective(x_val)
    assert proba.shape == (200, 3)
    assert proba.sum(axis=1) == pytest.approx(1, abs=1e-5)
    assert g.shape == (200,)
    assert ((g >= 0) & (g <= 1)).all()
    np.testing.assert_array_equal(model.predict_proba(x_val), proba)


def test_gbm_aprende_y_usa_los_pesos():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(1000, 31))
    y = np.where(x[:, 0] > 0.5, 1, np.where(x[:, 0] < -0.5, -1, 0))
    model = GBMClassifier().fit(x, y)
    proba = model.predict_proba(x)
    assert list(model.classes_) == [-1, 0, 1]
    assert proba.shape == (1000, 3)
    assert (model.classes_[proba.argmax(axis=1)] == y).mean() > 0.9

    noise = rng.integers(0, 2, size=1000)  # etiquetas sin relación con x
    plain = GBMClassifier().fit(x, noise).predict_proba(x)[:, 1].mean()
    weighted = GBMClassifier().fit(x, noise, w=np.where(noise == 1, 5.0, 1.0)).predict_proba(x)[:, 1].mean()
    assert weighted > plain + 0.2


def test_umbral_por_cobertura():
    score = np.random.default_rng(0).permutation(np.linspace(0, 1, 1001))
    assert (score >= coverage_threshold(score, 0.3)).mean() == pytest.approx(0.3, abs=0.002)
    assert (score >= coverage_threshold(score, 1.0)).all()
    assert coverage_threshold(score, 1.0) == -np.inf  # sin abstención, también fuera de la validación
    assert confidence([[0.2, 0.8], [0.6, 0.4]]) == pytest.approx([0.8, 0.6])


def test_senales():
    binary = [[0.8, 0.2], [0.3, 0.7]]
    assert list(to_signals(binary, [0, 1])) == [-1, 1]  # «no sube» abre un corto
    ternary = [[0.6, 0.3, 0.1], [0.1, 0.8, 0.1], [0.1, 0.2, 0.7]]
    assert list(to_signals(ternary, [-1, 0, 1])) == [-1, 0, 1]
    assert list(to_signals(ternary, [-1, 0, 1], accept=[False, True, True])) == [0, 0, 1]


def test_entrenamiento_en_paralelo():
    x, x_val = sequences(300, 0), sequences(100, 1)
    y, y_val = sign_of_last(x), sign_of_last(x_val)
    lags, lags_val = x[:, :, 0], x_val[:, :, 0]  # XGBoost con la ventana como entradas
    jobs = [
        (LSTMClassifier(**FAST), (x, y, None), (x_val, y_val, None), {"val": x_val}),
        (SelectiveLSTM(coverage=0.5, **FAST), (x, y, None), (x_val, y_val, None), {"val": x_val}),
        (GBMClassifier(n_jobs=1), (lags, y, None), None, {"val": lags_val, "train": lags}),
    ]
    lstm, selective, gbm = fit_many(jobs, n_jobs=2)  # en el orden de los trabajos
    assert lstm["proba"]["val"].shape == (100, 2) and lstm["history"]["val_loss"]
    assert selective["selection"]["val"].shape == (100,)
    assert set(gbm["proba"]) == {"val", "train"} and gbm["history"] is None and not gbm["selection"]
    assert list(gbm["classes"]) == [0, 1] and gbm["seconds"] > 0


class NoFit(GBMClassifier):
    """Modelo que falla si se entrena: comprueba que un resultado guardado no se vuelve a entrenar."""

    def fit(self, *args, **kwargs):
        raise AssertionError("no debería entrenarse")


def test_entrenamiento_guardado_se_reanuda(tmp_path):
    x = sequences(200, 0)[:, :, 0]
    y = sign_of_last(x[:, :, None])
    first = fit_cached({"gbm 0": (GBMClassifier(n_jobs=1, seed=0), (x, y, None), None, {"x": x})}, 1, tmp_path)
    assert [p.name for p in tmp_path.iterdir()] == ["gbm_0.joblib"]
    jobs = {"gbm 0": (NoFit(n_jobs=1), (x, y, None), None, {"x": x}), "gbm 1": (GBMClassifier(n_jobs=1, seed=1), (x, y, None), None, {"x": x})}
    again = fit_cached(jobs, 1, tmp_path)
    assert list(again) == ["gbm 0", "gbm 1"]
    assert again["gbm 0"]["proba"]["x"] == pytest.approx(first["gbm 0"]["proba"]["x"])  # cargado, no entrenado


def test_machine_info_se_guarda_como_json(monkeypatch):
    import json

    monkeypatch.setenv("COST_PER_HOUR", "0.72")
    info = machine_info(4, "cpu")
    assert info["n_jobs"] == 4 and info["device"] == "cpu" and info["coste_hora_usd"] == 0.72
    assert info["vcpu"] >= 1 and info["ram_gb"] > 0
    assert json.loads(json.dumps(info)) == info

    monkeypatch.delenv("COST_PER_HOUR")
    assert machine_info(4, "cpu")["coste_hora_usd"] is None
