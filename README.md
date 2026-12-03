# Predicción de tendencias de mercado bajo ruido extremo

Título: Predicción de tendencias de mercado bajo ruido extremo: Un estudio de ablación sobre etiquetado, función de pérdida y abstención  
Author: Alejandro Matos Caballero  
Supervisor: Nuria Torrado Robles  
Master's Degree: Artificial Intelligence  
University: Universidad Alfonso X el Sabio (UAX)  
Defense: December 2026  
Supervised Master's Theses Portfolio: <https://github.com/NTR-MathAI/Supervised-Master-Theses>  
Keywords: Machine Learning, LSTM, XGBoost, Triple-Barrier Labelling, SelectiveNet, Ablation Study, Financial Time Series.

## Descripción

La investigación en predicción de tendencias de mercado con *Machine Learning* se ha centrado en los modelos, pero predecir tendencias requiere además otras decisiones: qué predecir, cómo penalizar los errores y cuándo no operar. Este trabajo mide, mediante un estudio de ablación, cuánto aportan a una red *Long Short-Term Memory* (LSTM) tres soluciones a esas decisiones: el etiquetado de triple barrera, una pérdida ponderada por la magnitud del movimiento y la abstención, por un umbral de confianza o con *SelectiveNet*. Un modelo de *gradient boosting* (XGBoost) sirve de control.

Los datos son los valores del S&P 500 según su composición histórica, para reducir el sesgo de supervivencia, con periodos de prueba de 1996 a 2026. Diecisiete configuraciones se evalúan en 31 periodos anuales con tres semillas, en clasificación y en rentabilidad neta de un coste del 0,5 % por transacción, y las diferencias se contrastan con el test de Diebold-Mariano y la corrección de Holm. Ningún componente mejora a la línea base: con estas entradas y costes, los resultados apuntan a la información que recibe el modelo y a cómo se convierten sus predicciones en operaciones.

Este repositorio contiene el código de los experimentos, la memoria del trabajo y la presentación de la defensa, escritas con Quarto. La presentación también se publica en formato web: <https://amatosc.github.io/uax-muia-tfm/>.

## Dependencias

- **Python 3.13** o superior y [uv](https://docs.astral.sh/uv/), que instala las versiones fijadas en `pyproject.toml` y `uv.lock`. Las principales son PyTorch y Keras 3 (LSTM y *SelectiveNet*), XGBoost, pandas, scikit-learn, SciPy, statsmodels, arch, yfinance y matplotlib; pytest, en el grupo `dev`.
- **GPU (opcional):** la LSTM usa una GPU NVIDIA con CUDA 13.0 o superior si la hay (ver [RunPod](#servidor-remoto-con-gpu-runpod)); también funciona con MPS o CPU, más despacio.
- **macOS:** `libomp` de Homebrew para XGBoost (ver [OpenMP](#macos-openmp-de-pytorch-y-xgboost)).
- **Memoria en PDF:** [Quarto](https://quarto.org/), LuaLaTeX (por ejemplo, TinyTeX) y las fuentes Times New Roman y STIX Two Math.

## Orden de ejecución de los notebooks

Los notebooks están en `experiments/`, se ejecutan desde esa carpeta y van numerados por orden:

| Notebook | Qué hace | Genera | Duración |
|---|---|---|---|
| `00_universe` | Universo (empresas del S&P 500 desde 1996) y descarga de datos | `config/universe.json`, `data/raw/`, `data/index/` | Minutos |
| `01_data_validation` | Calidad de las series y elección de la muestra | `config/sample.json` | Minutos |
| `02_eda` | Análisis exploratorio de la población y la muestra | — | Minutos |
| `03_data_split` | Periodos de estudio, ajuste, purga y regímenes | — | Minutos |
| `04_labels` | Elección de los parámetros de la triple barrera | — | Minutos |
| `05_tuning_lstm` | Hiperparámetros de la LSTM y cobertura de la abstención | `config/tuning_lstm.json` | Horas |
| `05_tuning_xgboost` | Hiperparámetros de XGBoost | `config/tuning_xgboost.json` | Minutos |
| `06_pilot` | Coste y variación entre semillas de la LSTM | `results/` | Horas |
| `07_experiment_lstm` | Experimento completo de la LSTM (31 periodos × semillas) | `results/` | Días |
| `07_experiment_xgboost` | Experimento completo de XGBoost | `results/` | Minutos |
| `08_evaluation` | Métricas de las 17 configuraciones en las pruebas | `results/` | Minutos |
| `09_analysis` | Contrastes de las hipótesis | — | Minutos |

- Los notebooks con el mismo número son independientes (uno de la LSTM y otro de XGBoost) y pueden ejecutarse en máquinas distintas.
- `08_evaluation` y `09_analysis` necesitan los dos `07_*` completos.
- Con `TRIAL = True`, los notebooks de modelos y los de evaluación y análisis hacen una prueba rápida.
- `02` a `04` no guardan nada: las decisiones que justifican están fijadas en `config/settings.toml`.

## Estructura

- `content`: prosa del trabajo, un proyecto de Quarto. El formato del PDF está en `_quarto.yml`, y la maqueta de la plantilla de la UAX, en `_partials/before-body.tex` y `_tex/uax.tex`.
  - `presentation`: diapositivas de la defensa, un proyecto de Quarto aparte: `presentation.qmd` se renderiza en revealjs, `export-pdf.sh` lo exporta a PDF con el mismo diseño y `publish-web.sh` copia el HTML a `www/`. Las figuras se incrustan de los notebooks, como en el PDF de la memoria; `slides.lua` dibuja antetítulos e iconos, `theme.scss` aplica el sistema de diseño «Alex» y `print.html` ajusta la exportación a PDF.
- `experiments`: todo el código.
  - Notebooks `00_*` a `09_*`: ver [Orden de ejecución](#orden-de-ejecución-de-los-notebooks).
  - `config/settings.toml`: decisiones de diseño cerradas y comunes a todos los notebooks. El resto de `config/` se genera y no se edita a mano: `universe.json`, `sample.json`, `tuning_lstm.json` y `tuning_xgboost.json`.
  - `lib/`: código común a varios notebooks (datos, periodos, etiquetas, variables, datos de cada periodo del experimento, *backtest*, modelos e informes).
  - `tests/`: pruebas de `lib/` con series sintéticas.
  - `results/`: entrenamientos y evaluación guardados por los notebooks (generado, ignorado por git).
  - `runpod/run.sh`: ejecución remota en RunPod (ver abajo).
- `data`: `raw` (histórico diario de cada ticker, lo actualiza `00_universe`) e `index` (S&P 500, para clasificar los regímenes de mercado).
- `assets`: logo de la UAX y letra Roboto de las figuras.
- `www`: versión web de la presentación (`index.html`, generado con `publish-web.sh`), la carpeta que se publica en GitHub Pages.
- `.github`: el workflow `pages.yml`, que publica `www/` en GitHub Pages, y la configuración de Dependabot para las acciones.
- `artefacts` y `research`: documentos de referencia y artículos (carpetas locales, excluidas del control de versiones salvo los PDF finales de la memoria y la presentación, en `artefacts`).
- `.claude`: configuración de Claude Code y la skill `tfm-language` (estilo y siglas).

## Reproducción

Con las [dependencias](#dependencias) instaladas:

```sh
# Crear el entorno virtual (.venv) con las dependencias fijadas
uv sync

# Renderizar el PDF en content/.render/AlejandroMatosCaballero.pdf
cd content
quarto render
```

TinyTeX se instala con `quarto install tinytex`, y Times New Roman y STIX Two Math vienen con macOS. Las tablas y figuras salen de las salidas guardadas de los notebooks (`freeze`): si cambia cómo se calcula o se dibuja una, hay que volver a ejecutar su notebook. Si cambia el logo: `rsvg-convert -f pdf -o assets/uax-logo.pdf assets/uax-logo.svg` (`brew install librsvg`).

La presentación de la defensa se genera aparte, en `content/presentation/.render/`:

```sh
cd content/presentation
quarto preview presentation.qmd               # revealjs en el navegador, se recarga al guardar
sh export-pdf.sh                              # PDF con el mismo diseño que la web (necesita Chrome)
sh publish-web.sh                             # versión web, copiada a www/index.html
```

La versión web se publica en <https://amatosc.github.io/uax-muia-tfm/>: al llegar a `main` un cambio en `www/`, el workflow `.github/workflows/pages.yml` sube esa carpeta a GitHub Pages tal cual (en Settings › Pages, la fuente debe ser «GitHub Actions»).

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
