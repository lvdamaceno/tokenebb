"""IAs que não gravam o limite no computador: mostra só o consumo (beta).

Gemini CLI, GitHub Copilot CLI e Qwen Code guardam as conversas localmente; daqui
saem as respostas e os tokens de hoje e dos últimos 7 dias.
"""
import json
import time
from datetime import datetime
from pathlib import Path

from textos import T

CACHE = {}  # arquivo -> (mtime, tamanho, registros)


def _quando(texto):
    return datetime.fromisoformat(str(texto).replace("Z", "+00:00")).timestamp()


def _gemini(e):
    if e.get("type") != "gemini":
        return None
    return e["id"], _quando(e["timestamp"]), (e.get("tokens") or {}).get("total", 0)


def _copilot(e):
    if e.get("type") != "assistant.message":
        return None
    return e.get("id"), _quando(e["timestamp"]), (e.get("data") or {}).get("outputTokens", 0)


def _qwen(e):
    uso = e.get("usageMetadata")
    if not uso:
        return None
    return e.get("uuid") or e.get("id"), _quando(e["timestamp"]), uso.get("totalTokenCount", 0)


FERRAMENTAS = [("gemini", "Gemini CLI", ".gemini/tmp", "*/chats/**/*.jsonl", _gemini),
               ("copilot", "GitHub Copilot CLI", ".copilot/session-state", "*/events.jsonl", _copilot),
               ("qwen", "Qwen Code", ".qwen/projects", "*/chats/*.jsonl", _qwen)]


def registros(arquivo, extrair):
    """{id da resposta: (quando, tokens)}. A mesma resposta regravada vale uma vez."""
    info = arquivo.stat()
    guardado = CACHE.get(arquivo)
    if guardado and guardado[:2] == (info.st_mtime, info.st_size):
        return guardado[2]
    achados = {}
    with open(arquivo, encoding="utf-8", errors="replace") as f:
        for n, linha in enumerate(f):
            try:
                ident, quando, tokens = extrair(json.loads(linha))
                achados[ident or (str(arquivo), n)] = (quando, int(tokens or 0))
            except (ValueError, KeyError, TypeError, AttributeError):
                continue  # linha sem resposta ou em formato desconhecido
    CACHE[arquivo] = (info.st_mtime, info.st_size, achados)
    return achados


def curto(n):
    for corte, sufixo in ((1e6, "M"), (1e3, "k")):
        if n >= corte:
            return "%.1f%s" % (n / corte, sufixo)
    return str(n)


def contas(casa=None, agora=None):
    casa = casa or Path.home()
    agora = time.time() if agora is None else agora
    hoje = datetime.fromtimestamp(agora).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    saida = []
    for ident, nome, raiz, padrao, extrair in FERRAMENTAS:
        todos = {}
        try:
            for arquivo in (casa / raiz).glob(padrao):
                if arquivo.stat().st_mtime >= agora - 7 * 86400:
                    todos.update(registros(arquivo, extrair))
        except OSError:
            continue
        semana = [(q, t) for q, t in todos.values() if q >= agora - 7 * 86400]
        if not semana:
            continue
        linhas = [T("%s: %d respostas · %s tokens") % (rotulo, len(lista), curto(sum(t for _, t in lista)))
                  for rotulo, lista in ((T("Hoje"), [r for r in semana if r[0] >= hoje]), (T("7 dias"), semana))]
        linhas.append(T("Limite não informado por esta ferramenta (beta)"))
        saida.append({"id": ident, "nome": nome, "janelas": {}, "linhas": linhas,
                      "atualizado": max(q for q, _ in semana), "externa": True})
    return saida
