"""Lê as conversas locais do Claude Code e do Codex (nada sai da máquina)."""
import json
import os
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

import comum
from textos import T
import fontes

SAIDA = "TOKENTIDE_HANDOFF.md"
SEGREDOS = re.compile(
    r"(sk-[A-Za-z0-9_\-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_\-]{30,}"
    r"|eyJ[\w\-]{10,}\.[\w\-]{10,}\.[\w\-]{10,}|(?<=://)[^/\s:@]+:[^/\s@]+(?=@)"
    r"|(?i:(?:password|senha|secret|token|api[_-]?key)\s*[:=]\s*)\S+)")


def ocultar(texto):
    return SEGREDOS.sub(T("[oculto]"), texto)


def linhas(arquivo):
    try:
        with open(arquivo, encoding="utf-8", errors="replace") as f:
            for linha in f:
                try:
                    evento = json.loads(linha)
                except ValueError:
                    continue
                if isinstance(evento, dict):
                    yield evento
    except OSError:
        return


def instante(evento):
    try:
        return datetime.fromisoformat(evento["timestamp"].replace("Z", "+00:00")).timestamp()
    except (KeyError, ValueError, AttributeError):
        return 0


def texto_de(conteudo):
    if isinstance(conteudo, str):
        return conteudo.strip()
    return "\n".join(b.get("text", "") for b in conteudo or []
                     if isinstance(b, dict) and str(b.get("type", "")).endswith("text")).strip()


def arquivos(desde=0):
    """(id da conta, arquivo) de cada conversa mexida depois de `desde`."""
    raizes = [("claude-" + c, Path(i["pasta"]) / "projects")
              for c, i in comum.ler(comum.CONFIG).get("contas", {}).items()]
    raizes.append(("codex", fontes.CODEX / "sessions"))
    for conta, raiz in raizes:
        for arquivo in raiz.rglob("*.jsonl"):
            try:
                if arquivo.stat().st_mtime >= desde:
                    yield conta, arquivo
            except OSError:
                continue


def pasta_da_sessao(arquivo):
    for n, evento in enumerate(linhas(arquivo)):
        payload = evento.get("payload") or {}
        cwd = evento.get("cwd") or (payload.get("cwd") if isinstance(payload, dict) else None)
        if cwd:
            return cwd
        if n > 200:
            break
    return None


def conversa(conta, arquivo):
    """Pedidos do usuário, última resposta e arquivos editados de uma sessão."""
    pedidos, resposta, editados = [], "", []
    for e in linhas(arquivo):
        if conta == "codex":
            p = e.get("payload") or {}
            if e.get("type") != "response_item":
                continue
            if p.get("type") == "message":
                texto = texto_de(p.get("content"))
                if p.get("role") == "assistant" and texto:
                    resposta = texto
                elif p.get("role") == "user" and texto and not texto.startswith(("<", "# AGENTS")):
                    pedidos.append(texto)
            elif p.get("type") in ("custom_tool_call", "function_call"):
                entrada = str(p.get("input") or p.get("arguments") or "")
                editados += re.findall(r"\*\*\* (?:Update|Add) File: ([^\n\\\"]+)", entrada)
        else:
            if e.get("isSidechain") or e.get("isMeta") or e.get("type") not in ("user", "assistant"):
                continue
            conteudo = (e.get("message") or {}).get("content")
            texto = texto_de(conteudo)
            if e["type"] == "user":
                if texto and not texto.startswith(("<", "[Request interrupted")):
                    pedidos.append(texto)
            else:
                resposta = texto or resposta
                for b in conteudo if isinstance(conteudo, list) else []:
                    if isinstance(b, dict) and b.get("name") in ("Edit", "Write", "NotebookEdit"):
                        editados.append((b.get("input") or {}).get("file_path", ""))
    return pedidos, resposta, list(dict.fromkeys(a for a in editados if a))


def recentes(limite=12, dias=14):
    """Projetos com sessão recente: [{"pasta", "conta", "quando"}], o mais novo primeiro."""
    vistos = {}
    candidatas = sorted(arquivos(time.time() - dias * 86400),
                        key=lambda c: c[1].stat().st_mtime, reverse=True)
    for conta, arquivo in candidatas:
        if "subagents" in arquivo.parts:
            continue
        pasta = pasta_da_sessao(arquivo)
        if pasta and pasta.startswith(("/tmp/", "/private/tmp/")):
            continue  # pastas temporárias não são projetos
        if pasta and (pasta, conta) not in vistos and os.path.isdir(pasta):
            vistos[(pasta, conta)] = arquivo.stat().st_mtime
            if len(vistos) >= limite:
                break
    return [{"pasta": p, "conta": c, "quando": q} for (p, c), q in vistos.items()]


def passar_bastao(pasta, de=None):
    """Escreve o resumo da sessão mais recente deste projeto. Devolve (arquivo, conta)."""
    pasta = Path(pasta).resolve()
    candidatas = sorted(arquivos(), key=lambda c: c[1].stat().st_mtime, reverse=True)
    for conta, arquivo in candidatas:
        if de and not conta.startswith(de):
            continue
        if "subagents" in arquivo.parts or pasta_da_sessao(arquivo) != str(pasta):
            continue
        pedidos, resposta, editados = conversa(conta, arquivo)
        if pedidos:
            break
    else:
        return None

    try:
        git = subprocess.run(["git", "-C", str(pasta), "status", "--short"],
                             capture_output=True, text=True, timeout=15).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        git = ""
    partes = [T("# Passagem de bastão (%s, %s)") % (conta, time.strftime("%d/%m %H:%M")),
              T("Continue o trabalho abaixo. Confira os arquivos antes de mudar algo."),
              T("## Pedido inicial") + "\n" + pedidos[0][:2000]]
    if len(pedidos) > 1:
        partes.append(T("## Últimos pedidos") + "\n" + "\n\n".join("- " + p[:800] for p in pedidos[1:][-5:]))
    if resposta:
        partes.append(T("## Última resposta da IA anterior") + "\n" + resposta[-3000:])
    editados = [a for a in editados if (pasta / a).exists()]  # ignora apagados/renomeados
    if editados:
        partes.append(T("## Arquivos editados") + "\n" + "\n".join("- " + a for a in editados[-30:]))
    if git:
        partes.append("## git status\n```\n%s\n```" % git[:2000])
    destino = pasta / SAIDA
    destino.write_text(ocultar("\n\n".join(partes)) + "\n", encoding="utf-8")
    return destino, conta


TIPOS = ("entrada", "saida", "cache_escrita", "cache_leitura")
PESOS = {"entrada": 1.0, "saida": 5.0, "cache_escrita": 1.25, "cache_leitura": 0.1}


def novo_total():
    d = dict.fromkeys(TIPOS, 0)
    d.update(peso=0.0, pedidos=0, respostas=0, ferramentas=0, sessoes=0, ultima=0,
             modelos={}, dias={})
    return d


def _gasto(total, quando, modelo, tokens):
    peso = sum(tokens[t] * PESOS[t] for t in TIPOS)
    for t in TIPOS:
        total[t] += tokens[t]
    total["peso"] += peso
    dia = time.strftime("%Y-%m-%d", time.localtime(quando))
    total["dias"][dia] = total["dias"].get(dia, 0) + peso
    if peso:
        total["modelos"][modelo] = total["modelos"].get(modelo, 0) + peso


def _somar(total, conta, arquivo, desde):
    """Acumula em `total` o que esta sessão fez desde `desde`. Devolve se houve algo."""
    vistos, ferramentas, modelo, antes = set(), set(), "?", dict.fromkeys(TIPOS, 0)
    ativo = False
    for e in linhas(arquivo):
        quando = instante(e)
        dentro = quando >= desde
        if conta == "codex":
            p = e.get("payload")
            if not isinstance(p, dict):
                continue
            if e.get("type") == "turn_context":
                modelo = p.get("model") or modelo
            uso = (p.get("info") or {}).get("total_token_usage") if p.get("type") == "token_count" else None
            if uso:
                cache = uso.get("cached_input_tokens", 0)
                atual = {"entrada": uso.get("input_tokens", 0) - cache, "cache_leitura": cache,
                         "saida": uso.get("output_tokens", 0), "cache_escrita": 0}
                if dentro:
                    _gasto(total, quando, modelo, {t: max(0, atual[t] - antes[t]) for t in TIPOS})
                    ativo = True
                antes = atual
            elif dentro and e.get("type") == "response_item":
                if p.get("type") == "message":
                    texto = texto_de(p.get("content"))
                    if p.get("role") == "assistant":
                        total["respostas"] += 1
                    elif p.get("role") == "user" and texto and not texto.startswith(("<", "# AGENTS")):
                        total["pedidos"] += 1
                elif p.get("type") in ("custom_tool_call", "function_call"):
                    total["ferramentas"] += 1
        else:
            if not dentro or e.get("type") not in ("user", "assistant"):
                continue
            m = e.get("message") or {}
            conteudo = m.get("content")
            if e["type"] == "user":
                texto = texto_de(conteudo)
                if (texto and not e.get("isMeta") and not e.get("isSidechain")
                        and not texto.startswith(("<", "[Request interrupted"))):
                    total["pedidos"] += 1
                continue
            for b in conteudo if isinstance(conteudo, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("id") not in ferramentas:
                    ferramentas.add(b.get("id"))
                    total["ferramentas"] += 1
            uso = m.get("usage")
            if uso and m.get("id") not in vistos:
                vistos.add(m.get("id"))
                total["respostas"] += 1
                _gasto(total, quando, m.get("model", "?"), {
                    "entrada": uso.get("input_tokens", 0), "saida": uso.get("output_tokens", 0),
                    "cache_escrita": uso.get("cache_creation_input_tokens", 0),
                    "cache_leitura": uso.get("cache_read_input_tokens", 0)})
                ativo = True
        if dentro:
            total["ultima"] = max(total["ultima"], quando)
    if ativo and "subagents" not in arquivo.parts:
        total["sessoes"] += 1
    return ativo


def _fechar(total, dias):
    peso = total.pop("peso")
    total["modelos"] = sorted(([m, p / peso] for m, p in total["modelos"].items()), key=lambda x: -x[1])
    total["dias"] = [[d, total["dias"].get(d, 0)] for d in dias]
    return peso


def por_projeto(contas, agora=None):
    """Detalhes por conta e projeto na janela semanal atual (ou nos últimos 7 dias)."""
    agora = time.time() if agora is None else agora
    janelas = {}
    for c in contas:
        semana = c["janelas"].get("semana")
        aberta = semana and not semana["renovada"]
        janelas[c["id"]] = (semana["renova"] - 7 * 86400 if aberta else agora - 7 * 86400,
                            semana["usado"] if aberta else None)
    if not janelas:
        return {}
    somas = {}
    for conta, arquivo in arquivos(min(j[0] for j in janelas.values())):
        if conta not in janelas:
            continue
        parcial = novo_total()
        if not _somar(parcial, conta, arquivo, janelas[conta][0]):
            continue
        projetos = somas.setdefault(conta, {})
        pasta = pasta_da_sessao(arquivo) or "?"
        total = projetos.setdefault(pasta, novo_total())
        for chave, valor in parcial.items():
            if chave in ("modelos", "dias"):
                for k, v in valor.items():
                    total[chave][k] = total[chave].get(k, 0) + v
            else:
                total[chave] = max(total[chave], valor) if chave == "ultima" else total[chave] + valor

    saida = {}
    for conta, projetos in somas.items():
        desde, usado = janelas[conta]
        primeiro = int((agora - desde) // 86400)
        dias = [time.strftime("%Y-%m-%d", time.localtime(agora - n * 86400))
                for n in range(min(primeiro, 7), -1, -1)]
        geral = novo_total()
        for total in projetos.values():
            for chave, valor in total.items():
                if chave in ("modelos", "dias"):
                    for k, v in valor.items():
                        geral[chave][k] = geral[chave].get(k, 0) + v
                else:
                    geral[chave] = max(geral[chave], valor) if chave == "ultima" else geral[chave] + valor
        peso_geral = _fechar(geral, dias) or 1
        lista = []
        for pasta, total in projetos.items():
            fatia = _fechar(total, dias) / peso_geral
            total.update(pasta=pasta, nome=Path(pasta).name or pasta, fatia=fatia,
                         limite=None if usado is None else fatia * usado)
            lista.append(total)
        saida[conta] = {"usado": usado, "desde": desde, "total": geral,
                        "projetos": sorted(lista, key=lambda p: -p["fatia"])}
    return saida
