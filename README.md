# UAX: Máster Universitario en Inteligencia Artificial

## TFM: Predicción de tendencias de mercado bajo ruido extremo

**Autor:** Alejandro Matos Caballero

Repositorio de código con los experimentos y contenidos generados (vía Quarto) para el TFM.

El repositorio se organiza de la siguiente forma:

- `artefacts`: Contenedor de artefactos generados y listos para compartir, como la plantilla oficial del TFM de la UAX (`24-25 Plantilla TFM MUIA.docx`).
- `assets`: recursos comunes del contenido y de las figuras de los notebooks: el logo de la UAX (`uax-logo.svg`, y su conversión a PDF para LaTeX, `uax-logo.pdf`) y la letra Roboto de las gráficas (`assets/fonts`, con su licencia).
- `content`: Contiene toda la prosa del trabajo. Dentro hay un proyecto de `quarto` para gestionar y renderizar el contenido. El formato del PDF está en `_quarto.yml`, y la maqueta de la plantilla de la UAX (portada, Resumen y Abstract, cabecera, pie y portadilla de anexos), en `_partials/before-body.tex` y `_tex/uax.tex`.
- `data`: Se almacenan datos utilizados en los experimentos o contenido.
  - `data/raw`: histórico diario de cada ticker válido del universo tal y como lo da el proveedor, con todo lo descargado (lo actualiza `experiments/00_universe.ipynb`; los notebooks solo usan las sesiones hasta la fecha final de la muestra).
  - `data/index`: histórico diario del S&P 500 (^GSPC), con el que se clasifican las sesiones de prueba en regímenes de mercado (lo actualiza `experiments/00_universe.ipynb`).
- `research`: Artículos de investigación (carpeta local, excluida del control de versiones vía `.gitignore`).
- `experiments`: Contiene todo el código, desde descarga de datos, entrenamiento de modelos, etc.
  - `experiments/config/settings.toml`: decisiones de diseño cerradas y comunes a todos los notebooks: datos y universo (proveedor, fecha final de la muestra, fuente del universo y cambios de ticker), modelos, etiquetas, variables de entrada, validación, ajuste, piloto y experimento, regla de *trading* y costes, pérdida, abstención, métricas, regímenes, análisis y estilo de las figuras.
  - `experiments/config/universe.json`: universo del S&P 500 (generado, no se edita a mano): los tickers válidos con sus ventanas de pertenencia al índice y, aparte, las empresas descartadas con el motivo.
  - `experiments/config/sample.json`: muestra validada (generada, no se edita a mano): los valores que pasan las reglas de calidad y, aparte, las series descartadas con el motivo.
  - `experiments/config/tuning_lstm.json` y `experiments/config/tuning_xgboost.json`: resultado del ajuste (generados, no se editan a mano): hiperparámetros de la LSTM y cobertura de la abstención en el primero, hiperparámetros de XGBoost en el segundo, cada uno con las secciones de la configuración con que se obtuvo.
  - `experiments/lib/`: código común a varios notebooks: carga del histórico (`market_data.py`), formato de figuras, números y tablas (`report.py`), periodos de estudio, universo de cada uno, división para el ajuste, purga y regímenes de mercado (`periods.py`), variables objetivo por signo y por triple barrera (`labels.py`), variables de entrada (`features.py`), datos de cada periodo del experimento, comunes a la LSTM y a XGBoost, y etiquetas de sus pruebas (`experiment.py`), *backtest* de la regla de *trading* y métricas económicas (`backtest.py`) y modelos: LSTM, *SelectiveNet*, XGBoost, abstención y entrenamiento en paralelo, con cada resultado guardado para poder reanudar (`models.py`).
  - `experiments/results/`: entrenamientos guardados por los notebooks de modelos, una carpeta por notebook y configuración, y la evaluación de las pruebas (`08_evaluation/evaluacion.joblib`) que lee `09_analysis.ipynb` (generado, ignorado por git).
  - `experiments/tests/`: pruebas de `lib/` con series sintéticas (`uv run --env-file .env python -m pytest`; ver más abajo).
  - Notebooks, numerados por orden de ejecución: `00_universe.ipynb` (genera el universo desde la composición histórica del índice, descarga de Yahoo Finance una vez al día y actualiza `data/raw` y `data/index`), `01_data_validation.ipynb` (calidad de las series; escribe la muestra en `config/sample.json`), `02_eda.ipynb` (análisis exploratorio de esa muestra), `03_data_split.ipynb` (periodos de entrenamiento y prueba, división para el ajuste, purga y regímenes de mercado de las pruebas), `04_labels.ipynb` (sensibilidad de las etiquetas de triple barrera a sus parámetros, elegidos con los datos de ajuste), `05_tuning_lstm.ipynb` (hiperparámetros de la LSTM y cobertura de la abstención; escribe `config/tuning_lstm.json`), `05_tuning_xgboost.ipynb` (hiperparámetros de XGBoost; escribe `config/tuning_xgboost.json`), `06_pilot.ipynb` (todas las configuraciones de la LSTM en un periodo: coste del experimento y variación entre semillas; no escribe nada), `07_experiment_lstm.ipynb` y `07_experiment_xgboost.ipynb` (experimento completo: entrenan las configuraciones de cada modelo en todos los periodos y semillas y guardan sus predicciones en `experiments/results`, sin métricas de prueba), `08_evaluation.ipynb` (métricas de clasificación, selectivas y económicas de las 17 configuraciones en las pruebas, sensibilidad a los costes, curvas riesgo-cobertura y resultados por periodo y por régimen; guarda las series diarias en `experiments/results/08_evaluation`) y `09_analysis.ipynb` (contrastes de las hipótesis: Diebold-Mariano con corrección de Holm, robustez entre semillas y regímenes, H5, H6, DSR y PBO). Los dos tardan minutos y necesitan los dos experimentos completos. Los notebooks con el mismo número son independientes: uno es de la LSTM y otro de XGBoost, y pueden ejecutarse en máquinas distintas. Los de la LSTM tardan horas (el experimento, días) y pueden ejecutarse en local o en un servidor remoto con GPU (ver abajo); con `TRIAL = True` todos hacen una prueba rápida.

## Reproducción

Las dependencias se gestionan con [uv](https://docs.astral.sh/uv/) (`pyproject.toml` y `uv.lock`), y el contenido, con [Quarto](https://quarto.org/).

```sh
# Crear el entorno virtual en la raíz del repo (.venv) con las dependencias fijadas
uv sync

# Renderizar el PDF en content/.render/index.pdf (usa el intérprete definido en content/_environment)
cd content
quarto render
```

El PDF se compila con LuaLaTeX (por ejemplo, la distribución TinyTeX de Quarto: `quarto install tinytex`) y usa las fuentes Times New Roman y STIX Two Math, que trae macOS. Roboto va en `assets/fonts`. Las tablas y figuras de los notebooks se toman de sus salidas guardadas (`freeze`): si cambia cómo se calcula o se dibuja una, hay que volver a ejecutar su notebook. Si cambia el logo, su PDF se regenera con `rsvg-convert -f pdf -o assets/uax-logo.pdf assets/uax-logo.svg` (`brew install librsvg`).

### macOS: OpenMP de PyTorch y XGBoost

En macOS, XGBoost enlaza el OpenMP de Homebrew (`brew install libomp`) y PyTorch trae su propia copia. Si las dos se cargan en el mismo proceso, como en `experiments/lib/models.py`, la segunda en usarse termina en un fallo de segmentación. La solución es que XGBoost cargue la copia de PyTorch: se añade al fichero `.env` de la raíz (local, no se sube al repositorio) la ruta absoluta de `torch/lib` del entorno virtual, entre comillas porque contiene espacios:

```sh
echo "DYLD_LIBRARY_PATH=\"$PWD/.venv/lib/python3.13/site-packages/torch/lib\"" >> .env
```

La variable debe estar fijada al arrancar Python; cambiarla después no tiene efecto. Además, macOS la borra al pasar por `/bin/sh`, y los ejecutables del entorno virtual (`.venv/bin/pytest`, `.venv/bin/jupyter`…) arrancan con `/bin/sh` porque la ruta del repositorio tiene espacios. Por eso se lanza todo con el fichero y con `python -m`:

- Pruebas: `uv run --env-file .env python -m pytest`.
- Notebooks: el *kernel* es el entorno virtual del proyecto (`.venv`, el `python3` que guardan los notebooks en sus metadatos), sin ningún *kernel* de Jupyter propio. En VS Code se elige en *Select Kernel → Python Environments → .venv*. La variable de `.env` (`DYLD_LIBRARY_PATH`, y `KERAS_TORCH_DEVICE=cpu` para entrenar en la CPU del Mac, que con la LSTM es más rápida que MPS) debe llegar al proceso del *kernel*; los procesos de los entrenamientos en paralelo la heredan. Desde la terminal, `uv run --env-file .env python -m nbconvert --execute --ExecutePreprocessor.kernel_name=python3 …` (con `python -m nbconvert`, no `python -m jupyter nbconvert`: `jupyter` lanza `.venv/bin/jupyter-nbconvert`, que arranca con `/bin/sh` y pierde la variable).
- Otros lanzadores: `uv run --env-file .env python -m <módulo>` (por ejemplo, `python -m jupyterlab`; no `python -m jupyter lab`, por lo mismo).

Si la variable no está fijada, `models.py` no falla: limita OpenMP a un hilo, con el que las dos copias conviven, y avisa con un `UserWarning`. XGBoost tarda entonces unas cuatro veces más fuera de los entrenamientos en paralelo; la LSTM no lo nota, porque rinde más con un hilo. Los entrenamientos en paralelo no cambian: cada proceso usa un solo hilo con la variable o sin ella. En Linux no hace falta nada de esto.

### Notebooks de modelos

Los notebooks que entrenan modelos (`05_tuning_lstm.ipynb` en adelante) se ejecutan igual en cualquier máquina, desde `experiments/`:

- **Dispositivo:** `models.py` usa el primero disponible de GPU NVIDIA (CUDA), GPU de Apple (MPS) y CPU. La variable de entorno `KERAS_TORCH_DEVICE` fija otro. En el Mac conviene `KERAS_TORCH_DEVICE=cpu` en el `.env`: con el *dropout* recurrente, la LSTM recorre la ventana paso a paso y MPS es más lento que la CPU.
- **Paralelismo:** se entrenan varios modelos a la vez, uno por proceso. Por defecto se lanza uno por núcleo, como mucho 8. La variable de entorno `N_JOBS` fija otro número.
- **Reanudación:** cada entrenamiento se guarda en `experiments/results/` en cuanto termina, y al relanzar el notebook solo se entrena lo que falta. La carpeta cambia con la configuración; si cambias el código de los modelos, bórrala.

El tiempo que mide el piloto (`06_pilot.ipynb`) solo vale para la máquina y el `N_JOBS` con que se mide, así que el experimento completo de la LSTM debe ejecutarse en las mismas condiciones. En GPU, el resultado de una semilla puede variar ligeramente entre ejecuciones; XGBoost también da cifras ligeramente distintas entre el Mac y Linux.

**LSTM y XGBoost por separado.** Cada etapa de entrenamiento tiene un notebook por modelo (`05_tuning_*` y `07_experiment_*`), con su propio fichero en `config/` y su propia carpeta en `experiments/results/`, así que XGBoost puede entrenarse en este ordenador (tarda minutos) y la LSTM en RunPod (ver abajo) sin que una ejecución pise la otra. Los dos experimentos usan los mismos datos de cada periodo (`lib/experiment.py`). El de XGBoost no depende del ajuste de la LSTM: la cobertura de la abstención se aplica después, al evaluar.

### Servidor remoto con GPU (RunPod)

Los notebooks de modelos se ejecutan en un *pod* de [RunPod](https://www.runpod.io/) desde este ordenador con `experiments/runpod/run.sh`, que copia el proyecto por SSH y lanza el notebook en una sesión de `tmux` del pod, así que sigue en marcha aunque se corte la conexión. Cada orden lleva la ip y el puerto de la conexión SSH directa del pod, que da su consola: `experiments/runpod/run.sh <ip> <puerto> <orden>`.

El reparto es este: el código y el entorno virtual viven en el disco del *pod* (`/workspace/tfm`, efímero; el original está en este ordenador y `sync` lo repone), y los resultados, en un volumen global de RunPod (`/workspace-global/tfm`), que sobrevive a cualquier *pod*. `experiments/results` del *pod* es un enlace a ese volumen, así que los notebooks no cambian. El volumen global es almacenamiento de objetos (en beta): sirve para ficheros grandes que se escriben una vez, como los entrenamientos, y no para el entorno virtual, el código o los registros en vivo. Solo se ve desde un *pod* que lo tenga montado, y debe escribir en él un único *pod* a la vez.

1. **Crear el pod.** Con una imagen de PyTorch con CUDA y un host con CUDA 13.0 o superior (el PyTorch que instala `uv sync` está compilado para CUDA 13.0; en la API, `minCudaVersion`), el puerto SSH expuesto por TCP, la clave pública `~/.ssh/id_rsa.pub` añadida a la cuenta de RunPod y el volumen global (`tfm-storage`) montado en `/workspace-global`. El volumen solo se puede adjuntar al crear el *pod*, y hay que dejar la ruta `/workspace-global`, no la de por defecto (`/workspace`).
2. **Copiar e instalar.** `sync` copia el proyecto a `/workspace/tfm` sin `.venv`, `.git`, la prosa, `research`, `artefacts` ni `experiments/results`, donde están los entrenamientos que se reanudan. `setup` comprueba que el volumen está montado (si no, falla), enlaza `experiments/results` a él, instala `tmux`, `uv` y las dependencias, y muestra si hay CUDA, la GPU y los núcleos. En un *pod* nuevo hay que repetir `sync` y `setup`; los entrenamientos del volumen se reutilizan.
3. **Prueba rápida.** `run 07_experiment_lstm.ipynb --trial` ejecuta el notebook con `TRIAL = True`, solo en la copia del pod; el siguiente `sync` lo restaura.
4. **Ejecutar.** `N_JOBS=<vCPUs del pod> experiments/runpod/run.sh <ip> <puerto> run 07_experiment_lstm.ipynb`. Hay que fijar `N_JOBS`: el contenedor ve todos los núcleos del servidor, no los asignados al pod. Con `COST_PER_HOUR=<dólares>` el coste por hora del *pod* se guarda en `maquina.json`, que no puede leerse desde dentro del servidor. Ese fichero, que `06_pilot.ipynb` y `07_experiment_lstm.ipynb` escriben junto a los entrenamientos, recoge además `N_JOBS`, el dispositivo, la fecha, la GPU y su memoria, CUDA, los vCPU y la RAM reales del *pod* (los límites del cgroup, no los del servidor) y las versiones de Python, PyTorch y Keras. Solo se escribe la primera vez: si la ejecución se reanuda en otra máquina, conserva los datos de la primera. `status` muestra la sesión, el uso de la GPU, los entrenamientos guardados y el tamaño del volumen; `logs`, el final de la salida. Si la ejecución se corta, basta con relanzarla: los entrenamientos guardados no se repiten.
5. **Archivar y traer los resultados.** Al terminar, `archive 07_experiment_lstm.ipynb` guarda el notebook ejecutado, `experiments/config` (por ejemplo, `tuning_lstm.json`) y el registro, que están en el disco del *pod* y se perderían con él, dentro de la carpeta de esa ejecución (`results/07_experiment_lstm/<run_id>`), junto a sus entrenamientos. El `run_id` lo calcula el notebook, así que `archive` usa la carpeta del último entrenamiento guardado. `pull` trae solo `experiments/results`, como copia de seguridad durante la ejecución. Al terminar, `fetch 07_experiment_lstm.ipynb` trae el notebook ejecutado, `experiments/config` y `experiments/results`. De `experiments/config` solo trae los ficheros más nuevos en el pod que en local, para no sustituir, por ejemplo, un `tuning_xgboost.json` generado en este ordenador después del último `sync`. El notebook traído sustituye al local y es la versión que se copió con el último `sync`, así que conviene hacer `sync` justo antes de `run` y comprobar después con `git diff` que solo cambian las salidas. Si el *pod* de GPU ya no existe, se crea uno de CPU con el mismo volumen en `/workspace-global`, se ejecuta `link` (enlaza `results` sin instalar nada) y se usa `fetch` contra él: toma el notebook y `config` archivados en la última ejecución. `push` hace lo contrario con `experiments/results` local (por ejemplo, entrenamientos hechos en este ordenador).
6. **Parar el pod.** En la consola de RunPod. Antes de eliminarlo, ejecutar `archive`: el disco del *pod* (`/workspace`, con el código) se pierde al eliminarlo, mientras que el volumen conserva los entrenamientos y lo archivado, y se cobra por el espacio que ocupa.

## Licencia

Este trabajo está licenciado bajo [Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)](LICENSE).
