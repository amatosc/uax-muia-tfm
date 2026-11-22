---
name: tfm-language
description: Aplica el estilo de este TFM (castellano de España, frases simples y claras, cursiva para conceptos de origen inglés, y el protocolo de siglas: definir una vez con su acrónimo y añadirlo al anexo) tanto al redactar contenido nuevo como al revisar lo ya escrito en content/index.qmd o content/_sections/*.qmd. Úsala siempre que se genere o edite prosa de este trabajo, o cuando se pida revisar su estilo, consistencia terminológica o el uso de siglas. Antes de afirmar que una sigla no está definida, está duplicada, se usa antes de tiempo o falta en el anexo, ejecuta primero scripts/check_acronyms.py — no lo asumas de memoria.
---

# Estilo académico del TFM

Este TFM tiene un estilo propio que hay que mantener uniforme en todo el
documento, tanto al escribir secciones nuevas como al revisar las
existentes. Las reglas están pensadas para que el tribunal lea un texto
coherente, no para imponer restricciones arbitrarias — por eso cada una
lleva su razón de ser.

## Las cuatro reglas

### 1. Castellano de España

El TFM se escribe en la variante de España, no en la latinoamericana:
`ordenador` (no `computador`), coma decimal `3,5` (no `3.5`), etc. Es una
cuestión de uniformidad de registro, no de corrección lingüística absoluta
— ambas variantes son correctas, pero mezclarlas dentro de un mismo trabajo
académico resulta inconsistente. La lista completa de pares frecuentes a
vigilar (léxico, decimales, verbos) está en
`references/estilo_castellano.md` — consúltala antes de señalar una palabra
como "no es castellano de España", en vez de fiarte de la memoria, y ten en
cuenta su aviso final sobre no confundir un préstamo ya normalizado
(`algoritmo`, `estándar`) con esta regla.

### 2. Simplicidad y claridad

Las ideas deben poder seguirse sin esfuerzo. Esto no es un límite de
palabras por frase — es una heurística cualitativa: si una frase acumula
varias subordinadas y el lector tiene que releerla para entender qué se
afirma, hay que simplificarla o partirla en dos. Una frase larga bien
construida no es un problema; una frase larga que oscurece la idea, sí.
La lista de comprobación de `references/claridad.md` concreta esta regla
con diez puntos y ejemplos reales del trabajo (explicar el porqué, definir
los términos al usarlos, una idea por frase, orden lógico, ambigüedades,
cifras exactas, repeticiones, muletillas, nombres omitidos y formato de
código): consúltala al revisar o redactar un párrafo.

### 3. Cursiva para conceptos de origen inglés

Se escriben en cursiva (`*término*`) los conceptos cuyo nombre canónico es
en sí mismo inglés, aunque tengan uso común en textos técnicos en español:
`*Machine Learning*`, `*flash crash*`, `*backtesting*`, `*gradient
boosting*`.

No se escriben en cursiva los términos que ya tienen un nombre propio en
español, aunque convivan con una sigla de origen inglés o el concepto venga
del inglés originalmente: `inteligencia artificial (IA)`, `redes neuronales
(RN)`. El criterio es siempre "¿cuál es el nombre canónico de este
concepto: el inglés o el español?" — es una decisión caso por caso, no una
regla mecánica. Ante la duda, `scripts/check_acronyms.py` marca los casos
ambiguos como `italics_needs_judgment`, pero la decisión final es tuya
aplicando este criterio.

### 4. Protocolo de siglas

La primera vez que un concepto aparece en **todo el documento** (en el
orden real de lectura del manuscrito, no por fichero suelto) se define por
extenso, seguido de la sigla entre paréntesis:

- `*Machine Learning* (ML)` — nombre canónico inglés → en cursiva.
- `inteligencia artificial (IA)` — nombre canónico español → sin cursiva.

A partir de esa primera definición, el resto del documento usa solo la
sigla. La sigla, además, debe figurar en el anexo de siglas
(`content/_sections/annex/siglas.qmd`), con el formato ya establecido:
`- **XX**: Término completo` (el término completo va sin cursiva en el
anexo, aunque en el cuerpo del texto sí la lleve).

## Cuándo se activa esta skill

- Al redactar o editar prosa de `content/index.qmd` o cualquier fichero de
  `content/_sections/*.qmd`.
- Al recibir una petición explícita de revisar el estilo, la consistencia
  terminológica o el uso de siglas del trabajo (de un fichero concreto o de
  todo el documento).

## El paso obligatorio: verificar antes de afirmar

Esta es la parte más importante de la skill. El documento crece en varios
ficheros y `content/index.qmd` puede reordenarlos o incorporar secciones
nuevas (por ejemplo, `sota.qmd` ya existe pero todavía no está enlazado) —
por eso no es fiable fiarse de una lectura parcial o de la memoria para
saber si una sigla ya está definida, dónde, o si falta en el anexo.

Antes de escribir cualquier frase del tipo "la sigla X no está definida",
"X se usa antes de definirse", "X ya está en el anexo" o "X está
duplicada", ejecuta:

```bash
python3 .claude/skills/tfm-language/scripts/check_acronyms.py --format text
# o, para una sigla concreta:
python3 .claude/skills/tfm-language/scripts/check_acronyms.py --acronym XX --format text
```

El script recorre `content/index.qmd` siguiendo sus `{{< include >}}` para
reconstruir el orden real de lectura, localiza todas las definiciones y
usos de siglas, los cruza con el anexo, y devuelve el estado real:
duplicados, ausencias en el anexo, usos antes de la definición, siglas
usadas sin definir, y entradas del anexo aún no usadas en el cuerpo (esto
último es informativo, no un error — puede ser una sigla adelantada a
propósito para una sección futura). Cita esa salida como evidencia en vez
de suponer.

Esto aplica en los dos sentidos:

- Antes de acuñar una sigla nueva al redactar, comprueba con el script que
  no existe ya en ningún fichero del proyecto (incluidos los que aún no
  están enlazados en `index.qmd`).
- Antes de señalar una sigla como incorrecta al revisar, comprueba con el
  script que realmente lo es.

## Modo generación

Al redactar contenido nuevo, aplica las cuatro reglas directamente. Si
introduces una sigla por primera vez, añade también su entrada a
`content/_sections/annex/siglas.qmd` en el mismo turno — ya estás editando el
manuscrito activamente, así que mantener el anexo sincronizado es parte
normal de escribir esa frase, no un paso aparte.

## Modo revisión (solo informe)

Al revisar ficheros ya existentes, **no los edites** — limítate a listar
lo que encuentres para que el usuario decida cómo corregirlo. Usa este
formato por línea:

```
[fichero:línea] Regla: <nombre de la regla> — Evidencia: "<cita textual>" — Sugerencia: <arreglo propuesto>
```

Agrupa los resultados en tres bloques:

1. **Errores** — violaciones verificadas con el script (siglas ausentes
   del anexo, duplicadas, usadas antes de definirse o sin definir).
2. **Avisos** — juicios cualitativos: posible latinoamericanismo (contrasta
   con `references/estilo_castellano.md`), cursiva dudosa
   (`italics_needs_judgment` del script, resuelta con el criterio de la
   regla 3), o frases que cuesta seguir.
3. **Informativo** — casos que no son errores pero conviene señalar, como
   una sigla del anexo aún no usada en el cuerpo.

Cierra la revisión con un recuento: número de errores, avisos e
informativos encontrados.
