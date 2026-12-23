#!/usr/bin/env python3
"""Tokentide na bandeja do Linux (GTK + AppIndicator). Lê o mesmo servidor local do painel."""
import json
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

PAINEL = "http://127.0.0.1:8765"
PREFS = Path.home() / ".tokentide" / "bandeja.json"
ESTILOS = [("nomes", "Nomes e números", "Names and numbers"), ("numero", "Só o menor número", "Lowest number only"),
           ("logo", "Só o logo", "Logo only")]


def buscar(caminho, cabecalhos=None):
    pedido = urllib.request.Request(PAINEL + caminho, headers=cabecalhos or {})
    with urllib.request.urlopen(pedido, timeout=5) as resposta:
        return json.loads(resposta.read().decode("utf-8"))


def tr(dados, pt, en):
    return en if (dados or {}).get("idioma") == "en" else pt


def livre(janela):
    return 100 if janela["renovada"] else max(0, 100 - round(janela["usado"]))


def duracao(segundos):
    s = max(0, int(segundos))
    d, h, m = s // 86400, s % 86400 // 3600, s % 3600 // 60
    if d:
        return "%dd %dh" % (d, h)
    return "%dh %dmin" % (h, m) if h else "%dmin" % m


def resumo(dados, estilo="nomes"):
    contas = [c for c in dados["contas"] if c["janelas"]]
    if estilo == "logo" or not contas:
        return ""
    menores = [min(livre(j) for j in c["janelas"].values()) for c in contas]
    if estilo == "numero":
        return "%d%%" % min(menores)
    varios = len([c for c in contas if c["id"].startswith("claude-")]) > 1
    nomes = ["GPT" if c["id"] == "codex" else c["nome"] if c.get("externa") else
             c["id"].replace("claude-", "") if varios else "Claude" for c in contas]
    return " · ".join("%s %d%%" % par for par in zip(nomes, menores))


def linhas(dados, conta, agora=None):
    agora = time.time() if agora is None else agora
    if not conta["janelas"]:
        return conta.get("linhas") or [tr(dados, "sem dados ainda", "no data yet")]
    saida = []
    for nome, rotulo in (("5h", tr(dados, "5 horas", "5 hours")), ("semana", tr(dados, "Semana", "Week"))):
        j = conta["janelas"].get(nome)
        if j:
            quando = (tr(dados, "renovada", "reset") if j["renovada"]
                      else tr(dados, "renova em ", "resets in ") + duracao(j["renova"] - agora))
            if j.get("acaba"):
                quando += " · " + tr(dados, "acaba em ", "runs out in ") + duracao(j["acaba"] - agora)
            saida.append("%s: %d%% %s · %s" % (rotulo, livre(j), tr(dados, "livre", "free"), quando))
    return saida


def estilo_salvo():
    try:
        return json.loads(PREFS.read_text(encoding="utf-8"))["estilo"]
    except (OSError, ValueError, KeyError):
        return "nomes"


def salvar_estilo(estilo):
    PREFS.parent.mkdir(parents=True, exist_ok=True)
    PREFS.write_text(json.dumps({"estilo": estilo}), encoding="utf-8")


def carregar_gtk():
    import gi
    gi.require_version("Gtk", "3.0")
    try:
        gi.require_version("AyatanaAppIndicator3", "0.1")
        from gi.repository import AyatanaAppIndicator3 as indicador
    except (ValueError, ImportError):
        gi.require_version("AppIndicator3", "0.1")
        from gi.repository import AppIndicator3 as indicador
    from gi.repository import Gio, GLib, Gtk
    return Gtk, GLib, Gio, indicador


def rodar():
    Gtk, GLib, Gio, AI = carregar_gtk()
    app = Gio.Application.new("io.github.tokentide.menu", Gio.ApplicationFlags.FLAGS_NONE)
    app.register(None)
    if app.get_is_remote():
        return  # já está aberto
    icone = str(Path(__file__).resolve().parent / "logo.svg")
    barra = AI.Indicator.new("tokentide", icone, AI.IndicatorCategory.APPLICATION_STATUS)
    barra.set_status(AI.IndicatorStatus.ACTIVE)
    estado = {"dados": None}

    def item(menu, texto, ao_clicar=None):
        linha = Gtk.MenuItem(label=texto)
        linha.connect("activate", ao_clicar or (lambda *_: webbrowser.open(PAINEL)))
        menu.append(linha)
        return linha

    def mudar(linha, estilo):
        if linha.get_active():
            salvar_estilo(estilo)
            GLib.idle_add(atualizar)

    def montar():
        d, menu = estado["dados"], Gtk.Menu()
        if d:
            item(menu, d["sugestao"])
            for c in d["contas"]:
                menu.append(Gtk.SeparatorMenuItem())
                item(menu, c["nome"] + ("  ★" if c["id"] == d.get("melhor") else ""))
                for texto in linhas(d, c):
                    item(menu, "    " + texto)
        else:
            item(menu, "O serviço do Tokentide não está respondendo / service not responding")
        menu.append(Gtk.SeparatorMenuItem())
        aparencia, sub, grupo = Gtk.MenuItem(label=tr(d, "Aparência da barra", "Panel appearance")), Gtk.Menu(), None
        for valor, pt, en in ESTILOS:
            op = Gtk.RadioMenuItem.new_with_label_from_widget(grupo, tr(d, pt, en))
            grupo = grupo or op
            op.set_active(valor == estilo_salvo())
            op.connect("toggled", mudar, valor)
            sub.append(op)
        aparencia.set_submenu(sub)
        menu.append(aparencia)
        item(menu, tr(d, "Abrir painel", "Open dashboard"))
        item(menu, tr(d, "Sair", "Quit"), lambda *_: Gtk.main_quit())
        menu.show_all()
        barra.set_menu(menu)

    def atualizar():
        try:
            estado["dados"] = buscar("/api")
        except (OSError, ValueError):
            estado["dados"] = None
        barra.set_label(resumo(estado["dados"], estilo_salvo()) if estado["dados"] else "–", "")
        montar()
        return False

    def conferir_avisos():
        if not shutil.which("notify-send"):
            return True  # sem isso o serviço avisa por conta própria
        try:
            for aviso in buscar("/api/menu", {"X-Tokentide-Menu": "1"})["avisos"]:
                subprocess.run(["notify-send", "-a", "Tokentide", "-i", icone, aviso["titulo"], aviso["texto"]], timeout=10)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            pass
        return True

    atualizar()
    GLib.timeout_add_seconds(30, lambda: atualizar() or True)
    GLib.timeout_add_seconds(3, conferir_avisos)
    Gtk.main()


if __name__ == "__main__":
    if "--print" in sys.argv:  # para conferir sem a interface
        d = buscar("/api")
        print(resumo(d))
        for c in d["contas"]:
            print(c["nome"])
            for texto in linhas(d, c):
                print("  " + texto)
    else:
        rodar()
