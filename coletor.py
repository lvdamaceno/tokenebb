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


def main():
    conta = sys.argv[1]
    bruto = sys.stdin.buffer.read()
    try:
        entrada = json.loads(bruto.decode("utf-8"))
        salvar(conta, entrada)
    except Exception:  # a barra de status nunca pode quebrar por causa da coleta
        entrada = {}
    original = comum.ler(comum.CONFIG).get("contas", {}).get(conta, {}).get("barra_original")
    if original and original.get("command"):
        subprocess.run(original["command"], input=bruto, shell=True)
    else:
        print(resumo(entrada))


if __name__ == "__main__":
    main()
