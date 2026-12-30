"""Versão de terminal do painel."""
import os
import sys
import time

import escolha
import fontes
import sessoes
from textos import T

LARGURA = 24
def titulo(nome):
    return T("5 horas") if nome == "5h" else T("semana") if nome == "semana" else nome


def duracao(segundos):
    s = max(0, int(segundos))
    d, h, m = s // 86400, s % 86400 // 3600, s % 3600 // 60
    if d:
        return "%dd %dh" % (d, h)
    return "%dh %02dmin" % (h, m) if h else "%dmin" % m


def tela(contas, cor=None, agora=None):
    cor = sys.stdout.isatty() and "NO_COLOR" not in os.environ if cor is None else cor
    agora = time.time() if agora is None else agora

    def pintar(codigo, texto):
        return "\033[%sm%s\033[0m" % (codigo, texto) if cor else texto

    linhas = []
    if not contas:
        return T("Nenhuma conta ainda. Use o Claude Code ou o Codex uma vez e rode: tokenebb install")
    for conta in contas:
        linhas.append(pintar("1", conta["nome"]))
        if not conta["janelas"]:
            linhas.extend("  " + l for l in conta.get("linhas") or [T("sem dados ainda")])
        for nome, j in conta["janelas"].items():
            usado = 0 if j["renovada"] else min(100, round(j["usado"]))
            cheio = round(usado * LARGURA / 100)
            barra = pintar("31" if usado >= 80 else "33" if usado >= 50 else "32", "█" * cheio)
            quando = T("renovada") if j["renovada"] else T("renova em %s") % duracao(j["renova"] - agora)
            if j.get("acaba"):
                quando += " · " + T("no ritmo atual acaba %s") % time.strftime("%d/%m %H:%M", time.localtime(j["acaba"]))
            linhas.append("  %-8s %s%s %s · %s" % (titulo(nome), barra, "░" * (LARGURA - cheio),
                                                 T("%3d%% livre") % (100 - usado), quando))
        linhas.append("")
    return "\n".join(linhas).rstrip()


def sugestao(contas, agora=None):
    agora = time.time() if agora is None else agora
    melhor, valor = escolha.escolher(contas, agora)
    if melhor:
        return T("Use agora: %s (%.0f%% livre na janela mais apertada)") % (melhor["nome"], valor)
    if valor:
        return T("Tudo esgotado. A primeira volta em %s.") % duracao(valor - agora)
    return T("Sem dados suficientes para sugerir.")


def curto(n):
    for corte, sufixo in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if n >= corte:
            return "%.1f%s" % (n / corte, sufixo)
    return str(int(n))


def projetos(contas):
    nomes = {c["id"]: c["nome"] for c in contas}
    linhas = []
    for conta, info in sessoes.por_projeto(contas).items():
        usado = info["usado"]
        linhas.append(nomes[conta] if usado is None else T("%s · %.0f%% da semana usados") % (nomes[conta], usado))
        for p in info["projetos"]:
            parte = "" if p["limite"] is None else T(" ≈ %.0f%% do limite") % p["limite"]
            linhas.append(T("  %3.0f%% do gasto%s  %s") % (p["fatia"] * 100, parte, p["pasta"]))
            linhas.append(T("       %d sessões · %d pedidos · entrada %s · saída %s · cache %s")
                          % (p["sessoes"], p["pedidos"], curto(p["entrada"] + p["cache_escrita"]),
                             curto(p["saida"]), curto(p["cache_leitura"])))
        linhas.append("")
    if not linhas:
        return T("Sem sessões nos últimos 7 dias.")
    return "\n".join(linhas) + T("Estimativa pelos tokens registrados neste computador; ignora a diferença entre modelos.")


# Aba "Comandos" do painel. (comando, o que faz)
COMANDOS = [
    ("Ver limites", [
        ("tokenebb", "Limites de todas as contas e qual usar agora"),
        ("tokenebb watch", "Atualiza a tela a cada 15 segundos (Ctrl+C sai)"),
        ("tokenebb json", "Os limites em JSON, para scripts"),
        ("tokenebb pick", "Qual conta usar agora"),
        ("tokenebb pick --id", "Só o identificador da conta, para scripts"),
        ("tokenebb projects", "Quais projetos gastaram o limite da semana"),
        ("tokenebb plan", "Dá para começar uma tarefa grande agora?")]),
    ("Passar o bastão", [
        ("tokenebb handoff", "Resume a sessão mais recente da pasta atual"),
        ("tokenebb handoff --from claude", "Força o resumo da sessão do Claude"),
        ("tokenebb handoff --from codex", "Força o resumo da sessão do Codex")]),
    ("Fila da renovação", [
        ('tokenebb queue add codex "tarefa"', "Roda na pasta atual quando o limite voltar, só lendo"),
        ('tokenebb queue add codex "tarefa" --edit', "O mesmo, podendo alterar arquivos"),
        ("tokenebb queue", "Lista as tarefas"),
        ("tokenebb queue log <id>", "Mostra o que a IA respondeu"),
        ("tokenebb queue remove <id>", "Tira a tarefa da fila")]),
    ("Sistema", [
        ("tokenebb lang en", "Troca o idioma"),
        ("tokenebb report", "Relatório da semana"),
        ("tokenebb budget 30", "Este projeto pode usar até 30% da semana"),
        ("tokenebb auto-handoff on", "Deixa o resumo pronto quando o limite chega a 90%"),
        ("tokenebb phone on", "Avisos de limite no celular, pelo ntfy.sh"),
        ("tokenebb github on", "Mostra um cartão de uso no seu perfil do GitHub"),
        ("tokenebb breaks 50", "Lembra de fazer pausa e beber água a cada 50 min de uso"),
        ("tokenebb accounts", "Lista as IAs e quais estão escondidas"),
        ("tokenebb hide codex", "Esconde uma IA do painel, dos menus e dos avisos"),
        ("tokenebb show codex", "Volta a mostrar"),
        ("tokenebb test", "Manda uma notificação de teste"),
        ("tokenebb doctor", "Diz o que falta quando os números não aparecem"),
        ("tokenebb warn on", "Aviso no Claude Code quando o limite passa de 90%"),
        ("tokenebb telegram on", "Avisos de limite no Telegram, com o seu bot"),
        ("tokenebb updates on", "Avisa quando sair uma versão nova"),
        ("tokenebb serve", "Liga o painel à mão (o instalador já deixa ligado)"),
        ("python3 instalar.py", "Instala ou atualiza, na pasta do projeto"),
        ("python3 instalar.py --remover", "Desinstala, mantendo os dados")]),
]


def comandos():
    return [[T(grupo), [[T(c), T(d)] for c, d in itens]] for grupo, itens in COMANDOS]


def acompanhar():
    try:
        while True:
            print("\033[2J\033[H" + tela(fontes.todas()), flush=True)
            time.sleep(15)
    except KeyboardInterrupt:
        pass
