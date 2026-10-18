# TFM: Predicción de tendencias de mercado bajo ruido extremo

Repositorio del TFM: prosa en Quarto (`content/`), código de experimentos (`experiments/`), datos (`data/`). Ver `README.md` para la estructura y la reproducción.

## Decisiones de diseño

- Las decisiones de diseño las toma el usuario.
- Cuando una decisión afecta al código, su valor se guarda en `experiments/config/settings.toml` (con un comentario que la explique) y los notebooks lo leen de ahí.

## Redacción

- Al escribir o revisar prosa en `content/`, usa la skill `tfm-language` (castellano de España, cursiva para términos ingleses, protocolo de siglas con el anexo `content/_sections/annex/siglas.qmd`).

## Prosa y notebooks

- `content/index.qmd` incluye `_sections/*.qmd`; la metodología se reparte en `_sections/methodology/`.
- Tablas y figuras se insertan con `{{< embed ../experiments/X.ipynb#etiqueta >}}` y `freeze: true`: el título sale de las opciones de la celda, pero el contenido es la salida guardada. Si cambias cómo se calcula o se rotula una tabla o figura, vuelve a ejecutar el notebook.
- `05_tuning` y `06_pilot` tardan horas (GPU) y `05` reescribe `config/tuning.json`: consulta antes de ejecutarlos.
