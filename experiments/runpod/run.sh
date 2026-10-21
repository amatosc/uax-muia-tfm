#!/usr/bin/env bash
# Ejecuta un notebook de modelos en un pod de RunPod desde este ordenador.
#
# Uso:   experiments/runpod/run.sh <ip> <puerto> <orden> [argumentos]
#   sync                   copia el proyecto a /workspace/tfm del pod (no toca experiments/results del pod)
#   setup                  instala uv y las dependencias en el pod, y comprueba la GPU
#   run <notebook> [--trial]  lanza el notebook en una sesión de tmux; con --trial, en el pod, con TRIAL = True
#   status                 muestra las sesiones de tmux, la GPU y los entrenamientos guardados
#   logs                   muestra el final de la salida de la sesión de tmux
#   pull                   trae solo experiments/results (copia de seguridad durante la ejecución; no borra nada local)
#   fetch <notebook>       trae el notebook ejecutado, experiments/config (sin pisar ficheros locales más nuevos) y
#                          experiments/results (sobrescribe el notebook local)
#   ssh                    abre una sesión SSH
#
# La ip y el puerto salen de `ssh.direct` del pod (get-pod o la consola de RunPod). Ejemplo completo:
#   experiments/runpod/run.sh 66.92.198.178 12023 sync
#   experiments/runpod/run.sh 66.92.198.178 12023 setup
#   experiments/runpod/run.sh 66.92.198.178 12023 run 07_experiment_lstm.ipynb --trial
set -euo pipefail

[[ $# -ge 3 ]] || { sed -n '2,17p' "$0"; exit 1; }
HOST="$1"; PORT="$2"; CMD="$3"; shift 3

KEY="$HOME/.ssh/id_rsa"
REMOTE_DIR="/workspace/tfm"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# Los pods son efímeros y la ip y el puerto se reutilizan con otras claves de host: no se guardan.
SSH_OPTS=(-i "$KEY" -p "$PORT" -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -o LogLevel=ERROR)

remote() { ssh "${SSH_OPTS[@]}" "root@$HOST" "$@"; }

session_name() { basename "$1" .ipynb | tr -c 'A-Za-z0-9\n_-' '_'; }

cmd_sync() {
  remote "mkdir -p $REMOTE_DIR; command -v rsync >/dev/null || { apt-get update -qq && apt-get install -y -qq rsync; }"
  # experiments/results se excluye: en el pod están los entrenamientos que se reanudan, y no deben pisarse.
  rsync -az --stats -e "ssh ${SSH_OPTS[*]}" \
    --exclude .venv --exclude .git --exclude content --exclude research --exclude artefacts \
    --exclude planning --exclude __pycache__ --exclude .ipynb_checkpoints --exclude experiments/results \
    "$ROOT/" "root@$HOST:$REMOTE_DIR/"
}

cmd_setup() {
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
    for d in $REMOTE_DIR/experiments/results/*/; do [ -d \"\$d\" ] && echo \"\$d: \$(find \"\$d\" -type f | wc -l) ficheros\"; done"
}

cmd_logs() { remote "tail -n 40 /workspace/*.log 2>/dev/null || echo 'sin registros'"; }

cmd_pull() {
  mkdir -p "$ROOT/experiments/results"
  rsync -az -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$REMOTE_DIR/experiments/results/" "$ROOT/experiments/results/"
}

cmd_fetch() {
  [[ $# -ge 1 ]] || { echo "Falta el notebook (por ejemplo, 07_experiment_lstm.ipynb)" >&2; exit 1; }
  rsync -az --stats -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$REMOTE_DIR/experiments/$1" "$ROOT/experiments/"
  # --update: un fichero de config/ más nuevo en local (p. ej., tuning_xgboost.json ajustado en este ordenador después
  # del último sync) no se sustituye por la copia del pod.
  rsync -az --update -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$REMOTE_DIR/experiments/config/" "$ROOT/experiments/config/"
  rsync -az --stats -e "ssh ${SSH_OPTS[*]}" "root@$HOST:$REMOTE_DIR/experiments/results/" "$ROOT/experiments/results/"
}

case "$CMD" in
  sync)   cmd_sync ;;
  setup)  cmd_setup ;;
  run)    cmd_run "$@" ;;
  status) cmd_status ;;
  logs)   cmd_logs ;;
  pull)   cmd_pull ;;
  fetch)  cmd_fetch "$@" ;;
  ssh)    exec ssh "${SSH_OPTS[@]}" "root@$HOST" ;;
  *)      sed -n '2,17p' "$0"; exit 1 ;;
esac
