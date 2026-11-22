# UAX: Máster Universitario en Inteligencia Artificial

## TFM: Predicción de tendencias de mercado bajo ruido extremo

**Autor:** Alejandro Matos Caballero

Repositorio de código con los experimentos y contenidos generados (vía Quarto) para el TFM.

## Estructura

- `content`: prosa del trabajo, un proyecto de Quarto. El formato del PDF está en `_quarto.yml`, y la maqueta de la plantilla de la UAX, en `_partials/before-body.tex` y `_tex/uax.tex`.
  - `presentation`: diapositivas de la defensa, un proyecto de Quarto aparte con dos salidas desde `presentation.qmd`: revealjs para iterar y pptx para la versión final. Las figuras se incrustan de los notebooks, como en el PDF; `pptx.lua` las adapta a PowerPoint, `slides.lua` dibuja antetítulos e iconos y `theme.scss` aplica el sistema de diseño «Alex».
- `experiments`: todo el código.
  - Notebooks, numerados por orden de ejecución: `00_universe` (universo y descarga de datos), `01_data_validation` (calidad de las series; escribe `config/sample.json`), `02_eda`, `03_data_split` (periodos, purga y regímenes), `04_labels` (etiquetas de triple barrera), `05_tuning_*` (ajuste de hiperparámetros), `06_pilot` (coste y variación entre semillas de la LSTM), `07_experiment_*` (experimento completo), `08_evaluation` (métricas de las 17 configuraciones en las pruebas) y `09_analysis` (contrastes de las hipótesis). `08` y `09` tardan minutos y necesitan los dos experimentos completos.
  - Los notebooks con el mismo número son independientes: uno es de la LSTM y otro de XGBoost, y pueden ejecutarse en máquinas distintas. Los de la LSTM tardan horas (el experimento, días); los de XGBoost, minutos. Con `TRIAL = True`, los notebooks de modelos y los de evaluación y análisis hacen una prueba rápida.
  - `config/settings.toml`: decisiones de diseño cerradas y comunes a todos los notebooks. El resto de `config/` se genera y no se edita a mano: `universe.json`, `sample.json`, `tuning_lstm.json` y `tuning_xgboost.json`.
  - `lib/`: código común a varios notebooks (datos, periodos, etiquetas, variables, *backtest*, modelos e informes).
  - `tests/`: pruebas de `lib/` con series sintéticas.
  - `results/`: entrenamientos y evaluación guardados por los notebooks (generado, ignorado por git).
  - `runpod/run.sh`: ejecución remota en RunPod (ver abajo).
- `data`: `raw` (histórico diario de cada ticker, lo actualiza `00_universe`) e `index` (S&P 500, para clasificar los regímenes de mercado).
- `assets`: logo de la UAX y letra Roboto de las figuras.
- `artefacts` y `research`: documentos de referencia y artículos (carpetas locales, excluidas del control de versiones).
- `.claude`: configuración de Claude Code y la skill `tfm-language` (estilo y siglas).

## Reproducción

Las dependencias se gestionan con [uv](https://docs.astral.sh/uv/) y el contenido, con [Quarto](https://quarto.org/).

```sh
# Crear el entorno virtual (.venv) con las dependencias fijadas
uv sync

# Renderizar el PDF en content/.render/index.pdf
cd content
quarto render
```

La presentación de la defensa se genera aparte, en `content/presentation/.render/`:

```sh
cd content/presentation
quarto preview presentation.qmd               # revealjs en el navegador, se recarga al guardar
sh export-pdf.sh                              # PDF con el mismo diseño que la web (necesita Chrome)
quarto render presentation.qmd --to pptx      # PowerPoint editable, sin el diseño de la web
```

El PDF se compila con LuaLaTeX (por ejemplo, con TinyTeX: `quarto install tinytex`) y usa Times New Roman y STIX Two Math, que trae macOS. Las tablas y figuras salen de las salidas guardadas de los notebooks (`freeze`): si cambia cómo se calcula o se dibuja una, hay que volver a ejecutar su notebook. Si cambia el logo: `rsvg-convert -f pdf -o assets/uax-logo.pdf assets/uax-logo.svg` (`brew install librsvg`).

### macOS: OpenMP de PyTorch y XGBoost

En macOS, XGBoost (OpenMP de Homebrew, `brew install libomp`) y PyTorch (con su propia copia) fallan por segmentación si se cargan en el mismo proceso. La solución es que XGBoost cargue la copia de PyTorch, con `DYLD_LIBRARY_PATH` en el `.env` de la raíz, junto con `KERAS_TORCH_DEVICE=cpu` (con la LSTM, la CPU del Mac es más rápida que MPS):

```sh
echo "DYLD_LIBRARY_PATH=\"$PWD/.venv/lib/python3.13/site-packages/torch/lib\"" >> .env
echo "KERAS_TORCH_DEVICE=cpu" >> .env
```

macOS borra esa variable al pasar por `/bin/sh`, y los ejecutables de `.venv/bin` arrancan con `/bin/sh` porque la ruta tiene espacios. Por eso se lanza todo con `--env-file` y `python -m`:

- Pruebas: `uv run --env-file .env python -m pytest`.
- Notebooks: con el *kernel* `.venv` (en VS Code, *Select Kernel → Python Environments → .venv*). Desde la terminal: `uv run --env-file .env python -m nbconvert --execute --ExecutePreprocessor.kernel_name=python3 …`.
- Otros: `uv run --env-file .env python -m <módulo>` (por ejemplo, `python -m jupyterlab`).

Sin la variable, `models.py` no falla: limita OpenMP a un hilo y avisa con un `UserWarning` (XGBoost tarda unas cuatro veces más fuera de los entrenamientos en paralelo). En Linux no hace falta nada de esto.

### Notebooks de modelos

Se ejecutan igual en cualquier máquina, desde `experiments/`:

- **Dispositivo:** `models.py` usa la primera GPU NVIDIA (CUDA), GPU de Apple (MPS) o CPU. `KERAS_TORCH_DEVICE` fija otro.
- **Paralelismo:** un modelo por proceso, por defecto uno por núcleo y como mucho 8. `N_JOBS` fija otro número.
- **Reanudación:** cada entrenamiento se guarda en `experiments/results/` al terminar, y al relanzar solo se entrena lo que falta. Si cambias el código de los modelos, borra la carpeta.

El tiempo del piloto solo vale para la máquina y el `N_JOBS` con que se mide, así que el experimento completo de la LSTM debe ejecutarse en las mismas condiciones. XGBoost puede entrenarse en local y la LSTM en RunPod sin que una ejecución pise la otra: cada notebook tiene su fichero en `config/` y su carpeta en `results/`.

### Servidor remoto con GPU (RunPod)

`experiments/runpod/run.sh <ip> <puerto> <orden>` copia el proyecto por SSH a un *pod* de [RunPod](https://www.runpod.io/) y lanza el notebook en una sesión de `tmux`, que sigue en marcha aunque se corte la conexión. La ip y el puerto son los de la conexión SSH directa del *pod*. La cabecera de `run.sh` documenta todas las órdenes.

El código y el entorno virtual viven en el disco del *pod* (`/workspace/tfm`, efímero), y los resultados, en un volumen global de RunPod (`/workspace-global/tfm`) que sobrevive a cualquier *pod*. Solo se puede montar al crear el *pod*, y debe escribir en él un único *pod* a la vez.

1. **Crear el pod** con una imagen de PyTorch con CUDA 13.0 o superior (`minCudaVersion`, por el PyTorch que instala `uv sync`), el puerto SSH expuesto por TCP, la clave `~/.ssh/id_rsa.pub` en la cuenta de RunPod y el volumen `tfm-storage` montado en `/workspace-global`.
2. **Copiar e instalar:** `sync` y `setup` (enlaza `results` al volumen e instala `tmux`, `uv` y las dependencias). En un *pod* nuevo hay que repetirlos.
3. **Prueba rápida:** `run 07_experiment_lstm.ipynb --trial`.
4. **Ejecutar:** `N_JOBS=<vCPUs del pod> COST_PER_HOUR=<dólares> experiments/runpod/run.sh <ip> <puerto> run 07_experiment_lstm.ipynb`. `N_JOBS` es obligatorio porque el contenedor ve los núcleos del servidor, no los del *pod*. `COST_PER_HOUR` y las condiciones de la máquina se guardan en `maquina.json`, junto a los entrenamientos. `status` y `logs` muestran el progreso; si se corta, basta con relanzar.
5. **Archivar y traer:** `archive` guarda el notebook ejecutado, `config` y el registro en el volumen, y `fetch` los trae a este ordenador (el notebook traído sustituye al local: haz `sync` justo antes de `run` y comprueba con `git diff` que solo cambian las salidas). Si el *pod* de GPU ya no existe, se crea uno de CPU con el mismo volumen, se ejecuta `link` y se usa `fetch` contra él.
6. **Parar el pod** en la consola de RunPod, tras `archive`: el disco del *pod* se pierde al eliminarlo, y el volumen se cobra por el espacio que ocupa.

## Licencia

Este trabajo está licenciado bajo [Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)](LICENSE).
