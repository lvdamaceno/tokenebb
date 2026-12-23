#!/bin/bash
# Instalador do Tokentide para macOS e Linux:
#   curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash
# Tudo fica numa função: um download cortado pela metade não executa nada.
set -euo pipefail

pt=""
dizer() { if [ -n "$pt" ]; then echo "$1"; else echo "$2"; fi; }

# No Mac, as ferramentas da Apple trazem o Python e o Swift, os únicos requisitos.
preparar_mac() {
  case "$(defaults read -g AppleLanguages 2>/dev/null | sed -n 2p)" in *pt*) pt=1 ;; esac
  xcode-select -p >/dev/null 2>&1 && return 0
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
}

tem_bandeja() {
  python3 -c 'import gi; gi.require_version("Gtk", "3.0")
try: gi.require_version("AyatanaAppIndicator3", "0.1")
except ValueError: gi.require_version("AppIndicator3", "0.1")' >/dev/null 2>&1
}

# No Linux, instala o que faltar para o Python e o ícone da bandeja, perguntando antes.
preparar_linux() {
  case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in pt*) pt=1 ;; esac
  # o Python do sistema é o que enxerga as bibliotecas do ícone
  [ -x /usr/bin/python3 ] && PATH="/usr/bin:$PATH"
  command -v python3 >/dev/null 2>&1 && tem_bandeja && return 0

  local pacotes
  if command -v apt-get >/dev/null 2>&1; then
    pacotes="apt-get install -y python3 python3-gi gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1 libnotify-bin"
  elif command -v dnf >/dev/null 2>&1; then
    pacotes="dnf install -y python3 python3-gobject libayatana-appindicator-gtk3 libnotify"
  elif command -v pacman >/dev/null 2>&1; then
    pacotes="pacman -S --needed --noconfirm python python-gobject libayatana-appindicator libnotify"
  else
    dizer "Não reconheci seu gerenciador de pacotes: o ícone da bandeja pode não aparecer." \
          "Unknown package manager: the tray icon may not show up."
    return 0
  fi

  local resposta="${TOKENTIDE_SIM:+s}"
  dizer "Para o ícone na bandeja preciso instalar: sudo $pacotes" "For the tray icon I need to install: sudo $pacotes"
  if [ -z "$resposta" ] && (: </dev/tty) 2>/dev/null; then
    dizer "Instalar agora? (s/N)" "Install now? (y/N)"
    read -r resposta </dev/tty || resposta=""
  fi
  case "$resposta" in
    [sSyY]*) sudo $pacotes || dizer "Não consegui instalar os pacotes; sigo sem eles." "Could not install the packages; continuing without them." ;;
    *) dizer "Sem os pacotes, o ícone da bandeja não aparece. O painel funciona." "Without them the tray icon will not show. The dashboard works." ;;
  esac
}

main() {
  local origem="${TOKENTIDE_ORIGEM:-https://github.com/lvdamaceno/tokentide/archive/refs/heads/main.tar.gz}"
  local destino="$HOME/.tokentide/fonte"

  case "$(uname)" in
    Darwin) preparar_mac ;;
    Linux) preparar_linux ;;
    *) echo "macOS / Linux only. Windows: see https://github.com/lvdamaceno/tokentide"; exit 1 ;;
  esac
  command -v python3 >/dev/null 2>&1 || { dizer "Instale o Python 3.9 ou mais novo e rode de novo." "Install Python 3.9 or newer and run again."; exit 1; }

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
  if command -v open >/dev/null 2>&1 && [ "$(uname)" = "Darwin" ]; then
    open "http://127.0.0.1:8765"
  elif command -v xdg-open >/dev/null 2>&1 && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
    xdg-open "http://127.0.0.1:8765" >/dev/null 2>&1 || true
  fi
  dizer "Pronto! Painel em http://127.0.0.1:8765. Mande uma mensagem no Claude Code ou no Codex para os números aparecerem." \
        "Done! Dashboard at http://127.0.0.1:8765. Send a message in Claude Code or Codex for the numbers to show up."
  dizer "Para remover: python3 ~/.tokentide/fonte/instalar.py --remover" \
        "To uninstall: python3 ~/.tokentide/fonte/instalar.py --remover"
}

main "$@"
