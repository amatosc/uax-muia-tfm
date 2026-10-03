#!/usr/bin/env bash
# SessionStart: resume el estado de planning/marco-metodologico.md.
# Inyecta el resumen en el contexto de Claude y muestra una línea al usuario.
set -euo pipefail

root="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"
tracker="$root/planning/marco-metodologico.md"
[ -f "$tracker" ] || exit 0

header=$(grep -E '^- \*\*(Última actualización|Fase actual|Resumen):\*\*' "$tracker" || true)
active=$(grep -E '^\| T[0-9]+\.[0-9]+ .*(🔄|⛔)' "$tracker" | cut -d'|' -f2,3,7,8 || true)
pending_decisions=$(grep -cE '^\| D[0-9]+ .*\| ⬜ \|' "$tracker" || true)
open_blockers=$(awk '/^## 5\./{f=1;next} /^## /{f=0} f && /\| ⬜ \|$/' "$tracker" | cut -d'|' -f3 || true)

context="Seguimiento del capítulo «Marco metodológico» (planning/marco-metodologico.md):
${header}
Tareas en curso o bloqueadas:
${active:-  (ninguna)}
Decisiones pendientes: ${pending_decisions}
Bloqueos/riesgos abiertos:
${open_blockers:-  (ninguno)}
Regla: al trabajar en la metodología, actualiza estados, bloqueos y bitácora de ese fichero (ver CLAUDE.md)."

fase=$(printf '%s\n' "$header" | sed -n 's/.*Fase actual:\*\* //p')
n_active=$(printf '%s' "$active" | grep -c . || true)
summary="📋 Metodología — ${fase:-?} · ${n_active} tareas en curso/bloqueadas · ${pending_decisions} decisiones pendientes"

jq -n --arg ctx "$context" --arg msg "$summary" \
  '{systemMessage: $msg, hookSpecificOutput: {hookEventName: "SessionStart", additionalContext: $ctx}}'
