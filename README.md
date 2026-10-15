# UAX: Máster Universitario en Inteligencia Artificial

## TFM: Predicción de tendencias de mercado bajo ruido extremo

**Autor:** Alejandro Matos Caballero

Repositorio de código con los experimentos y contenidos generados (vía Quarto) para el TFM.

El repositorio se organiza de la siguiente forma:

- `artefacts`: Contenedor de artefactos generados y listos para compartir.
- `content`: Contiene toda la prosa del trabajo. Dentro hay un proyecto de `quarto` para gestionar y renderizar el contenido.
- `data`: Se almacenan datos utilizados en los experimentos o contenido.
  - `data/raw`: histórico diario de cada ticker válido del universo tal y como lo da el proveedor, con todo lo descargado (lo actualiza `experiments/00_universe.ipynb`; los notebooks solo usan las sesiones hasta la fecha de corte).
  - `data/processed`: *features* y etiquetas calculadas para los experimentos (aún vacía).
- `research`: Artículos de investigación (carpeta local, excluida del control de versiones vía `.gitignore`).
- `experiments`: Contiene todo el código, desde descarga de datos, entrenamiento de modelos, etc.
  - `experiments/config/settings.toml`: decisiones de diseño cerradas y comunes a todos los notebooks (frecuencia, proveedor, fecha de corte, reglas de validación, ventana de entrada y fuente del universo con los cambios de ticker).
  - `experiments/config/universe.json`: universo del S&P 500 (generado, no se edita a mano): los tickers válidos con sus ventanas de pertenencia al índice y, aparte, las empresas descartadas con el motivo.
  - `experiments/config/sample.json`: muestra validada (generada, no se edita a mano): los valores que pasan las reglas de calidad y, aparte, las series descartadas con el motivo.
  - `experiments/config/tuning.json`: resultado del ajuste (generado, no se edita a mano): hiperparámetros de la LSTM y de XGBoost y cobertura de la abstención, con las secciones de la configuración con que se obtuvieron.
  - `experiments/lib/`: código común a varios notebooks: carga del histórico (`market_data.py`), formato de figuras, números y tablas (`report.py`), periodos de estudio, universo de cada uno, división para el ajuste y purga (`periods.py`), variables objetivo por signo y por triple barrera (`labels.py`), variables de entrada (`features.py`), *backtest* de la regla de *trading* y métricas económicas (`backtest.py`) y modelos: LSTM, *SelectiveNet*, XGBoost, abstención y entrenamiento en paralelo, con cada resultado guardado para poder reanudar (`models.py`).
  - `experiments/results/`: entrenamientos guardados por los notebooks de modelos, una carpeta por notebook y configuración (generado, ignorado por git).
  - `experiments/tests/`: pruebas de `lib/` con series sintéticas (`uv run --env-file .env python -m pytest`; ver más abajo).
  - Notebooks, numerados por orden de ejecución: `00_universe.ipynb` (genera el universo desde la composición histórica del índice, descarga de Yahoo Finance una vez al día y actualiza `data/raw`), `01_data_validation.ipynb` (calidad de las series; escribe la muestra en `config/sample.json`), `02_eda.ipynb` (análisis exploratorio de esa muestra), `03_data_split.ipynb` (periodos de entrenamiento y prueba, división para el ajuste y purga) `04_labels.ipynb` (sensibilidad de las etiquetas de triple barrera a sus parámetros, elegidos con los datos de ajuste) y `05_tuning.ipynb` (hiperparámetros de la LSTM y de XGBoost y cobertura de la abstención; escribe `config/tuning.json`) y `06_pilot.ipynb` (todas las configuraciones de la LSTM en un periodo: coste del experimento y variación entre semillas; no escribe nada). Los dos tardan horas y se ejecutan en Google Colab (ver abajo); con `TRIAL = True` hacen una prueba rápida.

## Reproducción

El contenido se gestiona con [Quarto](https://quarto.org/) y usa un entorno virtual de Python.

```sh
# Crear/activar el entorno virtual en la raíz del repo (.venv)
python -m venv .venv
source .venv/bin/activate
# instalar dependencias del proyecto según corresponda

# Renderizar el contenido (usa el intérprete definido en content/_environment)
cd content
quarto render
```

### macOS: OpenMP de PyTorch y XGBoost

En macOS, XGBoost enlaza el OpenMP de Homebrew (`brew install libomp`) y PyTorch trae su propia copia. Si las dos se cargan en el mismo proceso, como en `experiments/lib/models.py`, la segunda en usarse termina en un fallo de segmentación. La solución es que XGBoost cargue la copia de PyTorch: se añade al fichero `.env` de la raíz (local, no se sube al repositorio) la ruta absoluta de `torch/lib` del entorno virtual, entre comillas porque contiene espacios:

```sh
echo "DYLD_LIBRARY_PATH=\"$PWD/.venv/lib/python3.13/site-packages/torch/lib\"" >> .env
```

La variable debe estar fijada al arrancar Python; cambiarla después no tiene efecto. Además, macOS la borra al pasar por `/bin/sh`, y los ejecutables del entorno virtual (`.venv/bin/pytest`, `.venv/bin/jupyter`…) arrancan con `/bin/sh` porque la ruta del repositorio tiene espacios. Por eso se lanza todo con el fichero y con `python -m`:

- Pruebas: `uv run --env-file .env python -m pytest`.
- Notebooks en VS Code: la extensión de Python carga el `.env` de la raíz al arrancar el *kernel* (ajuste `python.envFile`). Tras crear o cambiar el `.env`, hay que reiniciar el *kernel*.
- Otros lanzadores: `uv run --env-file .env python -m <módulo>` (por ejemplo, `python -m jupyter lab`).

Si la variable no está fijada, `models.py` no falla: limita OpenMP a un hilo, con el que las dos copias conviven, y avisa con un `UserWarning`. XGBoost tarda entonces unas cuatro veces más fuera de los entrenamientos en paralelo; la LSTM no lo nota, porque rinde más con un hilo.

### Google Colab: notebooks de modelos

Los notebooks que entrenan modelos (`05_tuning.ipynb` en adelante) se ejecutan en Google Colab, con GPU: se clona el repositorio, se instalan las dependencias y se lanzan desde `experiments/`. `models.py` usa el primer dispositivo disponible: GPU NVIDIA (CUDA), GPU de Apple (MPS) o CPU; `KERAS_TORCH_DEVICE` fija otro.

Cada entrenamiento se guarda en `experiments/results/` en cuanto termina, y al relanzar el notebook solo se entrena lo que falta. La carpeta cambia con la configuración; si cambias el código de los modelos, bórrala. Para reanudar tras un corte de sesión, `experiments/results/` tiene que estar en un disco que sobreviva a la sesión (por ejemplo, Google Drive).

El tiempo que mide el piloto es el de ese entorno, así que el experimento debe ejecutarse con la misma GPU. En GPU, el resultado de una semilla puede variar ligeramente entre ejecuciones.

## Licencia

Este trabajo está licenciado bajo [Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)](LICENSE).
