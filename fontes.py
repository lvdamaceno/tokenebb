"""Lê os limites de cada conta (Claude: coletor; Codex: arquivos de sessão)."""
import json
import os
import time
from datetime import datetime
from pathlib import Path

import comum

CODEX = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
CAUDA = 512 * 1024  # só o fim de cada sessão é lido
NOMES = {300: "5h", 10080: "semana"}


def _ultimo_limite(arquivo):
    with open(arquivo, "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - CAUDA))
        linhas = f.read().split(b"\n")
    for linha in reversed(linhas):
        if b'"rate_limits"' not in linha:
            continue
        try:
            evento = json.loads(linha.decode("utf-8"))
            limites = evento["payload"]["rate_limits"]
            if limites.get("limit_id") not in (None, "codex"):
                continue
            quando = datetime.fromisoformat(evento["timestamp"].replace("Z", "+00:00"))
            return quando.timestamp(), limites
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return None


def codex():
    try:
        arquivos = sorted((CODEX / "sessions").rglob("*.jsonl"),
                          key=lambda a: a.stat().st_mtime, reverse=True)[:8]
    except OSError:
        return None
    achados = []
    for arquivo in arquivos:
        try:
            achado = _ultimo_limite(arquivo)
        except OSError:
            continue
        if achado:
            achados.append(achado)
    if not achados:
        return None
    quando, limites = max(achados, key=lambda a: a[0])
    janelas = {}
    for chave in ("primary", "secondary"):
        dado = limites.get(chave) or {}
        usado, renova = dado.get("used_percent"), dado.get("resets_at")
        minutos = dado.get("window_minutes")
        if usado is None or renova is None or not minutos:
            continue
        nome = NOMES.get(minutos, "%dh" % (minutos // 60))
        janelas[nome] = {"usado": usado, "renova": renova}
    return {"id": "codex", "nome": "Codex (GPT)", "janelas": janelas, "atualizado": quando}


def claude():
    contas = comum.ler(comum.CONFIG).get("contas", {})
    saida = []
    for conta, info in contas.items():
        dados = comum.ler(comum.CLAUDE / (conta + ".json"))
        saida.append({"id": "claude-" + conta, "nome": info.get("nome", conta),
                      "janelas": dados.get("janelas", {}),
                      "atualizado": dados.get("atualizado")})
    return saida


def todas(agora=None):
    """Todas as contas; janela com hora de renovação já passada aparece zerada."""
    agora = agora or time.time()
    contas = claude()
    gpt = codex()
    if gpt:
        contas.append(gpt)
    for conta in contas:
        for janela in conta["janelas"].values():
            janela["renovada"] = janela["renova"] <= agora
    return contas
