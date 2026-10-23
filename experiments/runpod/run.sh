#!/usr/bin/env bash
# Ejecuta un notebook de modelos en un pod de RunPod desde este ordenador.
#
# El código vive en el disco del pod (/workspace/tfm, efímero). Los resultados viven en el volumen global montado en
# /workspace-global: experiments/results del pod es un enlace a /workspace-global/tfm/results, así que los
# entrenamientos sobreviven al pod. El pod debe crearse con el volumen global en /workspace-global.
#
# Uso:   experiments/runpod/run.sh <ip> <puerto> <orden> [argumentos]
#   sync                   copia el proyecto a /workspace/tfm del pod (no toca experiments/results del pod)
#   link                   comprueba el volumen global y enlaza experiments/results del pod a él (no necesita sync)
#   setup                  link, e instala uv y las dependencias en el pod, y comprueba la GPU
#   run <notebook> [--trial]  lanza el notebook en una sesión de tmux; con --trial, en el pod, con TRIAL = True
#   status                 muestra las sesiones de tmux, la GPU, los entrenamientos guardados y el uso del volumen
#   logs                   muestra el final de la salida de la sesión de tmux
#   archive <notebook>     al terminar: guarda el notebook ejecutado, experiments/config y el registro en la carpeta
#                          del run_id de esa ejecución (results/<notebook>/<run_id>), junto a sus entrenamientos
#   push                   sube al volumen el experiments/results local (reutiliza entrenamientos de este ordenador)
#   pull                   trae solo experiments/results (copia de seguridad durante la ejecución; no borra nada local)
#   fetch <notebook>       trae el notebook ejecutado, experiments/config (sin pisar ficheros locales más nuevos) y
#                          experiments/results (sobrescribe el notebook local); si el pod ya no tiene el notebook
#                          ejecutado, toma la copia archivada en el volumen
#   ssh                    abre una sesión SSH
#
# La ip y el puerto salen de `ssh.direct` del pod (get-pod o la consola de RunPod). Ejemplo completo:
#   experiments/runpod/run.sh 66.92.198.178 12023 sync
#   experiments/runpod/run.sh 66.92.198.178 12023 setup
#   experiments/runpod/run.sh 66.92.198.178 12023 run 07_experiment_lstm.ipynb --trial
# Para bajar los resultados con el pod de GPU ya eliminado, se crea un pod de CPU con el mismo volumen y se usa
# `link` y `fetch` contra él.
set -euo pipefail

[[ $# -ge 3 ]] || { sed -n '2,29p' "$0"; exit 1; }
HOST="$1"; PORT="$2"; CMD="$3"; shift 3

KEY="$HOME/.ssh/id_rsa"
REMOTE_DIR="/workspace/tfm"
# Volumen global (almacenamiento de objetos): solo para ficheros grandes que se escriben una vez. El código, el
# entorno virtual y los registros en vivo se quedan en el disco del pod.
STORE_ROOT="/workspace-global"
STORE_DIR="$STORE_ROOT/tfm"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# Los pods son efímeros y la ip y el puerto se reutilizan con otras claves de host: no se guardan.
SSH_OPTS=(-i "$KEY" -p "$PORT" -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -o LogLevel=ERROR)

remote() { ssh "${SSH_OPTS[@]}" "root@$HOST" "$@"; }

session_name() { basename "$1" .ipynb | tr -c 'A-Za-z0-9\n_-' '_'; }

# Falla si el pod se creó sin el volumen global: sin él, los entrenamientos se guardarían en el disco del pod.
MOUNT_CHECK="grep -q ' $STORE_ROOT ' /proc/mounts || { echo 'El volumen global no está montado en $STORE_ROOT: crea el pod con él' >&2; exit 1; }"

cmd_sync() {
  remote "mkdir -p $REMOTE_DIR; command -v rsync >/dev/null || { apt-get update -qq && apt-get install -y -qq rsync; }"
  # experiments/results se excluye: en el volumen están los entrenamientos que se reanudan, y no deben pisarse.
  rsync -az --stats -e "ssh ${SSH_OPTS[*]}" \
    --exclude .venv --exclude .git --exclude content --exclude research --exclude artefacts \
    --exclude planning --exclude __pycache__ --exclude .ipynb_checkpoints --exclude experiments/results \
    "$ROOT/" "root@$HOST:$REMOTE_DIR/"
}

cmd_link() {
  remote "bash -s" <<EOF
set -euo pipefail
$MOUNT_CHECK
command -v rsync >/dev/null || { apt-get update -qq && apt-get install -y -qq rsync; }
mkdir -p $STORE_DIR/results $REMOTE_DIR/experiments
RES=$REMOTE_DIR/experiments/results
# Un directorio real (p. ej., de un pod sin enlazar) se mueve al volumen antes de sustituirlo por el enlace.
if [ ! -L "\$RES" ] && [ -d "\$RES" ]; then cp -r "\$RES"/. $STORE_DIR/results/ && rm -rf "\$RES"; fi
ln -sfn $STORE_DIR/results "\$RES"
echo "\$RES -> \$(readlink "\$RES")"
EOF
}

cmd_setup() {
  cmd_link
  remote "bash -s" <<EOF
set -euo pipefail
command -v tmux >/dev/null || { apt-get update -qq && apt-get install -y -qq tmux; }
command -v uv >/dev/null || { curl -LsSf https://astral.sh/uv/install.sh | sh; }
export PATH="\$HOME/.local/bin:\$PATH"
cd $REMOTE_DIR
uv sync
uv run python -c "import torch; print('cuda:', torch.cuda.is_available())"
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
nproc
EOF
}

cmd_run() {
  [[ $# -ge 1 ]] || { echo "Falta el notebook (por ejemplo, 07_experiment_lstm.ipynb)" >&2; exit 1; }
  local nb="$1" trial="${2:-}" name
  name="$(session_name "$nb")"
  # Los contenedores ven los núcleos del servidor, no los asignados al pod: N_JOBS=<vCPUs del pod> evita sobrecargarlo.
  local jobs=""
  [[ -n "${N_JOBS:-}" ]] && jobs="N_JOBS=$N_JOBS "
  # El coste por hora no se puede leer desde dentro del pod: si se fija COST_PER_HOUR (en dólares), se guarda en maquina.json.
  [[ -n "${COST_PER_HOUR:-}" ]] && jobs="${jobs}COST_PER_HOUR=$COST_PER_HOUR "
  # Sin el enlace, los entrenamientos se guardarían en el disco del pod: se exige antes de lanzar.
  remote "$MOUNT_CHECK; [ \"\$(readlink $REMOTE_DIR/experiments/results)\" = '$STORE_DIR/results' ] || { echo 'experiments/results no está enlazado al volumen: ejecuta setup' >&2; exit 1; }"
  remote "[ -f $REMOTE_DIR/experiments/$nb ] || { echo 'No existe $nb en el pod: ejecuta sync' >&2; exit 1; }"
  # La prueba rápida cambia TRIAL solo en la copia del pod; el siguiente sync la restaura.
  if [[ "$trial" == "--trial" ]]; then
    remote "sed -i 's/^\\( *\"\\)TRIAL = False/\\1TRIAL = True/' $REMOTE_DIR/experiments/$nb && grep -c 'TRIAL = True' $REMOTE_DIR/experiments/$nb"
  fi
  remote "export PATH=\"\$HOME/.local/bin:\$PATH\"; tmux has-session -t $name 2>/dev/null && { echo 'Ya hay una sesión $name en marcha' >&2; exit 1; }; \
    tmux new-session -d -s $name \"cd $REMOTE_DIR/experiments && ${jobs}uv run python -m jupyter nbconvert --to notebook --execute --inplace \
    --ExecutePreprocessor.kernel_name=python3 --ExecutePreprocessor.timeout=-1 $nb 2>&1 | tee /workspace/$name.log\""
  echo "Lanzado en la sesión tmux '$name'. Sigue con: status, logs"
}

cmd_status() {
  remote "tmux ls 2>/dev/null || echo 'sin sesiones de tmux'; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; \
    for d in $REMOTE_DIR/experiments/results/*/; do [ -d \"\$d\" ] && echo \"\$d: \$(find \"\$d\" -type f | wc -l) ficheros\"; done; \
    du -sh $STORE_DIR 2>/dev/null || echo 'sin $STORE_DIR (volumen sin enlazar)'"
}

cmd_logs() { remote "tail -n 40 /workspace/*.log 2>/dev/null || echo 'sin registros'"; }

# Orden remota que da la carpeta de la última ejecución de un notebook en el volumen: la del último entrenamiento
# guardado en results/<notebook>/<run_id>. El run_id lo calcula el notebook, así que el script no lo conoce.
latest_run() {
  echo "find $STORE_DIR/results/$(basename "$1" .ipynb) -mindepth 2 -maxdepth 2 -name '*.joblib' -printf '%T@ %h\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2-"
}

# Al terminar un notebook y antes de eliminar el pod: lo que no son entrenamientos y vive en el disco del pod (el
# notebook con sus salidas, config/ y el registro) se guarda en la carpeta del run_id de esa ejecución, junto a sus
# entrenamientos. Los entrenamientos ya se guardan allí al acabar.
cmd_archive() {
  [[ $# -ge 1 ]] || { echo "Falta el notebook (por ejemplo, 07_experiment_lstm.ipynb)" >&2; exit 1; }
  local nb="$1" name
  name="$(session_name "$nb")"
  remote "$MOUNT_CHECK; tmux has-session -t $name 2>/dev/null && { echo 'La sesión $name sigue en marcha' >&2; exit 1; }; \
    RUN=\$($(latest_run "$nb")); [ -n \"\$RUN\" ] || { echo 'No hay entrenamientos guardados de $nb' >&2; exit 1; }; \
    cp $REMOTE_DIR/experiments/$nb \"\$RUN/\" && \
    mkdir -p \"\$RUN/config\" && cp -r $REMOTE_DIR/experiments/config/. \"\$RUN/config/\" && \
    { [ ! -f /workspace/$name.log ] || cp /workspace/$name.log \"\$RUN/\"; } && \
    echo \"Archivado en \$RUN\""
}

cmd_push() {
  remote "[ \"\$(readlink $REMOTE_DIR/experiments/results)\" = '$STORE_DIR/results' ] || { echo 'experiments/results no está enlazado al volumen: ejecuta link' >&2; exit 1; }"
  mkdir -p "$ROOT/experiments/results"
  rsync -az --stats -e "ssh ${SSH_OPTS[*]}" "$ROOT/experiments/results/" "root@$HOST:$REMOTE_DIR/experiments/results/"
}

cmd_pull() {
  mkdir -p "$ROOT/experiments/results"
  rsync -az -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$REMOTE_DIR/experiments/results/" "$ROOT/experiments/results/"
}

cmd_fetch() {
  [[ $# -ge 1 ]] || { echo "Falta el notebook (por ejemplo, 07_experiment_lstm.ipynb)" >&2; exit 1; }
  local nb="$1" src="$REMOTE_DIR/experiments/$1" run
  run="$(remote "$(latest_run "$nb")" || true)"
  # El notebook del disco del pod puede ser el que copió sync, sin ejecutar: la copia archivada gana si es más nueva
  # (la copia se hace al terminar, y el volumen no conserva fechas).
  if [[ -n "$run" ]] && remote "[ -f $run/$nb ] && { [ ! -f $src ] || [ $run/$nb -nt $src ]; }"; then
    src="$run/$nb"
  fi
  rsync -az --stats -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$src" "$ROOT/experiments/$nb"
  # --update: un fichero de config/ más nuevo en local (p. ej., tuning_xgboost.json ajustado en este ordenador después
  # del último sync) no se sustituye por la copia del pod ni por la archivada.
  rsync -az --update -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$REMOTE_DIR/experiments/config/" "$ROOT/experiments/config/" || true
  if [[ -n "$run" ]] && remote "[ -d $run/config ]"; then
    rsync -az --update -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$run/config/" "$ROOT/experiments/config/"
  fi
  mkdir -p "$ROOT/experiments/results"
  rsync -az --stats -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$REMOTE_DIR/experiments/results/" "$ROOT/experiments/results/"
}

case "$CMD" in
  sync)    cmd_sync ;;
  link)    cmd_link ;;
  setup)   cmd_setup ;;
  run)     cmd_run "$@" ;;
  status)  cmd_status ;;
  logs)    cmd_logs ;;
  archive) cmd_archive "$@" ;;
  push)    cmd_push ;;
  pull)    cmd_pull ;;
  fetch)   cmd_fetch "$@" ;;
  ssh)     exec ssh "${SSH_OPTS[@]}" "root@$HOST" ;;
  *)       sed -n '2,29p' "$0"; exit 1 ;;
esac
