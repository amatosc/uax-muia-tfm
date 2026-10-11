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
  - `experiments/lib/`: código común a varios notebooks: carga del histórico (`market_data.py`), formato de figuras, números y tablas (`report.py`), periodos de estudio, universo de cada uno, división para el ajuste y purga (`periods.py`), variables objetivo por signo y por triple barrera (`labels.py`) y variables de entrada (`features.py`).
  - `experiments/tests/`: pruebas de `lib/` con series sintéticas (`uv run pytest`).
  - Notebooks, numerados por orden de ejecución: `00_universe.ipynb` (genera el universo desde la composición histórica del índice, descarga de Yahoo Finance una vez al día y actualiza `data/raw`), `01_data_validation.ipynb` (calidad de las series; escribe la muestra en `config/sample.json`), `02_eda.ipynb` (análisis exploratorio de esa muestra), `03_data_split.ipynb` (periodos de entrenamiento y prueba, división para el ajuste y purga) y `04_labels.ipynb` (sensibilidad de las etiquetas de triple barrera a sus parámetros, elegidos con los datos de ajuste).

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

## Licencia

Este trabajo está licenciado bajo [Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0)](LICENSE).
