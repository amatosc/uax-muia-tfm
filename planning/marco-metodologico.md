# Seguimiento: capítulo «Marco metodológico»

- **Última actualización:** 2026-10-04
- **Fase actual:** Fase 0 (decisiones)
- **Resumen:** Fase 1 completada (esqueleto, introducción y S2 en borrador, pendientes de revisión del autor). Para avanzar hacen falta las decisiones D1–D4, D6–D8 y D10–D12.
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
| D1 | Universo concreto | ~30 componentes del DJIA + índice / ETF sectoriales / mezcla | 30 componentes del DJIA + ^DJI; el sesgo de supervivencia se declara como limitación | ⬜ | |
| D2 | Periodo de la muestra | Inicio en 2000 / máximo común / otro | 2000-01-01 → última sesión disponible (cubre 2000–02, 2008, 2020 y 2022) | ⬜ | |
| D3 | Modelo conjunto o por activo | Conjunto / por activo | Conjunto, con *features* normalizadas por activo | ⬜ | |
| D4 | *Features* y ventana | Solo OHLCV / OHLCV + indicadores técnicos | Retornos logarítmicos retardados, volatilidad realizada, volumen relativo; ventana a fijar | ⬜ | |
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
| T2.1 | Ampliar el universo en el downloader y el notebook; quitar DIA | C | S1 | D1, D2 | ⬜ | Verificar el workflow `update-data.yml` |
| T2.2 | `experiments/lib/data.py`: carga, limpieza y alineación de calendario | C | S1 | T2.1 | ⬜ | |
| T2.3 | `experiments/eda.ipynb`: tabla descriptiva y figura | C | S1 | T2.2 | ⬜ | |
| T2.4 | Redactar S1 | R | S1 | T2.3 | ⬜ | |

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
    T21[T2.1 universo] --> T22[T2.2 data.py] --> T23[T2.3 EDA] --> T24[T2.4 S1]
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

**Ruta crítica:** Fase 0 → T2.1 → T2.2 → T3.1 → T4.1 → T5.2 → T5.3 → T5.4 → T6. La Fase 1 no depende de nada.

---

## 5. Bloqueos y riesgos abiertos

| Abierto | Bloqueo / riesgo | Afecta a | Se desbloquea con | Estado |
|---|---|---|---|---|
| 2026-10-03 | Coste de cómputo desconocido (configuraciones × semillas × *folds*) | D9, D13, S4 | Piloto T5.2 | ⬜ |
| 2026-10-03 | Sesgo de supervivencia si se usan los componentes actuales del DJIA | S1 | D1 + declararlo como limitación | ⬜ |
| 2026-10-03 | El workflow semanal podría romperse al ampliar el universo | T2.1 | Ejecutar el workflow manualmente tras el cambio | ⬜ |
| 2026-10-03 | Definir los pesos para la inversa «−TB» (retorno a horizonte h en lugar del retorno hasta la primera barrera) | S3, S4 | Fijarlo al redactar S3 | ⬜ |

---

## 6. Bitácora

- **2026-10-03:** Revisado el índice tentativo frente a los capítulos 1–3. La sección 2 se convierte en «Preguntas de investigación e hipótesis»; a S3, S4 y S5 les faltaban *features*, regla de *trading*, costes, modelo de control GBM, lateral frente a abstención, regímenes y comparación de rankings. Decisiones D0a–D0c cerradas. Se crea este fichero de seguimiento.
- **2026-10-03:** Seguimiento automatizado: `CLAUDE.md` con las reglas de actualización y *hook* `SessionStart` que resume el estado al abrir cada sesión.
- **2026-10-03:** Fase 1 completada: esqueleto de `methodology.qmd` con todas las anclas, introducción del capítulo y S2 (seis preguntas, hipótesis H1–H6 y `@tbl-preguntas`). S2 evita términos aún no decididos (contrastes concretos, nombres de configuraciones) y remite a S4 y S5. Sin siglas nuevas.
- **2026-10-04:** Decisiones D0d y D0e cerradas: S2 (preguntas) pasa delante de S1 (datos) en `methodology.qmd`, con la introducción del capítulo ajustada; el enfoque de la investigación se declarará en el resumen, y queda anotado con un comentario no renderizado en el capítulo.
