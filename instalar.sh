#!/bin/bash
# Instalador do Tokentide para macOS:
#   curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash
# Tudo fica numa função: um download cortado pela metade não executa nada.
set -euo pipefail

main() {
  local origem="${TOKENTIDE_ORIGEM:-https://github.com/lvdamaceno/tokentide/archive/refs/heads/main.tar.gz}"
  local destino="$HOME/.tokentide/fonte"
  local pt=""
  case "$(defaults read -g AppleLanguages 2>/dev/null | sed -n 2p)" in *pt*) pt=1 ;; esac
  dizer() { if [ -n "$pt" ]; then echo "$1"; else echo "$2"; fi; }

  [ "$(uname)" = "Darwin" ] || { dizer "Este instalador é só para Mac." "This installer is for macOS only."; exit 1; }

  # Traz o Python e o Swift, os únicos requisitos.
  if ! xcode-select -p >/dev/null 2>&1; then
    xcode-select --install >/dev/null 2>&1 || true
    dizer "Abri a janela da Apple: clique em Instalar, espere terminar e rode este comando de novo." \
          "An Apple window opened: click Install, wait until it finishes, then run this command again."
    exit 1
  fi

  dizer "Baixando o Tokentide…" "Downloading Tokentide…"
  local temp
  temp="$(mktemp -d)"
  curl -fsSL "$origem" -o "$temp/tokentide.tar.gz"
  rm -rf "$destino"
  mkdir -p "$destino"
  tar -xzf "$temp/tokentide.tar.gz" -C "$destino" --strip-components 1
  rm -rf "$temp"

  [ -z "${TOKENTIDE_SO_BAIXAR:-}" ] || return 0
  python3 "$destino/instalar.py"
  open "http://127.0.0.1:8765"
  dizer "Pronto! Para remover: python3 ~/.tokentide/fonte/instalar.py --remover" \
        "Done! To uninstall: python3 ~/.tokentide/fonte/instalar.py --remover"
}

main "$@"
