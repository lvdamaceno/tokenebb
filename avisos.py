"""Decide quando avisar e manda a notificação do sistema."""
import os
import shutil
import subprocess
import sys
import threading
import time

import comum
from textos import T

ALERTA = 80  # % de uso que dispara o aviso
SOBRA = 40  # % livre na semana que vale o aviso de desperdício
VESPERA = 24 * 3600

# Título e texto vão como argumentos/variáveis de ambiente, nunca dentro do script.
APPLESCRIPT = """on run argv
display notification (item 2 of argv) with title (item 1 of argv) sound name "Glass"
end run"""
POWERSHELL = """
Add-Type -AssemblyName System.Windows.Forms
$n = New-Object System.Windows.Forms.NotifyIcon
$n.Icon = [System.Drawing.SystemIcons]::Information
$n.Visible = $true
$n.ShowBalloonTip(10000, $env:TOKENTIDE_TITULO, $env:TOKENTIDE_TEXTO, 'Info')
Start-Sleep -Seconds 10
$n.Dispose()
"""


# Com o app de menu aberto e autorizado, é ele quem mostra a notificação.
MENU = comum.DADOS / "menu.json"
PENDENTES = comum.DADOS / "pendentes.json"
MENU_VIVO = 90  # o app consulta a cada 30 s
TRAVA = threading.Lock()


def consulta_do_menu(autorizado):
    """Registra que o app de menu consultou e entrega o que estava esperando por ele."""
    with TRAVA:
        comum.gravar(MENU, {"visto": time.time(), "autorizado": autorizado})
        pendentes = comum.ler(PENDENTES, [])
        if not autorizado or not pendentes:
            return []
        comum.gravar(PENDENTES, [])
        return pendentes


def menu_ativo():
    menu = comum.ler(MENU)
    return bool(menu.get("autorizado")) and time.time() - menu.get("visto", 0) < MENU_VIVO


def notificar(titulo, texto):
    if menu_ativo():
        with TRAVA:
            comum.gravar(PENDENTES, comum.ler(PENDENTES, []) + [{"titulo": titulo, "texto": texto}])
    else:
        notificar_pelo_sistema(titulo, texto)


def notificar_pelo_sistema(titulo, texto):
    try:
        if sys.platform == "darwin":
            subprocess.run(["osascript", "-e", APPLESCRIPT, titulo, texto], timeout=30)
        elif os.name == "nt":
            env = dict(os.environ, TOKENTIDE_TITULO=titulo, TOKENTIDE_TEXTO=texto)
            subprocess.run(["powershell", "-NoProfile", "-Command", POWERSHELL],
                           env=env, timeout=30, creationflags=0x08000000)
        elif shutil.which("notify-send"):
            subprocess.run(["notify-send", titulo, texto], timeout=30)
        else:
            print(titulo, "-", texto)
    except (OSError, subprocess.SubprocessError) as erro:
        print("falha ao notificar:", erro, file=sys.stderr)


def avaliar(contas, estado, agora):
    """Devolve a lista de (título, texto) a enviar e atualiza `estado`."""
    mensagens = []
    for conta in contas:
        for nome, janela in conta["janelas"].items():
            e = estado.setdefault("%s/%s" % (conta["id"], nome), {})
            rotulo = T("de 5 horas") if nome == "5h" else T("semanal") if nome == "semana" else nome

            # A hora guardada chegou: renovou (mesmo sem ninguém usar a IA).
            if e.get("pendente") and agora >= e["pendente"]:
                mensagens.append((T("%s renovou") % conta["nome"],
                                  T("Janela %s liberada de novo.") % rotulo))
                e["pendente"] = None

            if janela["renova"] <= agora:
                continue
            if janela["usado"] > 0:
                e["pendente"] = janela["renova"]
            avisada = e.get("alertada")
            if janela["usado"] >= ALERTA and (avisada is None or abs(janela["renova"] - avisada) > 600):
                mensagens.append((T("%s quase no limite") % conta["nome"],
                                  T("%.0f%% da janela %s usados.") % (janela["usado"], rotulo)))
                e["alertada"] = janela["renova"]
            sobra = 100 - janela["usado"]
            vista = e.get("desperdicio")
            if (nome == "semana" and sobra >= SOBRA and janela["renova"] - agora <= VESPERA
                    and (vista is None or abs(janela["renova"] - vista) > 600)):
                mensagens.append((T("%s: não desperdice") % conta["nome"],
                                  T("A semana renova em %.0fh e ainda sobram %.0f%%.")
                                  % ((janela["renova"] - agora) / 3600, sobra)))
                e["desperdicio"] = janela["renova"]
    return mensagens
