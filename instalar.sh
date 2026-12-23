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
    dizer "Abri uma janela da Apple: clique em Instalar. Deixe este Terminal aberto; eu continuo sozinho quando terminar (pode levar vários minutos)." \
          "An Apple window opened: click Install. Keep this Terminal open; I will continue by myself when it finishes (it can take several minutes)."
    local espera=0
    until xcode-select -p >/dev/null 2>&1; do
      sleep 10
      espera=$((espera + 10))
      if [ "$espera" -ge 3600 ]; then
        dizer "A instalação da Apple não terminou. Rode este comando de novo depois." "Apple's install did not finish. Run this command again later."
        exit 1
      fi
    done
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
  dizer "Pronto! Mande uma mensagem no Claude Code ou no Codex para os números aparecerem." \
        "Done! Send a message in Claude Code or Codex for the numbers to show up."
  dizer "Para remover: python3 ~/.tokentide/fonte/instalar.py --remover" \
        "To uninstall: python3 ~/.tokentide/fonte/instalar.py --remover"
}

main "$@"
