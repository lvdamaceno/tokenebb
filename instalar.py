"""Instala (ou remove) o Tokenebb.

python instalar.py work=~/.claude-work home=~/.claude-home
python instalar.py                 detecta as contas (ou mantém as já configuradas)
python instalar.py --remover       desfaz tudo (mantém os dados em ~/.tokenebb)
"""
import os
import plistlib
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import comum
import fontes
import textos
from textos import T

ARQUIVOS = ["textos.py", "comum.py", "coletor.py", "fontes.py", "avisos.py", "tokenebb.py", "terminal.py", "escolha.py", "sessoes.py", "fila.py", "painel.html", "instalar.py", "menubar/Tokenebb.swift", "menubar/Tokenebb.icns", "menubar/windows/Tokenebb.ps1", "menubar/linux/tokenebb_menu.py", "menubar/linux/logo.svg", "consumo.py", "extras.py", "perfil.py", "skill/SKILL.md", "gancho.py", "diagnostico.py"]
ROTULO = "io.github.tokenebb"
PLIST = Path.home() / "Library" / "LaunchAgents" / (ROTULO + ".plist")
LINUX = Path.home() / ".config" / "autostart" / "tokenebb.desktop"
LINUX_MENU = Path.home() / ".config" / "autostart" / "tokenebb-menu.desktop"
WINDOWS = Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs/Startup/tokenebb.vbs"
WINDOWS_MENU = WINDOWS.with_name("tokenebb-menu.vbs")


ROTULO_MENU = ROTULO + ".menu"
PLIST_MENU = PLIST.with_name(ROTULO_MENU + ".plist")
APP_MENU = Path.home() / "Applications" / "Tokenebb.app"
ATALHO = Path.home() / ".local" / "bin" / "tokenebb"


def detectar_contas(casa):
    """Pastas do Claude Code já usadas: ~/.claude, ~/.claude-* e CLAUDE_CONFIG_DIR."""
    pastas = sorted(casa.glob(".claude*"))
    if os.environ.get("CLAUDE_CONFIG_DIR"):
        pastas.append(Path(os.environ["CLAUDE_CONFIG_DIR"]).expanduser())
    contas, vistas = {}, set()
    for pasta in pastas:
        pasta = pasta.resolve()
        if pasta in vistas or not (pasta / "projects").is_dir():
            continue
        vistas.add(pasta)
        nome = pasta.name.lstrip(".")
        nome = "principal" if nome == "claude" else nome.replace("claude-", "", 1)
        nome = "".join(c if c.isalnum() else "-" for c in nome) or "conta"
        while nome in contas:
            nome += "-2"
        contas[nome] = {"nome": "Claude (%s)" % nome, "pasta": str(pasta)}
    return contas


def python_estavel():
    """O caminho do Homebrew com versão some na próxima atualização; usa o de `opt`."""
    return re.sub(r"/Cellar/(python@[\d.]+)/[^/]+/", r"/opt/\1/", sys.executable)


def comando_barra(conta):
    return '"%s" "%s" %s' % (Path(python_estavel()).as_posix(), (comum.APP / "coletor.py").as_posix(), conta)


def ligar_conta(conta, info):
    arquivo = Path(info["pasta"]) / "settings.json"
    settings = comum.ler(arquivo)
    if arquivo.exists() and not settings:
        sys.exit(T("Não consegui ler %s; nada foi alterado nele.") % arquivo)
    atual = settings.get("statusLine")
    if not atual or "coletor.py" not in atual.get("command", ""):
        info["barra_original"] = atual
        copia = arquivo.with_name("settings.json.before-tokenebb")
        if arquivo.exists() and not copia.exists():
            shutil.copy2(str(arquivo), str(copia))
    settings["statusLine"] = dict(info.get("barra_original") or {},
                                  type="command", command=comando_barra(conta))
    return arquivo, settings


def desligar_conta(info):
    arquivo = Path(info["pasta"]) / "settings.json"
    settings = comum.ler(arquivo)
    if "coletor.py" not in (settings.get("statusLine") or {}).get("command", ""):
        return
    if info.get("barra_original"):
        settings["statusLine"] = info["barra_original"]
    else:
        del settings["statusLine"]
    comum.gravar(arquivo, settings)


def _e_nosso(grupo):
    return any((comum.APP / "gancho.py").as_posix() in h.get("command", "") for h in grupo.get("hooks", []))


def alerta_na_conta(conta, info, ligar):
    """Liga ou desliga o hook desta conta, sem tocar nos hooks de outras ferramentas."""
    arquivo = Path(info["pasta"]) / "settings.json"
    settings = comum.ler(arquivo)
    if arquivo.exists() and not settings:
        print(T("Não consegui ler %s; nada foi alterado nele.") % arquivo)
        return
    hooks = settings.get("hooks", {})
    grupos = [g for g in hooks.get("UserPromptSubmit", []) if not _e_nosso(g)]
    if ligar:
        comando = '"%s" "%s" %s' % (Path(python_estavel()).as_posix(), (comum.APP / "gancho.py").as_posix(), conta)
        grupos.append({"hooks": [{"type": "command", "command": comando, "timeout": 10}]})
    elif len(grupos) == len(hooks.get("UserPromptSubmit", [])):
        return
    if grupos:
        hooks["UserPromptSubmit"] = grupos
    else:
        hooks.pop("UserPromptSubmit", None)
    if hooks:
        settings["hooks"] = hooks
    else:
        settings.pop("hooks", None)
    comum.gravar(arquivo, settings)


def alerta(ligar):
    config = comum.ler(comum.CONFIG)
    for conta, info in config.get("contas", {}).items():
        alerta_na_conta(conta, info, ligar)
    config["aviso_antes"] = bool(ligar)
    comum.gravar(comum.CONFIG, config)


def arquivo_da_skill(info):
    return Path(info["pasta"]) / "skills" / "tokenebb" / "SKILL.md"


def pasta_do_codex():
    """O Codex lê as skills pessoais de ~/.agents/skills."""
    return {"pasta": str(Path.home() / ".agents")}


def nossa_skill(arquivo):
    return comum.APP.as_posix() in arquivo.read_text(encoding="utf-8", errors="ignore")


def instalar_skill(info):
    """Skill do Claude Code e do Codex: pedir em linguagem natural. Não sobrescreve skill alheia."""
    arquivo = arquivo_da_skill(info)
    if arquivo.is_file() and not nossa_skill(arquivo):
        print(T("Já existe outro %s; skill não instalada.") % arquivo)
        return
    comando = '"%s" "%s"' % (Path(python_estavel()).as_posix(), (comum.APP / "tokenebb.py").as_posix())
    modelo = (Path(__file__).resolve().parent / "skill" / "SKILL.md").read_text(encoding="utf-8")
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(modelo.replace("{{CMD}}", comando), encoding="utf-8")


def remover_skill(info):
    arquivo = arquivo_da_skill(info)
    if arquivo.is_file() and nossa_skill(arquivo):
        arquivo.unlink()
        if not any(arquivo.parent.iterdir()):
            arquivo.parent.rmdir()


def iniciar_com_o_sistema():
    programa = str(comum.APP / "tokenebb.py")
    if sys.platform == "darwin":
        PLIST.parent.mkdir(parents=True, exist_ok=True)
        with open(PLIST, "wb") as f:
            plistlib.dump({"Label": ROTULO, "ProgramArguments": [python_estavel(), programa, "serve"],
                           "RunAtLoad": True, "KeepAlive": True,
                           "StandardErrorPath": str(comum.DADOS / "erros.log")}, f)
        alvo = "gui/%d" % os.getuid()
        subprocess.run(["launchctl", "bootout", alvo, str(PLIST)], capture_output=True)
        carregar_agente(PLIST)
    elif os.name == "nt":
        pythonw = Path(python_estavel()).with_name("pythonw.exe")
        WINDOWS.write_text('CreateObject("WScript.Shell").Run """%s"" ""%s"" serve", 0\n'
                           % (pythonw, programa), encoding="utf-16")
        subprocess.Popen([str(pythonw), programa, "serve"])
    else:
        LINUX.parent.mkdir(parents=True, exist_ok=True)
        LINUX.write_text('[Desktop Entry]\nType=Application\nName=Tokenebb\nExec="%s" "%s" serve\n'
                         % (python_estavel(), programa), encoding="utf-8")
        subprocess.Popen([python_estavel(), programa, "serve"], start_new_session=True)


def criar_atalho():
    """Comando `tokenebb` no terminal (macOS/Linux). Não sobrescreve arquivo alheio."""
    if os.name == "nt":
        return
    if ATALHO.exists() and str(comum.APP) not in ATALHO.read_text(encoding="utf-8", errors="ignore"):
        print(T("Já existe outro %s; atalho não criado.") % ATALHO)
        return
    ATALHO.parent.mkdir(parents=True, exist_ok=True)
    ATALHO.write_text('#!/bin/sh\nexec "%s" "%s" "$@"\n' % (python_estavel(), comum.APP / "tokenebb.py"))
    ATALHO.chmod(0o755)


def instalar_bandeja():
    """Ícone na bandeja: PowerShell no Windows, GTK + AppIndicator no Linux."""
    if os.name == "nt":
        script = comum.APP / "menubar" / "windows" / "Tokenebb.ps1"
        linha = 'powershell -NoProfile -STA -ExecutionPolicy Bypass -WindowStyle Hidden -File ""%s""' % script
        WINDOWS_MENU.write_text('CreateObject("WScript.Shell").Run "%s", 0\n' % linha, encoding="utf-16")
        subprocess.Popen(["wscript", str(WINDOWS_MENU)])
        return
    script = comum.APP / "menubar" / "linux" / "tokenebb_menu.py"
    pronto = subprocess.run([python_estavel(), "-c", "import sys; sys.path.insert(0, sys.argv[1]); "
                             "import tokenebb_menu; tokenebb_menu.carregar_gtk()", str(script.parent)],
                            capture_output=True)
    if pronto.returncode:
        print(T("Ícone da bandeja não instalado. No Ubuntu/Debian: sudo apt install python3-gi gir1.2-ayatanaappindicator3-0.1 libnotify-bin"))
        return
    LINUX_MENU.parent.mkdir(parents=True, exist_ok=True)
    LINUX_MENU.write_text('[Desktop Entry]\nType=Application\nName=Tokenebb Tray\nExec="%s" "%s"\n'
                          % (python_estavel(), script), encoding="utf-8")
    subprocess.Popen([python_estavel(), str(script)], start_new_session=True)


def instalar_menu():
    """Compila o app da barra de menu no macOS; nos outros sistemas, instala o ícone da bandeja."""
    if sys.platform != "darwin":
        return instalar_bandeja()
    if subprocess.run(["xcrun", "--find", "swiftc"], capture_output=True).returncode:
        print(T("Sem o Swift: app de menu não instalado (rode `xcode-select --install`)."))
        return
    conteudo = APP_MENU / "Contents"
    programa = conteudo / "MacOS" / "Tokenebb"
    programa.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["launchctl", "bootout", "gui/%d/%s" % (os.getuid(), ROTULO_MENU)], capture_output=True)
    fonte = Path(__file__).resolve().parent / "menubar" / "Tokenebb.swift"
    subprocess.run(["xcrun", "swiftc", "-O", "-o", str(programa), str(fonte)], check=True)
    recursos = conteudo / "Resources"
    recursos.mkdir(exist_ok=True)
    shutil.copy2(str(fonte.with_name("Tokenebb.icns")), str(recursos / "Tokenebb.icns"))
    with open(conteudo / "Info.plist", "wb") as f:
        plistlib.dump({"CFBundleName": "Tokenebb", "CFBundleIdentifier": ROTULO_MENU,
                       "CFBundleExecutable": "Tokenebb", "CFBundleIconFile": "Tokenebb", "CFBundlePackageType": "APPL",
                       "LSUIElement": True,
                       "NSAppTransportSecurity": {"NSAllowsLocalNetworking": True}}, f)
    subprocess.run(["codesign", "--force", "--sign", "-", str(APP_MENU)], check=True, capture_output=True)
    with open(PLIST_MENU, "wb") as f:  # sem KeepAlive: "Sair" fecha de verdade
        plistlib.dump({"Label": ROTULO_MENU, "ProgramArguments": [str(programa)], "RunAtLoad": True}, f)
    carregar_agente(PLIST_MENU)


def carregar_agente(plist):
    """O bootout é assíncrono: tenta o bootstrap algumas vezes."""
    for _ in range(10):
        if not subprocess.run(["launchctl", "bootstrap", "gui/%d" % os.getuid(), str(plist)],
                              capture_output=True).returncode:
            return
        time.sleep(0.5)
    print(T("Não consegui iniciar %s; ele abre no próximo login.") % plist.name)


def remover():
    for conta, info in comum.ler(comum.CONFIG).get("contas", {}).items():
        alerta_na_conta(conta, info, False)
        desligar_conta(info)
        remover_skill(info)
    remover_skill(pasta_do_codex())
    if sys.platform == "darwin":
        subprocess.run(["launchctl", "bootout", "gui/%d" % os.getuid(), str(PLIST)], capture_output=True)
    if sys.platform == "darwin":
        subprocess.run(["launchctl", "bootout", "gui/%d/%s" % (os.getuid(), ROTULO_MENU)], capture_output=True)
        shutil.rmtree(str(APP_MENU), ignore_errors=True)
    for arquivo in (PLIST, PLIST_MENU, LINUX, WINDOWS, LINUX_MENU, WINDOWS_MENU, ATALHO):
        if arquivo.is_file():
            arquivo.unlink()
    print(T("Removido. Se o painel ainda estiver aberto no Windows/Linux, ele fecha ao reiniciar."))


def migrar(casa=None, sistema=sys.platform):
    """O projeto se chamava Tokentide: desliga a instalação antiga e leva os dados junto."""
    casa = casa or Path.home()
    antigo = casa / ".tokentide"
    if comum.DADOS != casa / ".tokenebb" or comum.DADOS.exists() or not antigo.is_dir():
        return False
    agentes = casa / "Library" / "LaunchAgents"
    autostart = casa / ".config" / "autostart"
    for rotulo in ("io.github.tokentide", "io.github.tokentide.menu"):
        arquivo = agentes / (rotulo + ".plist")
        if sistema == "darwin" and arquivo.is_file():
            subprocess.run(["launchctl", "bootout", "gui/%d/%s" % (os.getuid(), rotulo)], capture_output=True)
            arquivo.unlink()
    for arquivo in (autostart / "tokentide.desktop", autostart / "tokentide-menu.desktop",
                    WINDOWS.with_name("tokentide.vbs"), WINDOWS.with_name("tokentide-menu.vbs")):
        if arquivo.is_file():
            arquivo.unlink()
    atalho = casa / ".local" / "bin" / "tokentide"
    if atalho.is_file() and str(antigo) in atalho.read_text(encoding="utf-8", errors="ignore"):
        atalho.unlink()
    shutil.rmtree(str(casa / "Applications" / "Tokentide.app"), ignore_errors=True)
    antigo.rename(comum.DADOS)
    shutil.rmtree(str(comum.APP), ignore_errors=True)  # a cópia antiga do programa
    return True


def main(args=None):
    args = sys.argv[1:] if args is None else args
    if "--remover" in args:
        return remover()
    migrar()
    if "idioma" not in comum.ler(comum.CONFIG):
        textos.definir(textos.detectar())
    contas = comum.ler(comum.CONFIG).get("contas", {})
    for arg in args:
        conta, _, pasta = arg.partition("=")
        pasta = Path(pasta).expanduser().resolve()
        if not conta.replace("-", "").isalnum() or not pasta.is_dir():
            sys.exit(T("Conta inválida: %s (use nome=pasta)") % arg)
        contas.setdefault(conta, {"nome": "Claude (%s)" % conta})["pasta"] = str(pasta)
    if not contas:  # primeira instalação sem contas informadas
        contas = detectar_contas(Path.home())
        for info in contas.values():
            print(T("Encontrei %s em %s") % (info["nome"], info["pasta"]))
    print(T("Codex: encontrado") if (fontes.CODEX / "sessions").is_dir() else T("Codex: não encontrado"))

    comum.APP.mkdir(parents=True, exist_ok=True)
    origem = Path(__file__).resolve().parent
    for nome in ARQUIVOS:
        destino = comum.APP / nome
        if (origem / nome).resolve() != destino.resolve():  # já rodando da cópia instalada
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(origem / nome), str(destino))

    mudancas = [ligar_conta(conta, info) for conta, info in contas.items()]
    config = comum.ler(comum.CONFIG)
    config.update(contas=contas, path=os.environ.get("PATH", ""))
    comum.gravar(comum.CONFIG, config)  # guarda a barra original antes de trocar
    for arquivo, settings in mudancas:
        comum.gravar(arquivo, settings)
    for info in contas.values():
        instalar_skill(info)
    if (fontes.CODEX / "sessions").is_dir():
        instalar_skill(pasta_do_codex())
    criar_atalho()
    iniciar_com_o_sistema()
    instalar_menu()
    print(T("Instalado. Painel em %s") % ("http://127.0.0.1:%d" % comum.PORTA))


if __name__ == "__main__":
    main()
