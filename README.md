# UAX: Máster Universitario en Inteligencia Artificial

## TFM: Predicción de tendencias de mercado bajo ruido extremo

**Autor:** Alejandro Matos Caballero

Repositorio de código con los experimentos y contenidos generados (vía Quarto) para el TFM.

El repositorio se organiza de la siguiente forma:

- `artefacts`: Contenedor de artefactos generados y listos para compartir.
- `content`: Contiene toda la prosa del trabajo. Dentro hay un proyecto de `quarto` para gestionar y renderizar el contenido.
- `data`: Se almacenan datos utilizados en los experimentos o contenido.
  - `data/raw`: histórico diario de cada ticker válido del universo tal y como lo da el proveedor, con todo lo descargado (lo actualiza `experiments/00_universe.ipynb`; los notebooks solo usan las sesiones hasta la fecha final de la muestra).
  - `data/index`: histórico diario del S&P 500 (^GSPC), con el que se clasifican las sesiones de prueba en regímenes de mercado (lo actualiza `experiments/00_universe.ipynb`).
  - `data/processed`: *features* y etiquetas calculadas para los experimentos (aún vacía).
- `research`: Artículos de investigación (carpeta local, excluida del control de versiones vía `.gitignore`).
- `experiments`: Contiene todo el código, desde descarga de datos, entrenamiento de modelos, etc.
  - `experiments/config/settings.toml`: decisiones de diseño cerradas y comunes a todos los notebooks (frecuencia, proveedor, fecha final de la muestra, reglas de validación, ventana de entrada y fuente del universo con los cambios de ticker).
  - `experiments/config/universe.json`: universo del S&P 500 (generado, no se edita a mano): los tickers válidos con sus ventanas de pertenencia al índice y, aparte, las empresas descartadas con el motivo.
  - `experiments/config/sample.json`: muestra validada (generada, no se edita a mano): los valores que pasan las reglas de calidad y, aparte, las series descartadas con el motivo.
  - `experiments/config/tuning.json`: resultado del ajuste (generado, no se edita a mano): hiperparámetros de la LSTM y de XGBoost y cobertura de la abstención, con las secciones de la configuración con que se obtuvieron.
  - `experiments/lib/`: código común a varios notebooks: carga del histórico (`market_data.py`), formato de figuras, números y tablas (`report.py`), periodos de estudio, universo de cada uno, división para el ajuste, purga y regímenes de mercado (`periods.py`), variables objetivo por signo y por triple barrera (`labels.py`), variables de entrada (`features.py`), *backtest* de la regla de *trading* y métricas económicas (`backtest.py`) y modelos: LSTM, *SelectiveNet*, XGBoost, abstención y entrenamiento en paralelo, con cada resultado guardado para poder reanudar (`models.py`).
  - `experiments/results/`: entrenamientos guardados por los notebooks de modelos, una carpeta por notebook y configuración (generado, ignorado por git).
  - `experiments/tests/`: pruebas de `lib/` con series sintéticas (`uv run --env-file .env python -m pytest`; ver más abajo).
  - Notebooks, numerados por orden de ejecución: `00_universe.ipynb` (genera el universo desde la composición histórica del índice, descarga de Yahoo Finance una vez al día y actualiza `data/raw` y `data/index`), `01_data_validation.ipynb` (calidad de las series; escribe la muestra en `config/sample.json`), `02_eda.ipynb` (análisis exploratorio de esa muestra), `03_data_split.ipynb` (periodos de entrenamiento y prueba, división para el ajuste, purga y regímenes de mercado de las pruebas) `04_labels.ipynb` (sensibilidad de las etiquetas de triple barrera a sus parámetros, elegidos con los datos de ajuste) y `05_tuning.ipynb` (hiperparámetros de la LSTM y de XGBoost y cobertura de la abstención; escribe `config/tuning.json`) y `06_pilot.ipynb` (todas las configuraciones de la LSTM en un periodo: coste del experimento y variación entre semillas; no escribe nada). Los dos tardan horas y pueden ejecutarse en local o en un servidor remoto con GPU (ver abajo); con `TRIAL = True` hacen una prueba rápida.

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
- Notebooks: un *kernel* de Jupyter propio, `tfm`, que lleva la variable en su definición. Jupyter lo arranca con el Python del entorno virtual directamente, sin pasar por `/bin/sh`, y los procesos de los entrenamientos en paralelo la heredan. Se instala una vez desde la raíz (y otra vez si se mueve el repositorio):

  ```sh
  uv run python -m ipykernel install --user --name tfm --display-name "tfm (.venv)" \
    --env DYLD_LIBRARY_PATH "$PWD/.venv/lib/python3.13/site-packages/torch/lib"
  ```

  En VS Code se elige en *Select Kernel → Jupyter Kernel… → tfm (.venv)*; con `nbconvert`, con `--ExecutePreprocessor.kernel_name=tfm`. Para entrenar en la CPU del Mac, que con la LSTM es más rápida que MPS, se añade `--env KERAS_TORCH_DEVICE cpu` al mismo comando.
- Otros lanzadores: `uv run --env-file .env python -m <módulo>` (por ejemplo, `python -m jupyter lab`).

Si la variable no está fijada, `models.py` no falla: limita OpenMP a un hilo, con el que las dos copias conviven, y avisa con un `UserWarning`. XGBoost tarda entonces unas cuatro veces más fuera de los entrenamientos en paralelo; la LSTM no lo nota, porque rinde más con un hilo. Los entrenamientos en paralelo no cambian: cada proceso usa un solo hilo con la variable o sin ella. En Linux no hace falta nada de esto.

### Notebooks de modelos

Los notebooks que entrenan modelos (`05_tuning.ipynb` en adelante) se ejecutan igual en cualquier máquina, desde `experiments/`:

- **Dispositivo:** `models.py` usa el primero disponible de GPU NVIDIA (CUDA), GPU de Apple (MPS) y CPU. La variable de entorno `KERAS_TORCH_DEVICE` fija otro. En el Mac conviene `KERAS_TORCH_DEVICE=cpu` en el `.env`: con el *dropout* recurrente, la LSTM recorre la ventana paso a paso y MPS es más lento que la CPU.
- **Paralelismo:** se entrenan varios modelos a la vez, uno por proceso. Por defecto se lanza uno por núcleo, como mucho 8. La variable de entorno `N_JOBS` fija otro número.
- **Reanudación:** cada entrenamiento se guarda en `experiments/results/` en cuanto termina, y al relanzar el notebook solo se entrena lo que falta. La carpeta cambia con la configuración; si cambias el código de los modelos, bórrala.

El tiempo que mide el piloto (`06_pilot.ipynb`) solo vale para la máquina y el `N_JOBS` con que se mide, así que el experimento completo debe ejecutarse en las mismas condiciones. En GPU, el resultado de una semilla puede variar ligeramente entre ejecuciones.

### Servidor remoto con GPU (RunPod)

Los notebooks de modelos se ejecutan en un *pod* de [RunPod](https://www.runpod.io/) desde este ordenador con `experiments/runpod/run.sh`, que copia el proyecto por SSH y lanza el notebook en una sesión de `tmux` del pod, así que sigue en marcha aunque se corte la conexión. Cada orden lleva la ip y el puerto de la conexión SSH directa del pod, que da su consola: `experiments/runpod/run.sh <ip> <puerto> <orden>`.

1. **Crear el pod.** Con una imagen de PyTorch con CUDA, el puerto SSH expuesto por TCP y la clave pública `~/.ssh/id_rsa.pub` añadida a la cuenta de RunPod.
2. **Copiar e instalar.** `sync` copia el proyecto a `/workspace/tfm` sin `.venv`, `.git`, la prosa ni `experiments/results` del pod, donde están los entrenamientos que se reanudan. `setup` instala `tmux`, `uv` y las dependencias, y muestra si hay CUDA, la GPU y los núcleos.
3. **Prueba rápida.** `run 06_pilot.ipynb --trial` ejecuta el notebook con `TRIAL = True`, solo en la copia del pod; el siguiente `sync` lo restaura.
4. **Ejecutar.** `N_JOBS=<vCPUs del pod> experiments/runpod/run.sh <ip> <puerto> run 06_pilot.ipynb`. Hay que fijar `N_JOBS`: el contenedor ve todos los núcleos del servidor, no los asignados al pod. `status` muestra la sesión, el uso de la GPU y los entrenamientos guardados; `logs`, el final de la salida. Si la ejecución se corta, basta con relanzarla: los entrenamientos guardados no se repiten.
5. **Traer los resultados.** `pull` trae solo `experiments/results`, como copia de seguridad durante la ejecución. Al terminar, `fetch 06_pilot.ipynb` trae el notebook ejecutado, `experiments/config` y `experiments/results`. El notebook traído sustituye al local y es la versión que se copió con el último `sync`, así que conviene hacer `sync` justo antes de `run` y comprobar después con `git diff` que solo cambian las salidas.
6. **Parar el pod.** En la consola de RunPod. El disco de `/workspace` se conserva mientras el pod exista, y se sigue cobrando; al eliminar el pod se pierde, así que antes hay que traer los resultados.

## Licencia

Este trabajo está licenciado bajo [Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)](LICENSE).
