#!/usr/bin/env bash
# Crea y elimina la VM con GPU de Azure para los entrenamientos.
#
# Uso:   experiments/azure/scripts/azure_vm.sh {up|status|ssh|stop|start|down}
#   up      crea el grupo de recursos y la VM (todo cuelga del grupo)
#   status  muestra estado, IP y tamaño
#   ssh     abre una sesión SSH (los argumentos extra se pasan a ssh)
#   stop    desasigna la VM: deja de cobrar cómputo, el disco sigue cobrando
#   start   arranca la VM desasignada y muestra su IP
#   down    borra el grupo de recursos entero (VM, disco, IP, red): irreversible
#
# Se configura con variables de entorno, por ejemplo:
#   SPOT=1 SIZE=Standard_NC4as_T4_v3 experiments/azure/scripts/azure_vm.sh up
set -euo pipefail

SUBSCRIPTION="${SUBSCRIPTION:-db8f0801-fba7-4fb1-9ee0-a68ab8e77a50}" # Azure for Students
RG="${RG:-rg-tfm}"
VM="${VM:-vm-tfm-gpu}"
LOCATION="${LOCATION:-spaincentral}"
SIZE="${SIZE:-Standard_NC8as_T4_v3}"
IMAGE="${IMAGE:-microsoft-dsvm:ubuntu-hpc:2204:latest}" # Ubuntu 22.04 con driver NVIDIA
DISK_GB="${DISK_GB:-64}"
SPOT="${SPOT:-0}"                       # 1 = Spot (barata, puede ser desalojada)
SSH_PUB_KEY="$HOME/.ssh/id_rsa.pub" # la única clave que se carga en la VM
ADMIN_USER="${ADMIN_USER:-azureuser}"

az_() { az "$@" --subscription "$SUBSCRIPTION"; }

vm_ip() {
  az_ vm show -d -g "$RG" -n "$VM" --query publicIps -o tsv
}

cmd_up() {
  [[ -f "$SSH_PUB_KEY" ]] || { echo "No existe la clave pública $SSH_PUB_KEY" >&2; exit 1; }

  echo ">> Registrando proveedores (solo la primera vez en la suscripción)"
  for ns in Microsoft.Compute Microsoft.Network Microsoft.Storage; do
    az provider register --subscription "$SUBSCRIPTION" --namespace "$ns" --wait
  done

  echo ">> Grupo de recursos $RG en $LOCATION"
  az_ group create -n "$RG" -l "$LOCATION" -o none

  local spot_args=()
  if [[ "$SPOT" == "1" ]]; then
    spot_args=(--priority Spot --max-price -1 --eviction-policy Deallocate)
  fi

  echo ">> Creando $VM ($SIZE, spot=$SPOT)"
  az_ vm create -g "$RG" -n "$VM" -l "$LOCATION" \
    --size "$SIZE" --image "$IMAGE" \
    --os-disk-size-gb "$DISK_GB" --storage-sku Premium_LRS \
    --admin-username "$ADMIN_USER" \
    --authentication-type ssh --ssh-key-values "$SSH_PUB_KEY" \
    --public-ip-sku Standard --nsg-rule SSH \
    "${spot_args[@]}" -o none

  echo
  echo "Lista. Conecta con:"
  echo "  ssh -i ${SSH_PUB_KEY%.pub} $ADMIN_USER@$(vm_ip)"
  echo "o con: experiments/azure/scripts/azure_vm.sh ssh"
}

cmd_status() {
  az_ vm show -d -g "$RG" -n "$VM" \
    --query "{estado:powerState,ip:publicIps,tamano:hardwareProfile.vmSize}" -o table
}

cmd_ssh() {
  exec ssh -i "${SSH_PUB_KEY%.pub}" -o StrictHostKeyChecking=accept-new \
    "$ADMIN_USER@$(vm_ip)" "$@"
}

cmd_stop() { az_ vm deallocate -g "$RG" -n "$VM"; echo "Desasignada."; }

cmd_start() { az_ vm start -g "$RG" -n "$VM"; echo "IP: $(vm_ip)"; }

cmd_down() {
  echo "Se borrará el grupo $RG con todo lo que contiene (VM, disco y resultados)."
  read -r -p "Escribe el nombre del grupo para confirmar: " answer
  [[ "$answer" == "$RG" ]] || { echo "Cancelado."; exit 1; }
  az_ group delete -n "$RG" --yes
  echo "Borrado."
}

case "${1:-}" in
  up)     cmd_up ;;
  status) cmd_status ;;
  ssh)    shift; cmd_ssh "$@" ;;
  stop)   cmd_stop ;;
  start)  cmd_start ;;
  down)   cmd_down ;;
  *)      sed -n '2,12p' "$0"; exit 1 ;;
esac
