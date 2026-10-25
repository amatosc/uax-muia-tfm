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
- `05_tuning_lstm`, `06_pilot` y `07_experiment_lstm` tardan horas o días (GPU); los de XGBoost (`05_tuning_xgboost` y `07_experiment_xgboost`), minutos. `08_evaluation` y `09_analysis` tardan minutos y leen las salidas de los `07_*` (con `TRIAL = True`, las de sus pruebas rápidas). Los `05_*` reescriben `config/tuning_lstm.json` y `config/tuning_xgboost.json`: consulta antes de ejecutar cualquiera de ellos.
