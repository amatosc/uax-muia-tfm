# UAX: Máster Universitario en Inteligencia Artificial

## TFM: Predicción de tendencias de mercado bajo ruido extremo

**Autor:** Alejandro Matos Caballero

Repositorio de código con los experimentos y contenidos generados (vía Quarto) para el TFM.

El repositorio se organiza de la siguiente forma:

- `artefacts`: Contenedor de artefactos generados y listos para compartir.
- `content`: Contiene toda la prosa del trabajo. Dentro hay un proyecto de `quarto` para gestionar y renderizar el contenido.
- `data`: Se almacenan datos utilizados en los experimentos o contenido.
  - `data/raw`: histórico descargado tal y como lo da el proveedor (`experiments/download_market_data.ipynb`).
  - `data/processed`: datos procesados a partir de `data/raw` para los experimentos.
- `research`: Artículos de investigación (carpeta local, excluida del control de versiones vía `.gitignore`).
- `experiments`: Contiene todo el código, desde descarga de datos, entrenamiento de modelos, etc.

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
