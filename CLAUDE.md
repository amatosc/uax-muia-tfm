# TFM: Predicción de tendencias de mercado bajo ruido extremo

Repositorio del TFM: prosa en Quarto (`content/`), código de experimentos (`experiments/`), datos (`data/`). Ver `README.md` para la estructura y la reproducción.

## Seguimiento del trabajo

- El avance del capítulo «Marco metodológico» se lleva en [`planning/marco-metodologico.md`](planning/marco-metodologico.md): registro de decisiones (D0a–D13), tareas con dependencias (T0.x–T6.x), grafo Mermaid, bloqueos y bitácora. Es la fuente de verdad del avance.
- Un *hook* `SessionStart` (`.claude/hooks/tracker-status.sh`) inyecta al inicio de cada sesión la fase actual, las tareas en curso o bloqueadas, las decisiones pendientes y los bloqueos abiertos.
- Al empezar y al terminar cualquier trabajo sobre la metodología, actualiza en ese fichero:
  - el estado de las tareas (⬜ pendiente · 🔄 en curso · ✅ hecho · ⛔ bloqueado · ⏸️ aplazado). Una tarea pasa a ✅ solo con evidencia verificable (fichero creado, prueba que pasa, sección redactada);
  - la cabecera (fecha, fase actual, resumen);
  - los bloqueos y riesgos (las filas cerradas se marcan ✅, no se borran);
  - una entrada nueva en la bitácora.
- Las decisiones de diseño las toma el usuario: rellena «Decisión final» solo cuando el usuario la haya tomado de forma explícita.
- Conserva los IDs; las tareas nuevas usan el siguiente número libre de su fase. Si cambian las dependencias, actualiza también el grafo Mermaid.
- Cuando una decisión cerrada afecta al código, su valor se guarda en `experiments/config/settings.toml` (con un comentario que la explique) y los notebooks lo leen de ahí. Los notebooks no citan los identificadores del seguimiento (D1, T2.2…): escriben la decisión directamente.
- Las tablas usan `|` como separador: no escribas `|` dentro de una celda, porque rompe el *hook*.

## Redacción

- Al escribir o revisar prosa en `content/`, usa la skill `tfm-language` (castellano de España, cursiva para términos ingleses, protocolo de siglas con el anexo `content/_sections/annex/siglas.qmd`).
