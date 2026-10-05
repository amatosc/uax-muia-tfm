# Seguimiento: capítulo «Marco metodológico»

- **Última actualización:** 2026-10-05
- **Fase actual:** Fase 2 (datos)
- **Resumen:** Fase 1 completada (S2 pendiente de revisión del autor). D1, D2 y D3 cerradas. D1 revisada para mitigar el sesgo de supervivencia: universo con todos los miembros del S&P 500 desde 1996, configurado a mano en `experiments/config/universe.json` (1.184 tickers con sus ventanas de pertenencia, tras fusionar 21 cambios de ticker de una misma empresa); 764 (503 actuales + 261 antiguos) con datos en `data/raw/`. Validación de las series en `01_data_validation.ipynb` (T2.5) y EDA corregido sobre la muestra validada: 626 valores (500 actuales y 126 antiguos). Notebooks numerados por orden de ejecución. Siguiente: procesado con filtro por pertenencia en la fecha de predicción (T2.2 → `data/processed/`) y redactar S1 (T2.4). Siguen pendientes D4, D6–D8 y D10–D12.
- **Fichero del capítulo:** [`content/_sections/methodology.qmd`](../content/_sections/methodology.qmd)

**Leyenda:** ⬜ pendiente · 🔄 en curso · ✅ hecho · ⛔ bloqueado · ⏸️ aplazado
**Tipos de tarea:** **D** decisión de diseño · **C** código o resultados · **R** solo redacción

---

## 1. Índice revisado del capítulo

| Sección | Ancla | Contenido | Desbloqueada por | Redacción |
|---|---|---|---|---|
| Introducción del capítulo | `#sec-methodology` | Qué cubre el capítulo y cómo se conecta con `@tbl-sintesis` | — | ✅ borrador |
| S2. Preguntas de investigación e hipótesis | `#sec-met-preguntas` | Una pregunta o hipótesis por OE y la comparación que la responde | — | ✅ borrador, pendiente de revisión |
| S1. Población y muestra: universo bursátil, periodo y fuentes de datos | `#sec-met-datos` | Universo, periodo, frecuencia diaria, fuentes, preprocesado, estadística descriptiva, sesgo de supervivencia | Fase 2 | ⬜ |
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
| D1 | Universo concreto | ~30 componentes del DJIA + índice / ETF sectoriales / mezcla | 30 componentes del DJIA + ^DJI; el sesgo de supervivencia se declara como limitación | ✅ Revisada: todos los miembros del S&P 500 entre 1996-01-02 y la fecha de corte, configurados a mano en `experiments/config/universe.json` con sus ventanas de pertenencia (generado una vez desde fja05680/sp500, *commit* a2430f2, más los cambios del 2026-09-21). Cada observación se usará solo si la empresa estaba en el índice ese día. Frecuencia diaria, sin el índice. Sustituye a la decisión inicial (503 componentes vigentes) | 2026-10-04 |
| D2 | Periodo de la muestra | Inicio en 2000 / máximo común / otro | 2000-01-01 → última sesión disponible (cubre 2000–02, 2008, 2020 y 2022) | ✅ Del dato más antiguo disponible (histórico completo de cada empresa, no desde su entrada en el índice) a la fecha de corte 2026-09-30. Inicio efectivo: 1962-01-02 | 2026-10-04 |
| D3 | Modelo conjunto o por activo | Conjunto / por activo | Conjunto, con *features* normalizadas por activo | ✅ Un único modelo entrenado con todos los valores, con ventanas de entrada de 240 sesiones, como en la implementación de @fischer2018deep | 2026-10-04 |
| D4 | *Features* y normalización | Solo retornos (como @fischer2018deep) / OHLCV + indicadores técnicos · normalización global con media y desviación del entrenamiento (como @fischer2018deep) o por activo | Retornos logarítmicos retardados, volatilidad realizada, volumen relativo; ventana ya fijada en D3 (240 sesiones) | ⬜ | |
| D5 | Parámetros de la triple barrera | h, k↑, k↓, estimador de σₜ | σₜ por EWMA; (h, k) fijados tras T3.2 | ⬜ | |
| D6 | Regla de *trading* | Largo/corto/fuera · solo largo/fuera | +1 largo, −1 corto, 0 o abstención fuera del mercado | ⬜ | |
| D7 | Modelo de costes | Comisión + *slippage* (pb por lado) | 5 pb + 5 pb por lado, con análisis de sensibilidad | ⬜ | |
| D8 | Política de hiperparámetros | Ajustar por configuración / ajustar una vez y fijar | Ajustar sobre L0 en validación y fijar para toda la escalera; umbral de abstención elegido en validación | ⬜ | |
| D9 | Número de semillas | 3 / 5 / 10 | 5 (se confirma tras el piloto, T5.2) | ⬜ | |
| D10 | Esquema de validación | *Walk-forward* purgado / CPCV | *Walk-forward* expansivo, reentrenamiento anual, prueba de 1 año, purga + embargo de h sesiones | ⬜ | |
| D11 | Definición de régimen (OE7) | Media móvil de 200 días + terciles de volatilidad / Hamilton | Media móvil de 200 días (alcista/bajista) × terciles de volatilidad | ⬜ | |
| D12 | Contrastes estadísticos | DM, PT, MCS, contraste de realidad, DSR, PBO, τ de Kendall | DM + PT + MCS + DSR (N = n.º de configuraciones) + PBO; τ de Kendall para OE8 | ⬜ | |
| D13 | *Go/no-go* de OE4 | Ejecutar / aplazar a trabajo futuro | Se decide tras el piloto (T5.2) | ⬜ | |

---

## 3. Tareas

### Fase 0: decisiones
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T0.1 | Crear este fichero de seguimiento | R | — | — | ✅ | |
| T0.2 | Cerrar D1–D4 (datos y modelo) | D | S1, S3 | — | ⬜ | |
| T0.3 | Cerrar D6–D8, D10–D12 (protocolo) | D | S3–S5 | — | ⬜ | D5, D9 y D13 se cierran con resultados |

### Fase 1: redacción inmediata (en paralelo a la Fase 2)
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T1.1 | Esqueleto de `methodology.qmd`: encabezado, introducción y anclas | R | Todas | — | ✅ | Secciones S1 y S3–S5 con comentario de pendiente (no se renderiza) |
| T1.2 | Redactar S2 (preguntas e hipótesis H1–H6) | R | S2 | T1.1 | ✅ | P1–P6, H1–H6 (H3a/H3b) y `@tbl-preguntas`; pendiente de revisión del autor |
| T1.3 | Pasada de estilo (`tfm-language`) y siglas nuevas en el anexo | R | S2 | T1.2 | ✅ | `check_acronyms.py` sin errores; sin siglas nuevas; `quarto render` sin avisos |

### Fase 2: datos
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T2.1 | Ampliar el universo en el downloader y el notebook; quitar DIA | C | S1 | D1, D2 | ✅ | 1.205 tickers configurados (503 actuales, 702 antiguos): 765 (503 actuales + 262 antiguos) descargados, 440 antiguos miembros sin datos en Yahoo, 0 errores en los actuales. Datos en `data/raw/` (758 MB); workflow solo manual |
| T2.2 | Carga, limpieza, filtro por pertenencia y alineación de calendario | C | S1 | T2.5 | 🔄 | Carga y limpieza hechas (`lib/market_data.py`, usadas por `01_data_validation.ipynb` y `02_eda.ipynb`): histórico completo de cada valor dentro de su propio rango de cotización; se descartan 115 tickers reutilizados, 7 series cortas, 3 corruptas y 13 con datos de otra entidad (`[data.excluded]` en `settings.toml`). Falta escribir `data/processed/`: en cada fecha de predicción solo los miembros del índice según `config/universe.json`, con su ventana de 240 sesiones aunque sea anterior al alta (como Fischer y Krauss) |
| T2.3 | `experiments/02_eda.ipynb`: análisis exploratorio con tablas y figuras | C | S1 | T2.5 | ✅ | Corregido el 2026-10-05 sobre la muestra validada (626 valores); la tabla de pertenencia pasa a `01_data_validation.ipynb` y la sustituye `tbl-eda-cobertura`. Salidas etiquetadas (`tbl-eda-*`, `fig-eda-*`), insertables con `{{< embed ../experiments/02_eda.ipynb#… >}}` |
| T2.4 | Redactar S1 | R | S1 | T2.3 | ⬜ | |
| T2.5 | `experiments/01_data_validation.ipynb`: qué series son válidas y por qué | C | S1 | T2.1 | ✅ | Reglas automáticas (115 reutilizados, 7 cortas, 3 corruptas; umbrales en `settings.toml`), criterio de liquidez razonado (`fig-val-liquidez`, `tbl-val-entidad`: 17 candidatos, 13 excluidos y 4 conservados por el autor), cambios de ticker (21 fusionados en `universe.json`; DISCK y KORS sin fusionar) y comprobación sin avisos (`tbl-val-resumen`) |

### Fase 3: etiquetado y variables
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T3.0 | Dependencias de ML en `pyproject.toml` y renombrar el paquete | C | S3 | — | ⬜ | torch, xgboost, scikit-learn, statsmodels, arch |
| T3.1 | `labels.py` (signo y triple barrera) y `features.py` | C | S3 | T2.2, D4 | ⬜ | Probar con una serie sintética |
| T3.2 | Sensibilidad del equilibrio de clases frente a (h, k) | C | S3 | T3.1 | ⬜ | Cierra D5 |
| T3.3 | `backtest.py`: regla de *trading*, costes, métricas económicas | C | S3 | D6, D7 | ⬜ | |
| T3.4 | Redactar S3 | R | S3 | T3.2, T3.3 | ⬜ | |

### Fase 4: protocolo
| ID | Tarea | Tipo | Sección | Depende de | Estado | Bloqueo / nota |
|---|---|---|---|---|---|---|
| T4.1 | `validation.py`: *walk-forward* purgado con embargo | C | S5 | T3.1, D10 | ⬜ | Prueba: ningún solapamiento de [t, τₜ] con la prueba |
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
    D14[D1–D4 datos/modelo]
    DP[D6–D8, D10–D12 protocolo]
  end
  subgraph F1[Fase 1 · Redacción]
    T11[T1.1 esqueleto] --> T12[T1.2 S2] --> T13[T1.3 estilo]
  end
  subgraph F2[Fase 2 · Datos]
    T21[T2.1 universo] --> T25[T2.5 validación] --> T22[T2.2 carga/limpieza]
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

**Ruta crítica:** Fase 0 → T2.1 → T2.5 → T2.2 → T3.1 → T4.1 → T5.2 → T5.3 → T5.4 → T6. La Fase 1 no depende de nada.

---

## 5. Bloqueos y riesgos abiertos

| Abierto | Bloqueo / riesgo | Afecta a | Se desbloquea con | Estado |
|---|---|---|---|---|
| 2026-10-03 | Coste de cómputo desconocido (configuraciones × semillas × *folds*) | D9, D13, S4 | Piloto T5.2 | ⬜ |
| 2026-10-03 | Sesgo de supervivencia: elegir el universo con la composición actual deja fuera a las empresas que quebraron o salieron del índice | S1, conclusiones | Mitigado en parte (D1 revisada): se descargan los antiguos miembros y los modelos solo predicen sobre miembros del índice en cada fecha. Medido en `01_data_validation.ipynb` y en el EDA (`tbl-eda-cobertura`): 430 de 1.265 ventanas sin datos y 133 con ticker reutilizado; cobertura de los miembros por la muestra del 43,5 % en 1996–2000 y del 95,8 % en 2021–2026.265 ventanas sin datos y 133 con ticker reutilizado; cobertura de los miembros del 43,1 % en 1996–2000 y del 95,2 % en 2021–2026. El EDA usa el histórico completo, así que su media de retornos está sesgada al alza por selección. Se declarará como limitación | ⬜ |
| 2026-10-03 | El workflow semanal podría romperse al ampliar el universo | T2.1 | Se quita la ejecución semanal: la muestra tiene fecha de corte fija | ✅ |
| 2026-10-03 | Definir los pesos para la inversa «−TB» (retorno a horizonte h en lugar del retorno hasta la primera barrera) | S3, S4 | Fijarlo al redactar S3 | ⬜ |
| 2026-10-04 | Retornos nulos frecuentes antes de la decimalización de 2001 (17,7 % de las sesiones antes de 1996 y 6,8 % en 1996–2001, el tramo con fechas de predicción, frente al 1,05 % después): empates en el etiquetado por signo y pocos valores en los periodos antiguos | D3, D5, D10, T3.1 | Decidir regla de empates e inicio efectivo del entrenamiento | ⬜ |
| 2026-10-04 | `data/raw/` pasa a ocupar 758 MB: el primer *push* es grande | Repositorio | *Push* manual del usuario; comprobar límites de GitHub | ⬜ |
| 2026-10-05 | Datos de otra entidad que pasan la regla de reutilización (la empresa que usa hoy el ticker ya cotizaba durante la ventana: AIT, FCN, CCU, WEN, MD…) y cambios de ticker sin fusionar en `config/universe.json` (BK→BNY, UTX→RTX, FI→FISV…): contaminan el EDA y, en T2.2, meterían precios ajenos o dejarían fuera a miembros reales | S1, T2.2, T2.3 | Resuelto en T2.5: 13 series excluidas y 21 cambios de ticker fusionados, por decisión del autor | ✅ |
| 2026-10-04 | Con el filtro por pertenencia las fechas de predicción empiezan en 1996, porque las ventanas de `config/universe.json` no cubren fechas anteriores (las ventanas de entrada sí pueden usar datos previos) | D2, D10 | Decisión del autor | ⬜ |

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
