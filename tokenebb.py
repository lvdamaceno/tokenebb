"""Tokenebb: limites de uso das suas IAs, no terminal e no navegador.

tokenebb install [conta=pasta]   liga o painel, os avisos e a coleta
tokenebb uninstall    desfaz a instalação
tokenebb              mostra os limites agora
tokenebb watch        atualiza a tela a cada 15 s (Ctrl+C sai)
tokenebb json         saída para scripts
tokenebb test         manda uma notificação de teste
tokenebb lang pt|en   troca o idioma
tokenebb accounts     lista as IAs (● visível, ○ escondida)
tokenebb hide <id>    esconde uma IA
tokenebb show <id>    volta a mostrar
tokenebb pick [--id]  qual conta usar agora
tokenebb projects     quais projetos gastaram o limite da semana
tokenebb handoff [--from claude|codex]
                       resume a sessão deste projeto para continuar em outra IA
tokenebb queue add <conta> "tarefa" [--edit]
                       roda a tarefa neste diretório quando o limite voltar
tokenebb queue [list | log <id> | remove <id> | up <id>]
tokenebb report       relatório da semana
tokenebb budget <%|off>   orçamento semanal do projeto da pasta atual
tokenebb auto-handoff on|off   resumo pronto ao chegar a 90%
tokenebb phone on|off|test     avisos de limite no celular (ntfy.sh)
tokenebb github [on|off|now]   cartão de uso no seu perfil do GitHub
tokenebb doctor       confere a instalação e diz o que falta
tokenebb plan         dá para começar uma tarefa grande agora?
tokenebb warn on|off  aviso no Claude Code quando o limite passa de 90%
tokenebb telegram on|off|test   avisos de limite no Telegram (com o seu bot)
tokenebb updates on|off         aviso de versão nova (consulta o GitHub 1x por dia)
tokenebb breaks <min|off>      lembrete de pausa, água e alongamento (padrão: 50)
tokenebb serve        painel em http://127.0.0.1:8765, avisos e fila (o instalador já liga)
"""
import json
import os
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import avisos
import comum
import extras
import perfil
import escolha
import fila
import terminal
import fontes
import sessoes
import textos
from textos import T

PAGINA = Path(__file__).with_name("painel.html")
CACHE = {"quando": 0, "projetos": {}}  # ler as sessões é caro: no máximo a cada 5 min

AJUDA_EN = """Tokenebb: your AI usage limits, in the terminal and the browser.

tokenebb install [name=folder]   sets up dashboard, alerts and collection
tokenebb uninstall    undoes the setup
tokenebb              current limits
tokenebb watch        refreshes every 15 s (Ctrl+C quits)
tokenebb json         output for scripts
tokenebb test         sends a test notification
tokenebb lang pt|en   changes the language
tokenebb accounts     lists the AIs (● shown, ○ hidden)
tokenebb hide <id>    hides an AI
tokenebb show <id>    shows it again
tokenebb pick [--id]  which account to use now
tokenebb projects     which projects used up the weekly limit
tokenebb handoff [--from claude|codex]
                       summarizes this project's session to continue in another AI
tokenebb queue add <account> "task" [--edit]
                       runs the task in this folder when the limit is back
tokenebb queue [list | log <id> | remove <id>]
tokenebb queue up <id>   moves a task to the front
tokenebb report       weekly report
tokenebb budget <%|off>   weekly budget for the project in this folder
tokenebb auto-handoff on|off   summary ready at 90%
tokenebb phone on|off|test     limit alerts on your phone (ntfy.sh)
tokenebb github [on|off|now]   usage card on your GitHub profile
tokenebb doctor       checks the setup and says what is missing
tokenebb plan         is it a good time to start a big task?
tokenebb warn on|off  warning in Claude Code when the limit passes 90%
tokenebb telegram on|off|test   limit alerts on Telegram (with your own bot)
tokenebb updates on|off         new version notice (asks GitHub once a day)
tokenebb breaks <min|off>      reminder to pause, drink water and stretch (default: 50)
tokenebb serve        dashboard, alerts and queue (the installer already starts it)"""


def ajuda():
    return AJUDA_EN if textos.idioma() == "en" else __doc__


def projetos_recentes():
    if time.time() - CACHE["quando"] > 120:
        CACHE["projetos"] = sessoes.por_projeto(fontes.todas())
        CACHE["quando"] = time.time()
    return CACHE["projetos"]


def fila_nova(pedido):
    # Mesma regra do bastão: só pastas que já têm sessão.
    if not any(s["pasta"] == pedido["pasta"] for s in sessoes.recentes(limite=30)):
        return {"erro": T("Escolha um projeto da lista.")}
    contas = {c["id"]: c for c in fontes.todas(com_ocultas=True)}
    texto = str(pedido["texto"]).strip()
    if pedido["conta"] not in contas or not texto:
        return {"erro": T("Escolha a conta e escreva a tarefa.")}
    return {"tarefa": fila.adicionar(contas[pedido["conta"]], texto, pedido["pasta"],
                                     pedido.get("editar") is True)["id"]}


def fila_remover(pedido):
    return {"ok": fila.remover(str(pedido["id"]))}


def fila_log(pedido):
    ident = str(pedido["id"])
    registro = fila.FILA / (ident + ".log")
    if not ident.isalnum() or not registro.is_file():
        return {"log": T("Sem registro ainda.")}
    return {"log": registro.read_text(encoding="utf-8", errors="replace")[-20000:]}


def trocar_idioma(pedido):
    textos.definir(pedido["idioma"])
    return {"ok": True}


def trocar_visivel(pedido):
    if pedido["id"] not in {c["id"] for c in fontes.todas(com_ocultas=True)}:
        raise ValueError(T("Conta desconhecida."))
    fontes.mostrar(pedido["id"], bool(pedido["visivel"]))
    CACHE["quando"] = 0


def fila_subir(pedido):
    return {"ok": fila.subir(str(pedido["id"]))}


def ajustes():
    config = comum.ler(comum.CONFIG)
    return {"bastao_auto": bool(config.get("bastao_auto")), "celular": config.get("celular"),
            "orcamentos": config.get("orcamentos", {}), "orcamento_ligado": config.get("orcamento_ligado", True), "pausas": extras.intervalo_de_pausa(), "github": perfil.ligado(),
            "telegram": bool(config.get("telegram")), "aviso_antes": bool(config.get("aviso_antes")),
            "avisar_versao": bool(config.get("avisar_versao")), "versao_nova": extras.versao_nova()}


def mudar_ajustes(pedido):
    if "github" in pedido:
        if pedido["github"] is not True:
            perfil.ligar(False)
        else:
            try:
                linha = perfil.atualizar()
                perfil.ligar(True)
                return dict(ajustes(), github_linha=linha)
            except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as erro:
                return dict(ajustes(), github_erro=str(erro))
    if "orcamento_ligado" in pedido:
        config = comum.ler(comum.CONFIG)
        config["orcamento_ligado"] = pedido["orcamento_ligado"] is True
        comum.gravar(comum.CONFIG, config)
    if "bastao_auto" in pedido:
        config = comum.ler(comum.CONFIG)
        config["bastao_auto"] = pedido["bastao_auto"] is True
        comum.gravar(comum.CONFIG, config)
    if "pausas" in pedido:
        extras.definir_pausa(float(pedido["pausas"]))
    if "avisar_versao" in pedido:
        config = comum.ler(comum.CONFIG)
        config["avisar_versao"] = pedido["avisar_versao"] is True
        comum.gravar(comum.CONFIG, config)
    if "aviso_antes" in pedido:
        import instalar
        instalar.alerta(pedido["aviso_antes"] is True)
    if pedido.get("telegram") is False:  # ligar só pelo terminal, onde o token é digitado
        extras.desligar_telegram()
    if "celular" in pedido:
        extras.celular(pedido["celular"] is True)
    return ajustes()


def orcamento(pedido):
    pasta, pct = str(pedido["pasta"]), float(pedido["pct"])
    if pct > 0 and not any(s["pasta"] == pasta for s in sessoes.recentes(limite=30)):
        return {"erro": T("Escolha um projeto da lista.")}
    extras.definir_orcamento(pasta, pct)
    return ajustes()


def dados_do_relatorio():
    contas = fontes.todas()
    return {"semanas": extras.semanas(contas), "nomes": {c["id"]: c["nome"] for c in contas},
            "texto": extras.relatorio(contas, projetos_recentes())}


ACOES = {"/api/idioma": trocar_idioma,
         "/api/ajustes": mudar_ajustes, "/api/orcamento": orcamento, "/api/fila/subir": fila_subir,
         "/api/visivel": trocar_visivel,
         "/api/bastao": lambda p: bastao(p["pasta"], p["conta"]),
         "/api/fila": fila_nova, "/api/fila/remover": fila_remover, "/api/fila/log": fila_log}


class Painel(BaseHTTPRequestHandler):
    def local(self):
        # Recusa outros Host: impede que um site alcance o painel por DNS rebinding.
        return self.headers.get("Host") in ("127.0.0.1:%d" % comum.PORTA, "localhost:%d" % comum.PORTA)

    def do_POST(self):
        # O cabeçalho próprio e o Origin impedem que outro site dispare a ação.
        if (not self.local() or self.headers.get("X-Tokenebb") != "1"
                or self.headers.get("Origin") != "http://" + self.headers.get("Host")):
            return self.send_error(403)
        if self.path not in ACOES:
            return self.send_error(404)
        try:
            tamanho = min(int(self.headers.get("Content-Length", 0)), 65536)
            pedido = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            resposta = ACOES[self.path](pedido)
        except PermissionError:
            resposta = {"erro": T("O sistema bloqueou o acesso à pasta. Libere o Python em Ajustes > Privacidade > Arquivos e Pastas, ou rode `tokenebb handoff` nela.")}
        except (OSError, ValueError, KeyError, TypeError) as erro:
            resposta = {"erro": str(erro)}
        self.responder("application/json", json.dumps(resposta).encode("utf-8"))

    def do_GET(self):
        if not self.local():
            return self.send_error(403)
        self.path = self.path.split("?")[0]
        if self.path == "/api/menu":
            autorizado = self.headers.get("X-Tokenebb-Menu") == "1"
            entregar = avisos.consulta_do_menu(autorizado) if "X-Tokenebb-Menu" in self.headers else []
            self.json({"avisos": entregar})
        elif self.path == "/":
            self.responder("text/html", pagina())
        elif self.path == "/api/sessoes":
            self.json(sessoes.recentes(limite=30))
        elif self.path == "/api/projetos":
            self.json(projetos_recentes())
        elif self.path == "/api/ajustes":
            self.json(ajustes())
        elif self.path == "/api/recordes":
            self.json(perfil.recordes())
        elif self.path == "/api/relatorio":
            self.json(dados_do_relatorio())
        elif self.path == "/api/comandos":
            self.json(terminal.comandos())
        elif self.path == "/api":
            contas = fontes.todas()
            melhor, _ = escolha.escolher(contas)
            self.json({"idioma": textos.idioma(), "contas": contas, "sugestao": terminal.sugestao(contas),
                       "melhor": melhor["id"] if melhor else None, "fila": fila.tarefas(), "plano": extras.planejar(contas),
                       "todas": [{"id": c["id"], "nome": c["nome"], "visivel": c["id"] not in fontes.ocultas()}
                                 for c in fontes.todas(com_ocultas=True)]})
        else:
            self.send_error(404)

    def json(self, dados):
        self.responder("application/json", json.dumps(dados).encode("utf-8"))

    def responder(self, tipo, corpo):
        self.send_response(200)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


def pagina():
    dados = "const IDIOMA = %s, EN = %s;" % (json.dumps(textos.idioma()), json.dumps(textos.EN))
    return PAGINA.read_text(encoding="utf-8").replace("/*TEXTOS*/", dados.replace("</", "<\\/")).encode("utf-8")


def comando_para_continuar(origem, arquivo):
    return '%s "%s"' % (abrir_claude() if origem == "codex" else "codex", T("Leia %s e continue") % arquivo)


def bastao(pasta, conta):
    # Só pastas que já têm sessão: o painel não escreve em caminho arbitrário.
    if not any(s["pasta"] == pasta and s["conta"] == conta for s in sessoes.recentes()):
        return {"erro": T("Essa sessão não está mais na lista. Recarregue a página.")}
    feito = sessoes.passar_bastao(pasta, conta)
    if not feito:
        return {"erro": T("Não há conversa para resumir nessa sessão.")}
    destino, origem = feito
    return {"arquivo": str(destino), "resumo": destino.read_text(encoding="utf-8"),
            "comando": 'cd "%s" && %s' % (destino.parent, comando_para_continuar(origem, destino.name))}


def vigiar():
    projetos, lidos_em = {}, 0
    while True:
        try:
            estado = comum.ler(comum.AVISOS)
            agora = time.time()
            contas = fontes.todas(agora)
            extras.registrar(contas, agora)
            limites = avisos.avaliar(contas, estado, agora)
            outros = extras.bastao_automatico(contas, estado, agora)
            outros += extras.relatorio_de_sexta(contas, estado, agora)
            if comum.ler(comum.CONFIG).get("orcamentos"):
                if agora - lidos_em > 600:  # ler as sessões é caro
                    projetos, lidos_em = sessoes.por_projeto(contas), agora
                outros += extras.estouros(projetos, estado)
            outros += extras.pausa(estado, extras.em_atividade(agora), agora)
            outros += extras.procurar_versao(estado, agora)
            try:
                perfil.acompanhar(contas, estado, agora)
                perfil.diario(contas, estado, agora)
            except Exception as erro:
                print("perfil:", erro, file=sys.stderr)
            comum.gravar(comum.AVISOS, estado)
            for titulo, texto in limites + outros:
                avisos.notificar(titulo, texto)
            for titulo, texto in limites:  # só limites vão ao celular, sem nomes de projeto
                extras.mandar_para_celular(titulo, texto)
                extras.mandar_para_telegram(titulo, texto)
        except Exception as erro:  # o vigia não pode morrer por um arquivo estranho
            print("vigia:", erro, file=sys.stderr)
        time.sleep(30)


def abrir_claude():
    for info in comum.ler(comum.CONFIG).get("contas", {}).values():
        if Path(info["pasta"]) != Path.home() / ".claude":
            return 'env CLAUDE_CONFIG_DIR="%s" claude' % info["pasta"]
        break
    return "claude"


def comando_fila(args):
    acao = args[0] if args else "list"
    if acao == "add":
        editar = "--edit" in args
        resto = [a for a in args[1:] if a != "--edit"]
        contas = {c["id"]: c for c in fontes.todas(com_ocultas=True)}
        if len(resto) != 2 or resto[0] not in contas:
            sys.exit(T('Uso: tokenebb queue add <%s> "tarefa" [--edit]') % "|".join(contas))
        try:
            t = fila.adicionar(contas[resto[0]], resto[1], os.getcwd(), editar)
        except ValueError as erro:
            sys.exit(str(erro))
        print(T("Na fila (%s). Roda a partir de %s, %s.") % (
            t["id"], time.strftime("%d/%m %H:%M", time.localtime(t["apos"])),
            T("podendo editar arquivos") if editar else T("só lendo (use --edit para permitir edições)")))
    elif acao == "list":
        for t in fila.tarefas():
            print("%s  %-12s %s  %s  %s" % (t["id"], T(t["estado"]), time.strftime(
                "%d/%m %H:%M", time.localtime(t["apos"])), t["conta"], t["texto"][:60]))
        if not fila.tarefas():
            print(T("Fila vazia."))
    elif acao == "up" and len(args) == 2:
        print(T("Tarefa na frente.") if fila.subir(args[1]) else T("Não encontrei essa tarefa."))
    elif acao in ("log", "remove") and len(args) == 2 and args[1].isalnum():
        if acao == "remove":
            print(T("Removida.") if fila.remover(args[1]) else T("Não encontrei essa tarefa."))
        else:
            registro = fila.FILA / (args[1] + ".log")
            print(registro.read_text(encoding="utf-8", errors="replace") if registro.is_file() else T("Sem registro ainda."))
    else:
        sys.exit(ajuda())


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if os.name == "nt":
        os.system("")  # liga as cores ANSI no console antigo
    comando = sys.argv[1] if len(sys.argv) > 1 else "status"
    if comando == "status":
        contas = fontes.todas()
        print(terminal.tela(contas) + "\n\n" + terminal.sugestao(contas))
    elif comando == "accounts":
        escondidas = fontes.ocultas()
        for c in fontes.todas(com_ocultas=True):
            print("%s  %-24s %s" % ("○" if c["id"] in escondidas else "●", c["id"], c["nome"]))
    elif comando in ("show", "hide"):
        ids = [c["id"] for c in fontes.todas(com_ocultas=True)]
        if len(sys.argv) != 3 or sys.argv[2] not in ids:
            sys.exit(T("Uso: tokenebb show|hide <%s>") % "|".join(ids))
        fontes.mostrar(sys.argv[2], comando == "show")
    elif comando == "report":
        contas = fontes.todas()
        print(extras.relatorio(contas, sessoes.por_projeto(contas)))
    elif comando == "github":
        acao = sys.argv[2] if len(sys.argv) > 2 else "preview"
        if acao == "off":
            perfil.ligar(False)
        elif acao in ("on", "now"):
            try:
                linha = perfil.atualizar()
            except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as erro:
                sys.exit(str(erro))
            if acao == "on":
                perfil.ligar(True)
            print(T("Cartão enviado. Cole esta linha no README do seu perfil:"))
            print(linha)
        else:
            comum.DADOS.mkdir(parents=True, exist_ok=True)
            perfil.PREVIA.write_text(perfil.cartao(perfil.recordes()), encoding="utf-8")
            print(T("Prévia em %s. Para publicar no seu perfil: tokenebb github on") % perfil.PREVIA)
    elif comando == "budget":
        if len(sys.argv) != 3 or not (sys.argv[2] == "off" or sys.argv[2].isdigit()):
            sys.exit(T("Uso: tokenebb budget <%|off>  (na pasta do projeto)"))
        extras.definir_orcamento(os.getcwd(), 0 if sys.argv[2] == "off" else int(sys.argv[2]))
    elif comando == "auto-handoff":
        if sys.argv[2:] not in (["on"], ["off"]):
            sys.exit(T("Uso: tokenebb %s on|off") % comando)
        mudar_ajustes({"bastao_auto": sys.argv[2] == "on"})
    elif comando == "breaks":
        if len(sys.argv) != 3 or not (sys.argv[2] == "off" or sys.argv[2].isdigit()):
            sys.exit(T("Uso: tokenebb breaks <minutos|off>"))
        extras.definir_pausa(0 if sys.argv[2] == "off" else int(sys.argv[2]))
    elif comando == "phone":
        acao = sys.argv[2] if len(sys.argv) > 2 else ""
        if acao == "on":
            print(T("Instale o app ntfy no celular e assine este tópico: %s") % extras.celular(True))
            print(T("Os avisos de limite (nomes das contas e percentuais) passam pelo serviço ntfy.sh."))
        elif acao == "off":
            extras.celular(False)
        elif acao == "test":
            if not extras.mandar_para_celular("Tokenebb", T("Notificações funcionando.")):
                sys.exit(T("Não consegui enviar. Ligue antes com: tokenebb phone on"))
        else:
            sys.exit(T("Uso: tokenebb %s on|off") % "phone" + "|test")
    elif comando == "doctor":
        import diagnostico
        print(diagnostico.texto())
    elif comando == "plan":
        for item in extras.planejar(fontes.todas()):
            print("%s: %s" % (item["nome"], item["texto"]))
    elif comando == "warn":
        if sys.argv[2:] not in (["on"], ["off"]):
            sys.exit(T("Uso: tokenebb %s on|off") % comando)
        import instalar
        instalar.alerta(sys.argv[2] == "on")
    elif comando == "updates":
        if sys.argv[2:] not in (["on"], ["off"]):
            sys.exit(T("Uso: tokenebb %s on|off") % comando)
        mudar_ajustes({"avisar_versao": sys.argv[2] == "on"})
    elif comando == "telegram":
        acao = sys.argv[2] if len(sys.argv) > 2 else ""
        if acao == "on":
            import getpass  # o token não fica no histórico do terminal
            print(T("Crie um bot no @BotFather, mande uma mensagem para ele e cole o token aqui."))
            try:
                extras.conectar_telegram(getpass.getpass("Token: ").strip())
            except ValueError as erro:
                sys.exit(str(erro))
            extras.mandar_para_telegram("Tokenebb", T("Notificações funcionando."))
        elif acao == "off":
            extras.desligar_telegram()
        elif acao == "test":
            if not extras.mandar_para_telegram("Tokenebb", T("Notificações funcionando.")):
                sys.exit(T("Não consegui enviar. Ligue antes com: tokenebb telegram on"))
        else:
            sys.exit(T("Uso: tokenebb %s on|off") % "telegram" + "|test")
    elif comando == "watch":
        terminal.acompanhar()
    elif comando == "json":
        print(json.dumps({"contas": fontes.todas()}, ensure_ascii=False, indent=2))
    elif comando == "test":
        avisos.notificar("Tokenebb", T("Notificações funcionando."))
    elif comando == "pick":
        contas = fontes.todas()
        if "--id" in sys.argv:
            melhor, _ = escolha.escolher(contas)
            if not melhor:
                sys.exit(1)
            print(melhor["id"])
        else:
            print(terminal.sugestao(contas))
    elif comando == "projects":
        print(terminal.projetos(fontes.todas()))
    elif comando == "handoff":
        de = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv[:-1] else None
        feito = sessoes.passar_bastao(os.getcwd(), de)
        if not feito:
            sys.exit(T("Nenhuma sessão encontrada para este diretório."))
        destino, origem = feito
        print(T("Resumo de %s salvo em %s") % (origem, destino))
        print(T("Revise o arquivo: ao continuar, o conteúdo vai para a outra IA."))
        print(T("Continuar com:  %s") % comando_para_continuar(origem, destino.name))
    elif comando == "queue":
        comando_fila(sys.argv[2:])
    elif comando in ("install", "uninstall"):
        import instalar
        instalar.main(["--remover"] if comando == "uninstall" else sys.argv[2:])
    elif comando == "lang":
        if sys.argv[2:] not in (["pt"], ["en"]):
            sys.exit(T("Uso: tokenebb lang pt|en"))
        textos.definir(sys.argv[2])
    elif comando == "serve":
        servidor = ThreadingHTTPServer(("127.0.0.1", comum.PORTA), Painel)
        threading.Thread(target=vigiar, daemon=True).start()
        threading.Thread(target=fila.vigiar, daemon=True).start()
        print(T("Tokenebb em %s") % ("http://127.0.0.1:%d" % comum.PORTA))
        servidor.serve_forever()
    else:
        sys.exit(ajuda())


if __name__ == "__main__":
    main()
