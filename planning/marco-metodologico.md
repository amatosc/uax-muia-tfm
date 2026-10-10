# Seguimiento: capítulo «Marco metodológico»

- **Última actualización:** 2026-10-11
- **Fase actual:** Fase 3 (etiquetado); Fase 2 completada
- **Resumen:** Fase 1 completada (S2 pendiente de revisión del autor). D1, D2 y D3 cerradas. D1 revisada para mitigar el sesgo de supervivencia: universo con todos los miembros del S&P 500 desde 1996, generado por `00_universe.ipynb` desde la composición histórica de fja05680/sp500 (fijada en un *commit*): 1.255 empresas, de las que 633 tienen histórico obtenible en Yahoo (503 actuales y 130 antiguas) y 594 se descartan (469 deslistadas antes de 2019, 110 sin datos y 15 con el ticker reutilizado), con 28 cambios de ticker fusionados. Validación de las series (`02_data_validation.ipynb`, que escribe la muestra en `config/sample.json`) y EDA (`03_eda.ipynb`, que solo la lee) sobre 626 valores (500 actuales y 126 antiguos). S1 (T2.4) redactada en borrador. D10 cerrada en parte (ventana fija de 750 sesiones, 31 periodos). T2.2 cerrada sin fichero intermedio: el universo de cada periodo se calcula al cargar. D4 cerrada (solo retornos y normalización global, como @fischer2018deep) y dependencias de ML instaladas (T3.0). T3.1 hecha (`lib/labels.py` y `lib/features.py`, con pruebas). División de los datos en `04_data_split.ipynb` y `lib/periods.py` (periodos, ajuste en el periodo 1 y purga; T4.1 hecha). T3.2 con el análisis hecho (`05_labels.ipynb`, con los datos de ajuste anteriores a 1996): falta decidir D5 (h, k y λ). Después, T3.3 (`backtest.py`). D6, D7, D8, D10, D11 y D12 cerradas el 2026-10-08 (T0.3). Siguen pendientes D5, D9 y D13, que se cierran con resultados.
- **Fichero del capítulo:** [`content/_sections/methodology.qmd`](../content/_sections/methodology.qmd)

**Leyenda:** ⬜ pendiente · 🔄 en curso · ✅ hecho · ⛔ bloqueado · ⏸️ aplazado
**Tipos de tarea:** **D** decisión de diseño · **C** código o resultados · **R** solo redacción

---

## 1. Índice revisado del capítulo

| Sección | Ancla | Contenido | Desbloqueada por | Redacción |
|---|---|---|---|---|
| Introducción del capítulo | `#sec-methodology` | Qué cubre el capítulo y cómo se conecta con `@tbl-sintesis` | — | ✅ borrador |
| S2. Preguntas de investigación e hipótesis | `#sec-met-preguntas` | Una pregunta o hipótesis por OE y la comparación que la responde | — | ✅ borrador, pendiente de revisión |
| S1. Población y muestra: universo bursátil, periodo y fuentes de datos | `#sec-met-datos` | Universo, periodo, frecuencia diaria, fuentes, preprocesado, estadística descriptiva, sesgo de supervivencia | Fase 2 | ✅ borrador, pendiente de revisión |
| S3. Variables e instrumentos de evaluación | `#sec-met-variables` | *Features*, variable objetivo, componentes, variables de control, regla de *trading*, costes, métricas, software | Fase 3 | ⬜ |
| S4. Diseño experimental | `#sec-met-diseno` | Línea base, escalera LSTM, ablaciones inversas, escalera GBM, lateral frente a abstención, OE4 condicional, hiperparámetros, semillas, tabla de configuraciones | Fase 5 | ⬜ |
| S5. Modelo de análisis de datos | `#sec-met-analisis` | *Walk-forward* purgado, control de fugas, contrastes, DSR/PBO, regímenes, rankings (OE8), criterio de éxito | Fase 4 | ⬜ |

**Correspondencia OE → sección:** OE1 → S4 · OE2/OE3/OE4 → S3 + S4 · OE5 → S4 · OE6 → S4 · OE7 → S5 · OE8 → S3 + S5

---

## 2. Registro de decisiones

| ID | Decisión | Opciones | Recomendación | Decisión final | Fecha |
|---|---|---|---|---|---|
| D0a | Sección 2 del índice | Mantener / preguntas e hipótesis / eliminar | Preguntas e hipótesis | ✅ «Preguntas de investigación e hipótesis» | 2026-10-03 |
| D0b | Frecuencia y alcance del universo | Diario con el universo actual / diario con universo ampliado / diario + 1h | Diario, ampliado | ✅ Diario, universo ampliado | 2026-10-03 |
| D0c | Alcance de OE4 | Condicional / excluir / obligatorio | Condicional | ✅ Se diseña y queda marcado como condicional | 2026-10-03 |
| D0d | Orden de las secciones S1 y S2 | Mantener el de la plantilla / preguntas antes que datos | Preguntas antes que datos | ✅ S2 (preguntas) antes que S1 (datos); los IDs S1/S2 se conservan | 2026-10-04 |
| D0e | Declaración del enfoque de la investigación | Párrafo en la introducción del capítulo / solo en el resumen | Una frase en la introducción del capítulo | ✅ Solo en el resumen (abstract); queda un comentario en `methodology.qmd` | 2026-10-04 |
| D1 | Universo concreto | ~30 componentes del DJIA + índice / ETF sectoriales / mezcla | 30 componentes del DJIA + ^DJI; el sesgo de supervivencia se declara como limitación | ✅ Revisada: todos los miembros del S&P 500 entre 1996-01-02 y la fecha de corte, generados en `experiments/config/universe.json` por `00_universe.ipynb` desde fja05680/sp500 (*commit* a2430f2, más los cambios del 2026-09-21), solo con las empresas cuyo histórico se puede obtener en Yahoo; las demás quedan en la sección `excluded` para medir el sesgo. Universo de cada periodo como @fischer2018deep (2026-10-06): los miembros del índice en la fecha de corte del entrenamiento, entrenados con su historia dentro de la ventana de entrenamiento, también la anterior a su alta (750 sesiones, como @fischer2018deep; D10), y probados en el periodo siguiente aunque salgan del índice, hasta que dejan de cotizar (`stock_selection` en `settings.toml`). Frecuencia diaria, sin el índice. Sustituye a la decisión inicial (503 componentes vigentes) | 2026-10-06 |
| D2 | Periodo de la muestra | Inicio en 2000 / máximo común / otro | 2000-01-01 → última sesión disponible (cubre 2000–02, 2008, 2020 y 2022) | ✅ Del dato más antiguo disponible (histórico completo de cada empresa, no desde su entrada en el índice) a la fecha de corte 2026-09-30. Inicio efectivo: 1962-01-02 | 2026-10-04 |
| D3 | Modelo conjunto o por activo | Conjunto / por activo | Conjunto, con *features* normalizadas por activo | ✅ Un único modelo entrenado con todos los valores, con ventanas de entrada de 240 sesiones, como en la implementación de @fischer2018deep | 2026-10-04 |
| D4 | *Features* y normalización | Solo retornos (como @fischer2018deep) / OHLCV + indicadores técnicos · normalización global con media y desviación del entrenamiento (como @fischer2018deep) o por activo | Retornos logarítmicos retardados, volatilidad realizada, volumen relativo; ventana ya fijada en D3 (240 sesiones) | ✅ Solo retornos, como @fischer2018deep: la LSTM recibe las últimas 240 rentabilidades diarias simples de cada valor y el modelo de control, 31 rentabilidades acumuladas (1–20, 40, 60 … 240 sesiones, como Krauss et al., 2017). Normalización global con la media y la desviación típica del entrenamiento de cada periodo (`[features]` en `settings.toml`) | 2026-10-08 |
| D5 | Parámetros de la triple barrera | h, k↑, k↓, estimador de σₜ | σₜ por EWMA; (h, k) fijados tras T3.2 | ⬜ | |
| D6 | Regla de *trading* | Largo/corto/fuera · solo largo/fuera | +1 largo, −1 corto, 0 o abstención fuera del mercado | ✅ +1 largo, −1 corto, 0 o abstención fuera del mercado (`[trading]` en `settings.toml`) | 2026-10-08 |
| D7 | Modelo de costes | Comisión + *slippage* (pb por lado) | 5 pb + 5 pb por lado, con análisis de sensibilidad | ✅ 5 pb de comisión + 5 pb de *slippage* por lado (`[trading]`), con análisis de sensibilidad cuyos niveles se fijan al redactar S4 | 2026-10-08 |
| D8 | Política de hiperparámetros | Ajustar por configuración / ajustar una vez y fijar | Ajustar sobre L0 en validación y fijar para toda la escalera; umbral de abstención elegido en validación | ✅ Ajustar sobre L0 una vez y fijar para toda la escalera, con datos anteriores a la primera prueba: entrenamiento de las primeras 500 sesiones y validación en las 250 siguientes del periodo 1 (`[tuning]`); el umbral de abstención se elige también en validación | 2026-10-08 |
| D9 | Número de semillas | 3 / 5 / 10 | 5 (se confirma tras el piloto, T5.2) | ⬜ | |
| D10 | Esquema de validación | *Walk-forward* purgado / CPCV · ventana de entrenamiento fija (750 sesiones, como @fischer2018deep) o expansiva | *Walk-forward* expansivo, reentrenamiento anual, prueba de 1 año, purga + embargo de h sesiones | ✅ Ventana de entrenamiento fija de 750 sesiones, prueba de 250 y avance de 250, como @fischer2018deep (31 periodos desde 1996), con *walk-forward* purgado: se purgan las observaciones cuya etiqueta (hasta t1) llega a la prueba y no hay embargo, porque el entrenamiento nunca es posterior a la prueba (`[validation]`) | 2026-10-08 |
| D11 | Definición de régimen (OE7) | Media móvil de 200 días + terciles de volatilidad / Hamilton | Media móvil de 200 días (alcista/bajista) × terciles de volatilidad | ✅ Media móvil de 200 días (alcista/bajista) × terciles de volatilidad (`[regime]`); queda por fijar qué serie hace de índice (T4.3) | 2026-10-08 |
| D12 | Contrastes estadísticos | DM, PT, MCS, contraste de realidad, DSR, PBO, τ de Kendall | DM + PT + MCS + DSR (N = n.º de configuraciones) + PBO; τ de Kendall para OE8 | ✅ DM + PT + MCS + DSR (N = n.º de configuraciones) + PBO; τ de Kendall para OE8 | 2026-10-08 |
| D13 | *Go/no-go* de OE4 | Ejecutar / aplazar a trabajo futuro | Se decide tras el piloto (T5.2) | ⬜ | |

---

## 3. Tareas

### Fase 0: decisiones
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T0.1 | Crear este fichero de seguimiento | R | — | — | ✅ | |
| T0.2 | Cerrar D1–D4 (datos y modelo) | D | S1, S3 | — | ✅ | D4 cerrada el 2026-10-08 |
| T0.3 | Cerrar D6–D8, D10–D12 (protocolo) | D | S3–S5 | — | ✅ | Cerradas el 2026-10-08; D5, D9 y D13 se cierran con resultados |

### Fase 1: redacción inmediata (en paralelo a la Fase 2)
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T1.1 | Esqueleto de `methodology.qmd`: encabezado, introducción y anclas | R | Todas | — | ✅ | Secciones S1 y S3–S5 con comentario de pendiente (no se renderiza) |
| T1.2 | Redactar S2 (preguntas e hipótesis H1–H6) | R | S2 | T1.1 | ✅ | P1–P6, H1–H6 (H3a/H3b) y `@tbl-preguntas`; pendiente de revisión del autor |
| T1.3 | Pasada de estilo (`tfm-language`) y siglas nuevas en el anexo | R | S2 | T1.2 | ✅ | `check_acronyms.py` sin errores; sin siglas nuevas; `quarto render` sin avisos |

### Fase 2: datos
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T2.1 | Ampliar el universo en el downloader y el notebook; quitar DIA | C | S1 | T2.6 | ✅ | `01_download_market_data.ipynb` descarga los tickers válidos de `config/universe.json`: 633 en `data/raw/` (503 actuales y 130 antiguos, 558 MB); 0 errores en los actuales; workflow solo manual |
| T2.2 | Carga, limpieza, universo por periodo (Fischer y Krauss) y alineación de calendario | C | S1 | T2.5 | ✅ | Carga y limpieza en `lib/market_data.py` sobre la muestra validada, `config/sample.json` (626 valores): histórico completo de cada valor dentro de su propio rango de cotización, sin las filas con precios nulos o no positivos, en un calendario común (NaN fuera del rango). El universo de cada periodo (@fischer2018deep: miembros en la fecha de corte según `config/universe.json`, entrenados con sus últimas 750 sesiones y probados en las 250 siguientes hasta que dejan de cotizar) se calcula al cargar con `[validation]` de `settings.toml` (31 periodos, `03_eda.ipynb`): sin fichero intermedio ni `data/processed/`, que duplicaría los mismos datos. El cálculo pasa a `lib/` cuando lo use un segundo notebook (T3.1 o T4.1) |
| T2.3 | `experiments/03_eda.ipynb`: análisis exploratorio con tablas y figuras | C | S1 | T2.5 | ✅ | Corregido el 2026-10-05 sobre la muestra validada (626 valores); la tabla de pertenencia pasa a `02_data_validation.ipynb` y la sustituye `tbl-eda-cobertura`. Desde el 2026-10-07 lee `config/sample.json` sin volver a validar; la revisión de calidad pasa a `02` y aquí queda `tbl-eda-retornos-nulos`. Salidas etiquetadas (`tbl-eda-*`, `fig-eda-*`), insertables con `{{< embed ../experiments/03_eda.ipynb#… >}}` |
| T2.4 | Redactar S1 | R | S1 | T2.3 | ✅ | Borrador en `content/_sections/methodology/data.qmd`, pendiente de revisión del autor: población y universo, periodo y fuente, preprocesado y validación, universo por periodo (@fischer2018deep, `fig-split-periodos`, que desde el 2026-10-11 está en `04_data_split.ipynb`), descripción estadística y sesgo residual; 7 salidas del EDA con `embed`; `check_acronyms.py` sin errores y `quarto render` sin avisos |
| T2.5 | `experiments/02_data_validation.ipynb`: calidad de las series | C | S1 | T2.1 | ✅ | Revisado el 2026-10-06: solo reglas de calidad sobre los tickers del universo (datos dentro de sus ventanas, 7 series cortas, ninguna corrupta; umbrales en `settings.toml`) y la liquidez como comprobación de seguridad (`fig-val-liquidez`, `tbl-val-liquidez`: CAL, BCO, NC y TKR, empresas reales poco negociadas entonces). Las decisiones sobre el universo pasan a T2.6. Desde el 2026-10-07 registra también las incidencias de calidad (`tbl-val-calidad`, antes en el EDA) y escribe la muestra en `config/sample.json` (626 valores y 7 descartes con su motivo) |
| T2.6 | `experiments/00_universe.ipynb`: generar el universo desde la fuente | C | S1 | D1 | ✅ | Composición del fichero «(Updated)» y sufijos de baja del original para separar empresas que compartieron ticker; disponibilidad en Yahoo con caché (`.cache/yahoo_availability.json`); 28 cambios de ticker de `[universe.renames]` comprobados; `universe.json` determinista con `tickers` (633) y `excluded` (594, con motivo); `tbl-uni-*` y `fig-uni-supervivencia` |

### Fase 3: etiquetado y variables
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T3.0 | Dependencias de ML en `pyproject.toml` y renombrar el paquete | C | S3 | — | ✅ | Paquete `tfm`; torch 2.14.1 (MPS disponible), xgboost 3.4.1, scikit-learn 1.9.1, arch 8.0.0 y statsmodels 0.15.0 |
| T3.1 | `labels.py` (signo y triple barrera) y `features.py` | C | S3 | T2.2, D4 | ✅ | `lib/labels.py` (σₜ por EWMA, signo y triple barrera con `label`, `t1` y `ret`) y `lib/features.py` (secuencias de la LSTM, 31 rentabilidades acumuladas y escalado global); 17 pruebas sintéticas en `experiments/tests/` (`uv run pytest`). Empates en la clase 0 y última sesión como barrera vertical si el valor deja de cotizar. Prueba con datos reales: 48,3 % de positivos del signo a 1 sesión; secuencias de un periodo, 0,45 GB |
| T3.2 | Sensibilidad del equilibrio de clases frente a (h, k) | C | S3 | T3.1 | 🔄 | Análisis hecho en `05_labels.ipynb` con los datos de ajuste (entrenamiento y validación del periodo 1, de 1993 a 1995, etiquetas recortadas en el corte), con las pruebas solo como comprobación de estabilidad (malla h ∈ {1, 5, 10, 20} × k ∈ {0,25 … 2}, λ ∈ {0,90, 0,94, 0,97, 0,98}; `tbl-lab-signo`, `tbl-lab-clases`, `fig-lab-malla`, `tbl-lab-tramos`, `tbl-lab-lambda`). Falta que el autor decida D5 con esos resultados |
| T3.3 | `backtest.py`: regla de *trading*, costes, métricas económicas | C | S3 | D6, D7 | ⬜ | |
| T3.4 | Redactar S3 | R | S3 | T3.2, T3.3 | ⬜ | |

### Fase 4: protocolo
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T4.1 | `validation.py`: *walk-forward* purgado con embargo | C | S5 | T3.1, D10 | ✅ | En `lib/periods.py` en lugar de un `validation.py`: ventanas de entrenamiento y prueba, división de ajuste (500 + 250 sesiones del periodo 1), máscara de observaciones y purga con t1 (embargo 0, D10); 9 pruebas en `tests/test_periods.py`, entre ellas que ningún [t, τₜ] de lo que queda llega a la prueba. Se explica y visualiza en `04_data_split.ipynb` (`tbl-split-periodos`, `fig-split-periodos`, `fig-split-universo`, `tbl-split-ajuste`, `fig-split-ajuste`, `fig-split-purga`, `tbl-split-purga`) |
| T4.2 | `stats.py`: DSR, DM, PT, τ de Kendall (y MCS/PBO) | C | S5 | D12 | ⬜ | Probar con datos sintéticos |
| T4.3 | Etiquetado de regímenes | C | S5 | T2.2, D11 | ⬜ | |
| T4.4 | Redactar S5 | R | S5 | T4.1–T4.3 | ⬜ | |

### Fase 5: piloto y diseño
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T5.1 | `models.py`: LSTM y XGBoost | C | S4 | T3.0, T3.1 | ⬜ | |
| T5.2 | Piloto: L0 sobre un *fold* → estimar el coste total | C | S4 | T5.1, T4.1, D8 | ⬜ | Cierra D9 y D13 |
| T5.3 | Tabla final de configuraciones (N para el DSR) | D | S4 | T5.2 | ⬜ | |
| T5.4 | Redactar S4 | R | S4 | T5.3 | ⬜ | |

### Fase 6: cierre
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T6.1 | Coherencia con `@tbl-sintesis` y OE1–OE8 | R | Todas | T2.4, T3.4, T4.4, T5.4 | ⬜ | |
| T6.2 | Pasada de estilo, comprobación de siglas y `quarto render` | R | Todas | T6.1 | ⬜ | |

### Borrador de la matriz de configuraciones (se cierra en T5.3)
- **LSTM:** L0 línea base (signo + entropía cruzada) → L1 +triple barrera → L2 +pérdida ponderada → L3a +umbral posterior (sobre L2, sin reentrenar) / L3b +*SelectiveNet* → [L4 +adaptación, condicional].
- **Ablaciones inversas (LSTM):** completo −TB (reproduce el planteamiento de Chalkidis y responde a H3b), completo −pérdida, completo −abstención (= L2).
- **GBM (control):** G0 → G1 +TB → G2 +pesos → G3 +umbral; inversas −TB y −pesos.
- Total aproximado: 14 configuraciones × 5 semillas × n.º de *folds*.

---

## 4. Grafo de dependencias

```mermaid
flowchart LR
  subgraph F0[Fase 0 · Decisiones]
    D14[D1–D4 datos/modelo ✅]
    DP[D6–D8, D10–D12 protocolo]
  end
  subgraph F1[Fase 1 · Redacción]
    T11[T1.1 esqueleto] --> T12[T1.2 S2] --> T13[T1.3 estilo]
  end
  subgraph F2[Fase 2 · Datos]
    T26[T2.6 universo] --> T21[T2.1 descarga] --> T25[T2.5 validación] --> T22[T2.2 carga/limpieza]
    T25 --> T23[T2.3 EDA] --> T24[T2.4 S1]
  end
  subgraph F3[Fase 3 · Etiquetado]
    T30[T3.0 deps] 
    T31[T3.1 labels/features] --> T32[T3.2 sensibilidad h,k]
    T33[T3.3 backtest]
    T32 --> T34[T3.4 S3]
    T33 --> T34
  end
  subgraph F4[Fase 4 · Protocolo]
    T41[T4.1 walk-forward] --> T44[T4.4 S5]
    T42[T4.2 stats] --> T44
    T43[T4.3 regímenes] --> T44
  end
  subgraph F5[Fase 5 · Piloto]
    T51[T5.1 modelos] --> T52[T5.2 piloto] --> T53[T5.3 configuraciones] --> T54[T5.4 S4]
  end
  D14 --> T21
  T22 --> T31
  T22 --> T43
  DP --> T33
  DP --> T41
  DP --> T42
  T31 --> T41
  T30 --> T51
  T31 --> T51
  T41 --> T52
  T24 --> T61[T6 cierre]
  T34 --> T61
  T44 --> T61
  T54 --> T61
```

**Ruta crítica:** Fase 0 → T2.6 → T2.1 → T2.5 → T2.2 → T3.1 → T4.1 → T5.2 → T5.3 → T5.4 → T6. La Fase 1 no depende de nada.

---

## 5. Bloqueos y riesgos abiertos

| Abierto | Bloqueo / riesgo | Afecta a | Se desbloquea con | Estado |
|---|---|---|---|---|
| 2026-10-03 | Coste de cómputo desconocido (configuraciones × semillas × *folds*) | D9, D13, S4 | Piloto T5.2 | ⬜ |
| 2026-10-03 | Sesgo de supervivencia: elegir el universo con la composición actual deja fuera a las empresas que quebraron o salieron del índice | S1, conclusiones | Mitigado en parte: el universo incluye a los antiguos miembros con histórico obtenible y cada periodo usa los miembros en la fecha de corte del entrenamiento, como @fischer2018deep. Medido en `00_universe.ipynb` (`fig-uni-supervivencia`, `tbl-uni-cobertura`) y en el EDA (`tbl-eda-cobertura`, `tbl-eda-ventanas`): de los miembros de cada día tienen datos válidos el 41,7 % en 1996–2000 y el 95,8 % en 2021–2026; faltan sobre todo las empresas deslistadas antes de 2019 (compras). Se declara como limitación | ⬜ |
| 2026-10-03 | El workflow semanal podría romperse al ampliar el universo | T2.1 | Se quita la ejecución semanal: la muestra tiene fecha de corte fija | ✅ |
| 2026-10-03 | Definir los pesos para la inversa «−TB» (retorno a horizonte h en lugar del retorno hasta la primera barrera) | S3, S4 | Fijarlo al redactar S3 | ⬜ |
| 2026-10-04 | Retornos nulos frecuentes antes de la decimalización de 2001 (17,7 % de las sesiones antes de 1996 y 6,8 % en 1996–2001, el tramo con fechas de predicción, frente al 1,05 % después): empates en el etiquetado por signo y pocos valores en los periodos antiguos | D3, D5, D10, T3.1 | Decidir regla de empates e inicio efectivo del entrenamiento. Hecho: empates en la clase 0, como `@eq-signo` (2026-10-08), y ventana fija de 750 sesiones (D10); el desequilibrio que causan se mide en T3.2 | ✅ |
| 2026-10-04 | `data/raw/` ocupa 558 MB (633 tickers, tras quitar los 132 CSV de tickers fuera del universo): el primer *push* es grande | Repositorio | *Push* manual del usuario; comprobar límites de GitHub | ⬜ |
| 2026-10-10 | Hiperparámetros ajustados con datos de 1993–1995 (periodo 1): pocos valores con datos y muchos retornos nulos antes de la decimalización, y distintos del régimen posterior | S4 | Comprobar la estabilidad de los hiperparámetros en el piloto (T5.2) | ⬜ |
| 2026-10-05 | Datos de otra entidad que pasan la regla de reutilización (la empresa que usa hoy el ticker ya cotizaba durante la ventana: AIT, FCN, CCU, WEN, MD…) y cambios de ticker sin fusionar en `config/universe.json` (BK→BNY, UTX→RTX, FI→FISV…): contaminan el EDA y, en T2.2, meterían precios ajenos o dejarían fuera a miembros reales | S1, T2.2, T2.3 | Resuelto en T2.5: 13 series excluidas y 21 cambios de ticker fusionados, por decisión del autor | ✅ |
| 2026-10-06 | Fusiones en las que el comprador se quedó con el ticker del absorbido (J.P. Morgan, BankAmerica, Wells Fargo, AT&T, Honeywell, Chubb, Johnson Controls, Prologis, U.S. Bancorp…): la fuente marca al absorbido como deslistado y no recoge al comprador antes de la fusión con ningún ticker (NationsBank, Norwest, SBC, AlliedSignal…), así que esas empresas faltan en sus primeros años aunque Yahoo tenga su histórico con el ticker actual | S1, T2.2 | Decisión del autor (2026-10-06): se declara como limitación en S1 y en las conclusiones, sin añadir ventanas a mano | ✅ |
| 2026-10-04 | Las fechas de corte (y por tanto los periodos de prueba) empiezan en 1996, porque las ventanas de `config/universe.json` no cubren fechas anteriores; el entrenamiento del primer periodo sí puede usar historia previa de los miembros en el corte si la ventana de entrenamiento la cubre | D2, D10 | Resuelto con la ventana de D10: primer corte el 1996-01-02, con entrenamiento desde 1993-01-14 (750 sesiones); 31 periodos de prueba anuales | ✅ |

---

## 6. Bitácora

- **2026-10-03:** Revisado el índice tentativo frente a los capítulos 1–3. La sección 2 se convierte en «Preguntas de investigación e hipótesis»; a S3, S4 y S5 les faltaban *features*, regla de *trading*, costes, modelo de control GBM, lateral frente a abstención, regímenes y comparación de rankings. Decisiones D0a–D0c cerradas. Se crea este fichero de seguimiento.
- **2026-10-03:** Seguimiento automatizado: `CLAUDE.md` con las reglas de actualización y *hook* `SessionStart` que resume el estado al abrir cada sesión.
- **2026-10-03:** Fase 1 completada: esqueleto de `methodology.qmd` con todas las anclas, introducción del capítulo y S2 (seis preguntas, hipótesis H1–H6 y `@tbl-preguntas`). S2 evita términos aún no decididos (contrastes concretos, nombres de configuraciones) y remite a S4 y S5. Sin siglas nuevas.
- **2026-10-04:** Decisiones D0d y D0e cerradas: S2 (preguntas) pasa delante de S1 (datos) en `methodology.qmd`, con la introducción del capítulo ajustada; el enfoque de la investigación se declarará en el resumen, y queda anotado con un comentario no renderizado en el capítulo.
- **2026-10-04:** D1 y D2 cerradas por el autor: componentes vigentes del S&P 500 en diario, sin el índice, con el histórico completo de cada empresa hasta el corte del 2026-09-30. El notebook de descarga lleva la lista fija de 503 tickers; se han descargado todos (448 MB) y se han eliminado ^DJI, DIA y los datos intradía. El workflow de datos pasa a ser solo manual. Nuevo `experiments/eda.ipynb` (T2.3): universo, calidad, sesgo de supervivencia, índice equiponderado, estadística descriptiva y contrastes, colas, autocorrelación, volatilidad, señal frente a ruido por horizonte y correlaciones. Sus 12 salidas se insertan en el capítulo con `embed`, probado con un render. Hallazgo: los retornos nulos antes de 2001 (nuevo riesgo). Dependencias añadidas: matplotlib, scipy, statsmodels.
- **2026-10-04:** D3 cerrada por el autor: un único modelo con todos los valores y ventanas de entrada de 240 sesiones, siguiendo la implementación de @fischer2018deep. D4 queda reducida a las variables de entrada y a la normalización (global, como Fischer y Krauss, o por activo).
- **2026-10-04:** D1 revisada por el autor para mitigar el sesgo de supervivencia. El universo son todos los miembros del S&P 500 desde 1996, configurados a mano en `experiments/config.json`: cada ticker con sus ventanas de pertenencia, generadas una vez desde fja05680/sp500 (*commit* a2430f2) más los cambios del 2026-09-21. El código ya no descarga nada de GitHub: se elimina el `lib/universe.py` que había añadido otro agente y se conserva su `NoDataError` (no se reintentan los tickers sin datos; en los antiguos miembros se registran como `NO DISPONIBLE` y no hacen fallar el workflow). Los datos descargados pasan a `data/raw/` (lo procesado irá a `data/processed/`); workflow y README ajustados. Descarga: 765 (503 actuales + 262 antiguos) de 1.205 tickers con datos y 440 antiguos miembros no disponibles. El EDA queda sin adaptar por indicación del autor.
- **2026-10-05:** EDA adaptado al universo histórico. Por decisión del autor, describe el histórico completo de cada valor (no solo sus periodos en el índice), contando cada valor solo dentro de su propio rango de cotización; la pertenencia se usa en el apartado de sesgo, que ahora explica selección con información del futuro, supervivencia antes de 1996 y antiguos miembros sin datos. Muestra: 640 valores (500 actuales y 140 antiguos) desde 1962; se descartan 115 tickers reutilizados, 7 series cortas (entre ellas EA, AVB y EQR, de las que Yahoo solo conserva uno o dos días) y 3 corruptas (MCIC, CPWR, EP). Nueva `tbl-eda-pertenencia` (13 salidas etiquetadas); `fig-eda-supervivencia` rehecha. Las cifras de ruido apenas cambian (curtosis mediana 13,4; autocorrelación del valor absoluto 0,23; correlación mediana 0,27). Para los modelos se sigue a Fischer y Krauss: miembros del índice en la fecha de predicción, ventana de 240 sesiones aunque sea anterior al alta.
- **2026-10-05:** Configuración común de los experimentos en `experiments/config/`: `settings.toml` guarda las decisiones cerradas que usa el código (frecuencia y proveedor, fecha de corte 2026-09-30, ventana de entrada de 240 sesiones), con un comentario por decisión; `universe.json` es el antiguo `experiments/config.json` (tickers y ventanas de pertenencia). Los notebooks leen ambos ficheros y ya no citan identificadores del seguimiento.
- **2026-10-05:** Episodios sombreados en las figuras temporales del EDA, revisados por el autor: se quita «Inflación y tipos» (2022) y se añaden la guerra de Ucrania (invasión del 24-02-2022 al mínimo del 08-03-2022) y la guerra arancelaria de EE. UU. (máximo del 19-02-2025 al mínimo del 08-04-2025). Los demás siguen de máximo a mínimo del S&P 500.
- **2026-10-05:** Revisión a fondo del EDA. Hallazgos: unas 15 series de antiguos miembros con datos de otra entidad o cotizaciones residuales (la regla de reutilización solo detecta los casos sin solapamiento; el filtro de saltos ×3 solo atrapa CPWR, EP y MCIC), cambios de ticker de una misma empresa sin fusionar en `universe.json` (sus ventanas cuentan como «sin datos»), inicio de «Puntocom» en el máximo del NASDAQ y no del S&P 500, y varias frases que no cuadran con los cálculos (Ljung-Box, estacionariedad, triple barrera como decisión cerrada, retornos nulos: 7,0 % en 1996–2001 frente al 14,7 % de todo el periodo anterior a 2001). Por decisión del autor: notebooks numerados por orden de ejecución (`00_download_market_data`, `01_data_validation`, `02_eda`; workflow y README actualizados) y nuevo `01_data_validation.ipynb` (T2.5) con las reglas automáticas, un criterio de liquidez razonado (volumen mediano en dólares dentro de la ventana; los miembros actuales nunca bajan de 11,7 M$) y los candidatos a cambio de ticker. Las exclusiones se fijarán en `settings.toml` tras la revisión del autor. Funciones de carga comunes en `experiments/lib/market_data.py`.
- **2026-10-05:** Decisiones del autor sobre T2.5: se excluyen 13 series con datos de otra entidad (AIT, BBT, CCU, CSR, FCN, GENZ, GR, KG, MD, SII, SNT, SUN, WEN), se conservan BCO, CAL, NC y TKR, y se fusionan 21 cambios de ticker en `universe.json` (FI→FISV, BK→BNY, MMC→MRSH, BLL→BALL, UTX→RTX, BHGE→BKR, JEC→J, HRS→LHX, TMK→GL, MYL→VTRS, WLTW→WTW, CTL→LUMN, DWDP→DD, HCP→PEAK→DOC, SYMC→NLOK→GEN, CBS→VIAC→PARA→PSKY, DISCA→WBD; quedan sin fusionar DISCK y KORS). Reglas y listas en `settings.toml` (`min_sessions`, `max_jumps`, `dollar_volume_threshold`, `[data.excluded]`, `[data.kept]`). EDA corregido: lee la configuración y `lib/market_data.py`, «Puntocom» desde el máximo del S&P 500 (2000-03-24), cobertura contada solo con valores válidos (`tbl-eda-cobertura`), retornos nulos en tres periodos y textos de Ljung-Box, volatilidad, triple barrera y correlación revisados. Muestra: 626 valores (500 actuales y 126 antiguos); las cifras de ruido apenas cambian (curtosis mediana 13,4; autocorrelación del valor absoluto 0,231; correlación mediana 0,27). El CSV de PARA queda fuera del universo y no se usa.
- **2026-10-06:** Universo generado por un notebook nuevo, `00_universe.ipynb` (T2.6), en lugar de mantenerse a mano. Lee la composición histórica de fja05680/sp500 fijada en un *commit* (copia en `.cache/sp500/`): el fichero «(Updated)» da las fechas y el original, hasta 2019, marca a las empresas deslistadas con el mes de la baja, lo que identifica sin heurísticas los tickers que hoy usa otra empresa (reproduce exactamente las 13 exclusiones manuales de otra entidad y las 3 series corruptas). Solo entran las empresas con histórico en Yahoo (consulta única con caché en `.cache/yahoo_availability.json`); los 28 cambios de ticker de `[universe.renames]` se comprueban (BBT→TFC añadido: BB&T no era otra entidad). `universe.json` tiene ahora `tickers` (633 válidos) y `excluded` (594, con el motivo), y se escribe de forma determinista. Se quitan `[data.excluded]` y `[data.kept]` de `settings.toml`; `02_data_validation.ipynb` se queda con las reglas de calidad y la liquidez como comprobación; el EDA cuenta los miembros del índice con las dos secciones. Notebooks renumerados: `00_universe`, `01_download_market_data`, `02_data_validation`, `03_eda`. La muestra no cambia (626 valores); la cobertura de 1996–2000 baja al 41,7 % porque JPM, BAC, WFC y otros ya no heredan las ventanas de la empresa absorbida (nuevo riesgo). Quedan en `data/raw/` 131 CSV de tickers fuera del universo, que no se usan.
- **2026-10-06:** Por indicación del autor, `00_universe.ipynb` explica el universo con una sola regla (una empresa es válida si el histórico de Yahoo con su ticker es el suyo; pruebas: deslistada, sin datos, datos de otra empresa) y lleva su código dentro: `experiments/lib/` queda solo para código que usan varios notebooks (`data_downloader.py`, `market_data.py`). El universo generado no cambia.
- **2026-10-06:** Decisiones del autor: los compradores que se quedaron con el ticker del absorbido (NationsBank→BAC, Norwest→WFC…) se declaran como limitación, sin añadir a mano su pertenencia anterior a la fusión; se borran de `data/raw/` los 132 CSV de tickers fuera del universo (quedan 633, 558 MB). `02_data_validation.ipynb` vuelto a ejecutar.
- **2026-10-06:** `00_universe.ipynb` explica qué es una ventana de pertenencia, por qué importa (la lista de empresas se hace sabiendo cómo acabaron) y cómo mitiga el sesgo (en cada fecha solo se predice sobre los miembros de ese día). Nueva `tbl-eda-ventanas` en el EDA con la evidencia: desde 1996, los mismos valores rinden un 17,4 % anual antes de entrar en el índice frente al 7,5 % dentro y el 8,1 % después de salir. Pendiente de decisión del autor: filtrar por pertenencia entrenamiento y prueba (como ahora en D1 y T2.2), solo la prueba, o ninguno.
- **2026-10-06:** Por decisión del autor, el universo de cada periodo sigue a @fischer2018deep (apartado 3.1, comprobado en el artículo): los miembros del índice el último día del entrenamiento, que se entrenan con toda su historia disponible (también la previa a su alta) y se prueban en el periodo siguiente aunque salgan del índice, hasta que dejan de cotizar. Sustituye al filtro diario por fecha de predicción: aprovecha más historia y no usa empresas cuya entrada solo se conoce después. D1, T2.2 y el riesgo de las fechas de 1996 actualizados; nueva clave `stock_selection` en `[model]` de `settings.toml`; textos de `00_universe.ipynb` (ejemplo con corte el 30-12-2011) y del EDA ajustados.
- **2026-10-07:** Corrección tras releer @fischer2018deep (apartados 2.1 y 3.1, notas 2 y 3): el entrenamiento de cada periodo usa la historia de los miembros en la fecha de corte **dentro del periodo de entrenamiento** (750 sesiones en el artículo), no toda su historia anterior; si es fija o expansiva lo decide D10 (añadido a sus opciones). Repaso de coherencia en `00_universe.ipynb`, `03_eda.ipynb`, `settings.toml`, `lib/market_data.py` y este fichero: resumen, D1, T2.1 (cifras de la descarga actual), T2.2 (nombre y nota) y riesgos de supervivencia (texto antiguo mezclado) y de 1996.
- **2026-10-07:** Se quita la duplicidad entre la validación y el EDA. `02_data_validation.ipynb` escribe la muestra validada en `config/sample.json` (fichero aparte de `universe.json`: lo genera otro paso, posterior a la descarga) y pasa a registrar las incidencias de calidad (`tbl-val-calidad`). `03_eda.ipynb` lee esa muestra sin volver a aplicar las reglas (comprueba que se generó con la configuración actual); su apartado 2 pasa a «Retornos nulos y decimalización» (`tbl-eda-retornos-nulos`). `membership_table` y `screen` pasan de `lib/market_data.py` a `02`, su único usuario. Cifras sin cambios: 626 valores, cobertura del 41,7 % al 95,8 %, retornos nulos 17,7 / 6,8 / 1,05 %.
- **2026-10-07:** Las tablas de los notebooks (`00`, `02` y `03`) se generan con `DataFrame.to_markdown` (nueva dependencia: tabulate); `md_table` queda como envoltorio de dos líneas. `tbl-eda-universo` empieza por el total del universo: 1.227 empresas (las 1.255 de la fuente con los 28 cambios de ticker fusionados), de las que se descartan 594 y quedan 633 tickers válidos y 626 valores analizados. En el EDA, el mínimo de sesiones comunes de la correlación pasa a `MIN_COMMON_SESSIONS`, distinto de la regla de validación.
- **2026-10-07:** D10, parte de la ventana, decidida por el autor: ventana de entrenamiento fija de 750 sesiones, prueba de 250 y avance de 250, como @fischer2018deep (31 periodos; el primero con corte el 1996-01-02 y entrenamiento desde 1993-01-14). Motivo: limita la historia anterior al alta (17,4 % anual frente al 7,5 % dentro del índice) y saca pronto los retornos nulos de antes de 2001. Nueva sección `[validation]` en `settings.toml`; textos de `00_universe.ipynb`, `03_eda.ipynb` y este fichero ajustados (ya no «la longitud la fija el esquema de validación»). Nueva `fig-eda-periodos` en el EDA (periodos y ejemplo con AAPL, CRM, NYT y NFLX). Redactado el borrador de S1 (T2.4) en `content/_sections/methodology/data.qmd`, con fuentes en notas al pie y siete salidas del EDA insertadas; etiquetas de `tbl-eda-universo` acortadas para que el PDF no parta los valores.
- **2026-10-08:** T2.2 cerrada por decisión del autor sin escribir `data/processed/` ni un manifiesto de periodos: la limpieza se hace al cargar y el universo de cada periodo se deriva en pocas líneas del calendario, `universe.json`, `sample.json` y `[validation]`, así que guardarlo duplicaría información. `data/processed/` queda para las *features* y etiquetas de T3.1 si conviene guardarlas en caché. Comprobado que la regla de 252 sesiones no quita valores a ningún periodo: las escisiones recientes descartadas (Q, SOLS, FDXF y HONA) entran en el índice después del último corte (21-10-2025). Fase 2 completada; siguiente: D4 y T3.0/T3.1.
- **2026-10-08:** D4 cerrada por el autor: entradas solo de retornos y normalización global, como @fischer2018deep, para que la línea base sea una réplica del artículo y las hipótesis midan solo el etiquetado, la pérdida y la abstención. La LSTM usa rentabilidades simples, como el artículo; el modelo de control, las 31 rentabilidades acumuladas de Krauss et al. (2017). Valores en `[features]` de `settings.toml`; las implicaciones de `03_eda.ipynb` recogen la decisión. T3.0 hecha: paquete renombrado a `tfm` y dependencias de ML añadidas (torch con MPS disponible). T0.2 cerrada. Siguiente: T3.1.
- **2026-10-08:** T3.1 hecha. Decisiones del autor: la línea base usa el signo del retorno, como OE1 y `@eq-signo` (no la mediana transversal de @fischer2018deep, diferencia que se declara en S3); los empates (r = 0) van a la clase 0; si un valor deja de cotizar antes de t+h, su última sesión hace de barrera vertical (lateral en la triple barrera, retorno hasta esa sesión en el signo). Código solo en `lib/` (`labels.py` y `features.py`), probado con pytest sobre series sintéticas (17 pruebas). Prueba con datos reales: 48,3 % de positivos del signo a 1 sesión; con h = 10 y k = 1 (valores provisionales) solo el 3,5 % de las etiquetas es lateral, lo que anticipa que T3.2 necesitará barreras más anchas o h mayor. Siguiente: T3.2.
- **2026-10-10:** Cerradas por el autor las decisiones del protocolo (T0.3), todas con la opción propuesta: regla de *trading* largo/corto/fuera (D6); costes de 5 pb de comisión y 5 pb de *slippage* por lado, con análisis de sensibilidad (D7); hiperparámetros ajustados una vez sobre L0 y fijados para toda la escalera, con datos anteriores a la primera prueba (D8); *walk-forward* purgado con t1 y sin embargo (D10); régimen por media móvil de 200 días × terciles de volatilidad (D11); contrastes DM + PT + MCS + DSR + PBO y τ de Kendall (D12). Valores de D6, D7, D8, D10 y D11 en `settings.toml` (`[trading]`, `[tuning]`, `[validation]`, `[regime]`). Pendiente de detalle: niveles del análisis de sensibilidad de costes y serie que hace de índice para el régimen. Se añade el riesgo de ajustar con datos de 1993–1995. Desbloquea T3.3, T4.1, T4.2 y T4.3; S3 ya solo espera a D5 (T3.2).
- **2026-10-10:** T3.2 en curso. El autor decide que h salga del análisis, y no fijarlo a 1 sesión: a 1 sesión, con cierres diarios, la triple barrera se reduce a un umbral sobre el retorno del día y no se podría contrastar el efecto del recorrido. `04_labels.ipynb` mide la malla h ∈ {1, 5, 10, 20} × k ∈ {0,25; 0,5; 1; 1,5; 2} sobre las observaciones del estudio (miembros en cada corte, del inicio del entrenamiento al final de la prueba): con k = 1, la clase lateral es el 72,5 % a h = 1, el 16,0 % a h = 5, el 3,2 % a h = 10 y el 0,3 % a h = 20; es estable entre tramos de fechas y apenas cambia con λ. Las barreras son múltiplos de la volatilidad diaria y no crecen con h, de ahí que la lateral desaparezca a horizontes largos. Corrección en `lib/labels.py`: las últimas h sesiones de la muestra quedan sin etiqueta (antes se trataban como si todos los valores dejaran de cotizar en la fecha de corte); 19 pruebas. El cálculo de los periodos pasa de `03_eda.ipynb` a `lib/periods.py`, ya que lo usan dos notebooks (salidas de `03` idénticas).
- **2026-10-10:** λ de la EWMA pasa a `[volatility] ewma_lambda` de `settings.toml` (0,94, RiskMetrics), que leen `03_eda` y `04_labels`; el 0,98 (equivalente a la media exponencial de 100 sesiones de López de Prado) se añade a la comparación de λ, que mueve la clase lateral unos 3 puntos porcentuales como máximo. Las funciones de formato duplicadas en los cuatro notebooks (`num`, `pct`, `md_table` y el estilo de las figuras) pasan a `lib/report.py`; salidas de `02`, `03` y `04` sin cambios. Sigue pendiente D5.
- **2026-10-11:** Por decisión del autor, los parámetros de la etiqueta (D5) se eligen solo con los datos de ajuste, los mismos de D8 (entrenamiento y validación del periodo 1, anteriores a la primera prueba), y las pruebas quedan como comprobación: la proporción de laterales con k = 1 es casi igual en el ajuste (71,3 % con h = 1, 15,3 % con h = 5) que en las pruebas (71–73 % y 15–17 %). Nuevo `04_data_split.ipynb`, que explica y visualiza la división (periodos, universo de cada periodo, ajuste y purga) con funciones nuevas de `lib/periods.py` (T4.1 hecha); la tabla y la figura de periodos pasan de `03_eda` a ese notebook (S1 embebe ahora `fig-split-periodos`) y `04_labels.ipynb` pasa a `05_labels.ipynb`. La cobertura del universo por los valores con datos va del 36,1 % de los miembros en el primer corte al 98,4 % en el último, y la purga quita como mucho el 2,7 % del entrenamiento con h = 20.
