"""Modelos: la LSTM de Fischer y Krauss (2018), su versión con SelectiveNet (Geifman y El-Yaniv, 2019) y el modelo de
control (XGBoost, desde el GBT de Krauss et al., 2017). También la abstención posterior y el paso de la predicción a la
señal de trading.

Los tres modelos tienen la misma interfaz: `fit(x, y, x_val, y_val, w, w_val)` y `predict_proba(x)`, con las clases
ordenadas en `classes_` (como scikit-learn): {0, 1} con el signo y {−1, 0, +1} con la triple barrera. `w` son los pesos
de la pérdida ponderada (`loss_weights`); sin pesos, la entropía cruzada es la habitual.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import platform
import re
import sys
import time
import warnings
from datetime import datetime
from pathlib import Path


def _shared_openmp():
    """True si Python se lanzó con `DYLD_LIBRARY_PATH` apuntando a `torch/lib` (ver el README).

    En macOS, XGBoost enlaza el OpenMP de Homebrew y PyTorch trae el suyo: con las dos copias en el mismo proceso, la
    segunda en usarse termina en un fallo de segmentación. Con esa variable, XGBoost carga la copia de PyTorch y solo
    hay una. Debe fijarse antes de arrancar Python: cambiarla después no tiene efecto.
    """
    torch_lib = os.path.join(importlib.util.find_spec("torch").submodule_search_locations[0], "lib")
    paths = [p for p in os.environ.get("DYLD_LIBRARY_PATH", "").split(":") if p]
    return any(os.path.realpath(p) == os.path.realpath(torch_lib) for p in paths)


if sys.platform == "darwin" and not _shared_openmp():
    # Sin la variable, las dos copias conviven con un solo hilo de OpenMP: la LSTM no lo nota (rinde más con un hilo) y
    # XGBoost tarda unas cuatro veces más fuera de `fit_many`. Se fija antes de cargar cualquiera de las dos.
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    warnings.warn(
        "DYLD_LIBRARY_PATH no apunta a torch/lib: OpenMP con un solo hilo (XGBoost más lento). Ver el README.",
        stacklevel=2,
    )

# Keras sobre PyTorch: el motor y el dispositivo se fijan antes de importar keras. El dispositivo es, por decisión del
# autor, el primero disponible de: GPU NVIDIA (CUDA), GPU de Apple (MPS) y CPU. En GPU, el resultado de una semilla puede
# variar ligeramente entre ejecuciones. Con dropout recurrente, la LSTM recorre la ventana paso a paso y el coste es sobre
# todo el de lanzar operaciones pequeñas: en el Mac (M1), un lote de 256 tardaba unos 400 ms en MPS y 155 ms en CPU con un
# hilo. `KERAS_TORCH_DEVICE` permite fijar otro dispositivo (p. ej., `cpu`).
os.environ.setdefault("KERAS_BACKEND", "torch")
if "KERAS_TORCH_DEVICE" not in os.environ:
    import torch

    if torch.cuda.is_available():
        os.environ["KERAS_TORCH_DEVICE"] = "cuda"
    elif torch.backends.mps.is_available():
        os.environ["KERAS_TORCH_DEVICE"] = "mps"
    else:
        os.environ["KERAS_TORCH_DEVICE"] = "cpu"

import joblib
import keras
import numpy as np
from joblib import Parallel, delayed, parallel_config
from keras import layers, ops
from xgboost import XGBClassifier


def loss_weights(ret):
    """Pesos de la pérdida ponderada: valor absoluto del retorno de la etiqueta, normalizado a media 1 en el entrenamiento.

    Con media 1, la escala de la pérdida es la de la entropía cruzada sin pesos. Un retorno nulo pesa 0.
    """
    a = np.abs(np.asarray(ret, dtype=float))
    return a / a.mean()


class LSTMClassifier:
    """LSTM de Fischer y Krauss (2018): una capa LSTM y una salida densa softmax, con entropía cruzada y RMSprop.

    El dropout es el variacional de Gal y Ghahramani (2016), con la misma tasa en la entrada y en las conexiones
    recurrentes. Parada temprana: hasta `max_epochs` épocas, se para tras `patience` sin mejorar la pérdida de
    validación y se restauran los pesos de la mejor época. `x` tiene la forma (n, ventana, 1) de `features.lstm_inputs`.
    """

    def __init__(self, units=25, dropout=0.1, learning_rate=1e-3, batch_size=256, max_epochs=1000, patience=10,
                 seed=0, verbose=0):
        self.units, self.dropout, self.learning_rate = units, dropout, learning_rate
        self.batch_size, self.max_epochs, self.patience = batch_size, max_epochs, patience
        self.seed, self.verbose = seed, verbose

    def _representation(self, window):
        inputs = keras.Input((window, 1))
        return inputs, layers.LSTM(self.units, dropout=self.dropout, recurrent_dropout=self.dropout)(inputs)

    def _build(self, window, n_classes):
        inputs, z = self._representation(window)
        model = keras.Model(inputs, layers.Dense(n_classes, activation="softmax")(z))
        model.compile(optimizer=keras.optimizers.RMSprop(self.learning_rate), loss="sparse_categorical_crossentropy")
        return model

    def _targets(self, y, w):
        """Índices de clase (posiciones en `classes_`) y pesos, como los recibe `keras.Model.fit`."""
        return np.searchsorted(self.classes_, y), w

    def fit(self, x, y, x_val, y_val, w=None, w_val=None):
        keras.utils.set_random_seed(self.seed)
        self.classes_ = np.unique(y)
        self.model_ = self._build(x.shape[1], len(self.classes_))
        y_fit, w_fit = self._targets(y, w)
        y_v, w_v = self._targets(y_val, w_val)
        history = self.model_.fit(
            x,
            y_fit,
            sample_weight=w_fit,
            validation_data=(x_val, y_v) if w_v is None else (x_val, y_v, w_v),
            epochs=self.max_epochs,
            batch_size=self.batch_size,
            shuffle=True,
            callbacks=[keras.callbacks.EarlyStopping("val_loss", patience=self.patience, restore_best_weights=True)],
            verbose=self.verbose,
        )
        self.history_ = history.history
        return self

    def predict_proba(self, x):
        return self.model_.predict(x, batch_size=self.batch_size, verbose=0)


def _selectivenet_loss(n_classes, coverage, lam, alpha):
    """Pérdida de SelectiveNet: α·(r̂ + λ·max(0, c − φ̂)²) + (1 − α)·pérdida de la cabeza auxiliar.

    r̂ es el riesgo selectivo del lote, la entropía cruzada de f ponderada por g y dividida por la cobertura φ̂ = media(g).
    `y_true` lleva en sus columnas el índice de clase y el peso de cada observación, que multiplica ambas entropías.
    """

    def loss(y_true, y_pred):
        y, w = ops.cast(y_true[:, 0], "int32"), y_true[:, 1]
        f, g, h = y_pred[:, :n_classes], y_pred[:, n_classes], y_pred[:, n_classes + 1 :]
        phi = ops.mean(g)
        risk = ops.mean(w * keras.losses.sparse_categorical_crossentropy(y, f) * g) / phi
        selective = risk + lam * ops.square(ops.maximum(0.0, coverage - phi))
        auxiliary = ops.mean(w * keras.losses.sparse_categorical_crossentropy(y, h))
        return alpha * selective + (1 - alpha) * auxiliary

    return loss


class SelectiveLSTM(LSTMClassifier):
    """SelectiveNet sobre la misma LSTM: sobre su representación, la cabeza de clasificación f, la de selección g y la
    auxiliar h, entrenadas juntas con la cobertura objetivo `coverage` (Geifman y El-Yaniv, 2019).

    La cabeza de selección es la del artículo, escalada a la LSTM: densa con ReLU, normalización por lotes y una neurona
    sigmoide. La parada temprana usa la misma pérdida en validación.
    """

    def __init__(self, coverage, lam=32.0, alpha=0.5, **kwargs):
        super().__init__(**kwargs)
        self.coverage, self.lam, self.alpha = coverage, lam, alpha

    def _build(self, window, n_classes):
        inputs, z = self._representation(window)
        f = layers.Dense(n_classes, activation="softmax")(z)
        g = layers.Dense(self.units, activation="relu")(z)
        g = layers.Dense(1, activation="sigmoid")(layers.BatchNormalization()(g))
        h = layers.Dense(n_classes, activation="softmax")(z)
        model = keras.Model(inputs, layers.Concatenate()([f, g, h]))
        loss = _selectivenet_loss(n_classes, self.coverage, self.lam, self.alpha)
        model.compile(optimizer=keras.optimizers.RMSprop(self.learning_rate), loss=loss)
        return model

    def _targets(self, y, w):
        index = np.searchsorted(self.classes_, y)
        weight = np.ones(len(index)) if w is None else np.asarray(w, dtype=float)
        return np.column_stack([index, weight]).astype("float32"), None

    def predict_selective(self, x):
        """Probabilidades de la cabeza f y puntuación de selección g de cada observación."""
        out = self.model_.predict(x, batch_size=self.batch_size, verbose=0)
        k = len(self.classes_)
        return out[:, :k], out[:, k]

    def predict_proba(self, x):
        return self.predict_selective(x)[0]


class GBMClassifier:
    """Modelo de control: XGBoost sobre las rentabilidades acumuladas de `features.lag_features`.

    `colsample_bynode` es la fracción de entradas candidatas en cada división. No usa la validación: el número de
    árboles es fijo, como en Krauss et al. (2017).
    """

    def __init__(self, n_estimators=100, max_depth=3, learning_rate=0.1, colsample_bynode=0.5, seed=0, n_jobs=-1):
        self.n_estimators, self.max_depth, self.learning_rate = n_estimators, max_depth, learning_rate
        self.colsample_bynode, self.seed, self.n_jobs = colsample_bynode, seed, n_jobs

    def fit(self, x, y, x_val=None, y_val=None, w=None, w_val=None):
        self.classes_ = np.unique(y)
        self.model_ = XGBClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            learning_rate=self.learning_rate,
            colsample_bynode=self.colsample_bynode,
            tree_method="hist",
            random_state=self.seed,
            n_jobs=self.n_jobs,
        )
        self.model_.fit(x, np.searchsorted(self.classes_, y), sample_weight=w)
        return self

    def predict_proba(self, x):
        return self.model_.predict_proba(x)


def fit_predict(model, train, validation=None, predict=None):
    """Entrena `model` y devuelve sus predicciones sobre cada conjunto de `predict` ({nombre: x}).

    `train` y `validation` son ternas (x, y, w), con w None sin pesos; la validación es la de la parada temprana (XGBoost
    no la usa). Devuelve un diccionario con `classes`, `proba` ({nombre: probabilidades}), `selection` (la puntuación g
    de SelectiveNet, si el modelo la tiene), `history` (la de Keras, si la hay) y `seconds`. No devuelve el modelo, para
    poder ejecutarse en otro proceso (`fit_many`).
    """
    start = time.perf_counter()
    x_val, y_val, w_val = validation if validation is not None else (None, None, None)
    model.fit(train[0], train[1], x_val, y_val, w=train[2], w_val=w_val)
    out = {"classes": model.classes_, "proba": {}, "selection": {}, "history": getattr(model, "history_", None)}
    for name, x in (predict or {}).items():
        if hasattr(model, "predict_selective"):
            out["proba"][name], out["selection"][name] = model.predict_selective(x)
        else:
            out["proba"][name] = model.predict_proba(x)
    out["seconds"] = time.perf_counter() - start
    return out


def fit_many(jobs, n_jobs, verbose=0):
    """`fit_predict` de cada trabajo (model, train, validation, predict), en `n_jobs` procesos de un hilo cada uno.

    Devuelve los resultados en el orden de `jobs`. Varios modelos a la vez, con un hilo cada uno, rinden más que uno solo
    con varios hilos (ver el dispositivo al principio del módulo); también con XGBoost, cuyos modelos son pequeños.
    `verbose` es el de `joblib.Parallel` (10: una línea por trabajo terminado).
    """
    with parallel_config(backend="loky", inner_max_num_threads=1):
        return Parallel(n_jobs=n_jobs, verbose=verbose)(delayed(fit_predict)(*job) for job in jobs)


def run_id(config):
    """Identificador corto de una configuración (cualquier objeto JSON): nombra la carpeta de resultados de una ejecución,
    para que un cambio de configuración no reutilice resultados anteriores."""
    return hashlib.sha1(json.dumps(config, sort_keys=True, default=str).encode()).hexdigest()[:12]


def _cgroup_limit(name):
    """Primer valor numérico de un fichero del cgroup (Linux), o None si no existe o no hay límite (`max`)."""
    try:
        value = Path("/sys/fs/cgroup", name).read_text().split()[0]
        return None if value == "max" else int(value)
    except (OSError, ValueError, IndexError):
        return None


def machine_info(n_jobs, device):
    """Condiciones en que se miden los tiempos, para guardarlas con los entrenamientos (`maquina.json`).

    En un contenedor, el número de núcleos y la memoria que ve Python son los del servidor, no los asignados: los reales
    salen de los límites del cgroup (`vcpu`, `ram_gb`) y, sin ellos, del sistema. El coste por hora no se puede leer desde
    dentro del servidor: viene de la variable de entorno `COST_PER_HOUR` (en dólares), si se fija.
    """
    import keras
    import torch

    quota = None
    try:
        cpu_max = Path("/sys/fs/cgroup/cpu.max").read_text().split()
        quota = None if cpu_max[0] == "max" else int(cpu_max[0]) / int(cpu_max[1])
    except (OSError, ValueError, IndexError):
        pass
    ram = _cgroup_limit("memory.max")
    if ram is None:
        try:
            ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        except (ValueError, OSError, AttributeError):
            pass
    info = {
        "n_jobs": n_jobs,
        "device": device,
        "fecha": datetime.now().astimezone().isoformat(timespec="seconds"),
        "sistema": platform.platform(),
        "vcpu": round(quota, 1) if quota else os.cpu_count(),
        "nucleos_visibles": os.cpu_count(),
        "ram_gb": round(ram / 2**30, 1) if ram else None,
        "python": platform.python_version(),
        "torch": torch.__version__,
        "keras": keras.__version__,
        "coste_hora_usd": float(os.environ["COST_PER_HOUR"]) if os.environ.get("COST_PER_HOUR") else None,
    }
    if device == "cuda" and torch.cuda.is_available():
        gpu = torch.cuda.get_device_properties(0)
        info.update(gpu=gpu.name, gpu_memoria_gb=round(gpu.total_memory / 2**30, 1), cuda=torch.version.cuda)
    return info


def _fit_and_save(job, path):
    """`fit_predict` de un trabajo, guardado en `path` al terminar (primero en un temporal, para no dejarlo a medias)."""
    tmp = path.with_suffix(".tmp")
    joblib.dump(fit_predict(*job), tmp)
    os.replace(tmp, path)


def fit_cached(jobs, n_jobs, directory, verbose=0):
    """Como `fit_many`, con `jobs` como diccionario {nombre: trabajo} y cada resultado guardado en `directory` en cuanto
    termina. Los que ya están guardados se cargan sin entrenar: al relanzar una ejecución cortada (por ejemplo, en un
    servidor remoto), solo se entrena lo que falta.

    Devuelve un diccionario {nombre: resultado} en el orden de `jobs`. La carpeta debe cambiar con la configuración (ver
    `run_id`); si cambia el código de los modelos, hay que borrarla.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    paths = {name: directory / f"{re.sub(r'[^\w.-]+', '_', name)}.joblib" for name in jobs}
    if len(set(paths.values())) < len(paths):
        raise ValueError("dos trabajos con el mismo nombre de fichero")
    pending = [name for name in jobs if not paths[name].exists()]
    with parallel_config(backend="loky", inner_max_num_threads=1):
        Parallel(n_jobs=n_jobs, verbose=verbose)(delayed(_fit_and_save)(jobs[name], paths[name]) for name in pending)
    return {name: joblib.load(paths[name]) for name in jobs}


def confidence(proba):
    """Confianza de la abstención posterior: la máxima probabilidad softmax, sin calibrar."""
    return np.asarray(proba).max(axis=1)


def coverage_threshold(score, coverage):
    """Umbral θ_c: el cuantil 1 − c de la puntuación en validación (confianza o g de SelectiveNet).

    Con `score >= θ_c`, el modelo se pronuncia en una fracción c de la validación. Con c = 1 no hay abstención: el umbral
    es −∞, para aceptar también las observaciones nuevas con menos confianza que todas las de validación.
    """
    return -np.inf if coverage >= 1 else float(np.quantile(score, 1 - coverage))


def to_signals(proba, classes, accept=None):
    """Señal de trading de cada observación: la clase predicha (+1 largo, −1 corto, 0 fuera), y 0 si se abstiene.

    En la línea base binaria, la clase 1 («sube») es un largo y la 0, un corto (`binary_zero` en `[trading]`).
    `accept` es la máscara de observaciones en que el modelo se pronuncia (todas si es None).
    """
    classes = np.asarray(classes)
    predicted = classes[np.asarray(proba).argmax(axis=1)]
    signal = np.where(predicted == 1, 1, -1) if set(classes) == {0, 1} else predicted
    return np.where(accept, signal, 0) if accept is not None else signal
