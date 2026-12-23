"""Lê os limites de cada conta (Claude: coletor; Codex: arquivos de sessão; outras: JSON local)."""
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path

import comum
import consumo
import extras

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


def externas(pasta=None):
    """Outras IAs: um JSON por conta em ~/.tokentide/provedores (ver PROVEDORES.md).
    Arquivo inválido é ignorado, sem derrubar o resto."""
    saida = []
    for arquivo in sorted((pasta or comum.PROVEDORES).glob("*.json")):
        ident = arquivo.stem.lower()
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,30}", ident) or ident == "codex" or ident.startswith("claude"):
            continue
        dados = comum.ler(arquivo)
        janelas = {}
        try:
            for chave, nome in (("5h", "5h"), ("week", "semana")):
                j = dados.get("windows", {}).get(chave)
                if j:
                    janelas[nome] = {"usado": min(100.0, max(0.0, float(j["used_percent"]))),
                                     "renova": float(j["resets_at"])}
            atualizado = float(dados.get("updated_at") or arquivo.stat().st_mtime)
            nome = str(dados.get("name") or ident)[:40]
        except (AttributeError, KeyError, TypeError, ValueError, OSError):
            continue
        saida.append({"id": ident, "nome": nome, "janelas": janelas, "atualizado": atualizado, "externa": True})
    return saida


def ocultas():
    return set(comum.ler(comum.CONFIG).get("ocultas", []))


def mostrar(ident, visivel):
    """Escolhe se a conta aparece no painel, no terminal, nos menus e nos avisos."""
    config = comum.ler(comum.CONFIG)
    atual = set(config.get("ocultas", []))
    atual.discard(ident) if visivel else atual.add(ident)
    config["ocultas"] = sorted(atual)
    comum.gravar(comum.CONFIG, config)


def todas(agora=None, com_ocultas=False):
    """Contas visíveis; janela com hora de renovação já passada aparece zerada."""
    agora = agora or time.time()
    contas = claude()
    gpt = codex()
    if gpt:
        contas.append(gpt)
    plugadas = externas()
    contas += plugadas
    contas += [c for c in consumo.contas(agora=agora) if c["id"] not in {p["id"] for p in plugadas}]
    if not com_ocultas:
        escondidas = ocultas()
        contas = [c for c in contas if c["id"] not in escondidas]
    for conta in contas:
        for janela in conta["janelas"].values():
            janela["renovada"] = janela["renova"] <= agora
    extras.prever(contas, agora)
    return contas
