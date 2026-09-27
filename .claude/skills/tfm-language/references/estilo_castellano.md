# Castellano de España: pares frecuentes a vigilar

Esta lista no es un diccionario exhaustivo — es un atajo para lo más
probable en un TFM de finanzas/ML. Antes de marcar una palabra como "no es
castellano de España", comprueba que realmente aparece así en el texto (no
la corrijas de memoria) y que no es un préstamo ya normalizado (ver aviso al
final).

## Léxico

| Evitar (latinoamericanismo / calco) | Usar (España) |
|---|---|
| computador, computadora | ordenador |
| carro | coche |
| celular | móvil |
| platicar | conversar / hablar |
| chévere, padrísimo | (evitar registros coloquiales de cualquier variante; el TFM es un texto académico) |
| tomar una decisión sobre X (calco de "take") — vigilar solo si suena forzado | tomar/adoptar una decisión sobre X |

## Números

El trabajo es numérico (series de precios, métricas de error, etc.), así
que este punto importa más de lo habitual:

- Decimales con **coma**, no punto: `3,5` no `3.5`.
- Miles con punto o espacio fino, no coma: `1.234` o `1 234`, no `1,234`.

## Verbos y pronombres

El español académico formal casi siempre esquiva el eje tú/vosotros/ustedes
mediante construcciones impersonales con "se" ("se observa que...", "se ha
entrenado el modelo con..."). Por eso este eje rara vez necesita vigilancia
directa: si aparece, es más probable que sea una elección de registro que
un error real de variante.

## Aviso: no confundir con la regla de cursiva

Un préstamo ya integrado en el español científico (`algoritmo`, `estándar`,
`ratio`, `software`) **no** es un latinoamericanismo ni necesita cursiva por
esta regla — es vocabulario normal en cualquier variante del español. La
cursiva (ver regla 3 del `SKILL.md`) es un eje distinto: se aplica cuando el
nombre canónico del concepto es en sí mismo inglés (`*Machine Learning*`,
`*backtesting*`), no cuando una palabra de origen inglés ya se ha
incorporado al español general. Confundir ambos ejes produce falsos
positivos.
