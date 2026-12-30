"""Barra de status do Claude Code: salva os limites da conta e mostra a barra.

Uso (configurado pelo instalar.py):  python coletor.py <conta>
"""
import json
import subprocess
import sys
import time

import comum
from textos import T


def mesclar(antiga, nova):
    """Várias sessões abertas reportam valores de momentos diferentes.

    Janela mais nova vence; na mesma janela, vale o maior uso.
    """
    if not antiga:
        return nova
    diferenca = nova["renova"] - antiga["renova"]
    if diferenca > 600:
        return nova
    if diferenca < -600:
        return antiga
    return nova if nova["usado"] >= antiga["usado"] else antiga


def salvar(conta, entrada):
    limites = entrada.get("rate_limits") or {}
    arquivo = comum.CLAUDE / (conta + ".json")
    atual = comum.ler(arquivo)
    janelas = atual.get("janelas", {})
    mudou = False
    for nome, chave in comum.JANELAS.items():
        dado = limites.get(chave) or {}
        usado, renova = dado.get("used_percentage"), dado.get("resets_at")
        if usado is None or renova is None:
            continue
        janelas[nome] = mesclar(janelas.get(nome), {"usado": usado, "renova": renova})
        mudou = True
    if mudou:
        comum.gravar(arquivo, {"janelas": janelas, "atualizado": time.time()})


def resumo(entrada):
    partes = []
    for nome, chave in comum.JANELAS.items():
        usado = ((entrada.get("rate_limits") or {}).get(chave) or {}).get("used_percentage")
        partes.append("%s: -" % T(nome) if usado is None else T("%s: %.0f%% usado") % (T(nome), usado))
    return " | ".join(partes)


def complemento(conta):
    """Previsão desta conta e folga da outra IA com mais espaço."""
    import escolha
    import fontes
    agora = time.time()
    contas = fontes.todas(agora)
    partes = []
    for c in contas:
        if c["id"] == "claude-" + conta:
            fins = [j["acaba"] for j in c["janelas"].values() if j.get("acaba")]
            if fins:
                partes.append(T("acaba às %s") % time.strftime("%H:%M", time.localtime(min(fins))))
    outras = [(escolha.folga(c, agora), c) for c in contas if c["id"] != "claude-" + conta and c["janelas"]]
    if outras:
        livre, c = max(outras, key=lambda x: x[0])
        nome = "Codex" if c["id"] == "codex" else c["nome"]
        partes.append(T("%s %.0f%% livre") % (nome, livre))
    return " | ".join(partes)


def main():
    conta = sys.argv[1]
    bruto = sys.stdin.buffer.read()
    try:
        entrada = json.loads(bruto.decode("utf-8"))
        salvar(conta, entrada)
    except Exception:  # a barra de status nunca pode quebrar por causa da coleta
        entrada = {}
    original = comum.ler(comum.CONFIG).get("contas", {}).get(conta, {}).get("barra_original")
    try:
        mais = complemento(conta)
    except Exception:
        mais = ""
    if original and original.get("command"):
        subprocess.run(original["command"], input=bruto, shell=True)
        if mais:
            print("\n" + mais, end="")
    else:
        print(" | ".join(p for p in (resumo(entrada), mais) if p))


if __name__ == "__main__":
    main()
