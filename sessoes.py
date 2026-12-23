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
             modelos={}, dias={}, por_ferramenta={}, arquivos={}, esforco={}, horas=[0] * 24,
             ativo=0.0, turnos=0, tempo_turnos=0.0, maior_turno=0.0, compactacoes=0,
             peso_subagentes=0.0, linhas_mais=0, linhas_menos=0, custo=0.0)
    return d


MAXIMOS = ("ultima", "maior_turno")
PAUSA = 5 * 60  # intervalo maior que isso não conta como tempo ativo


def juntar(a, b):
    """Soma `b` em `a` (dicionários e listas inclusive); em MAXIMOS vale o maior."""
    for chave, valor in b.items():
        if isinstance(valor, dict):
            juntar(a.setdefault(chave, {}), valor)
        elif isinstance(valor, list):
            a[chave] = [x + y for x, y in zip(a.get(chave) or [0] * len(valor), valor)]
        elif chave in MAXIMOS:
            a[chave] = max(a.get(chave, 0), valor)
        else:
            a[chave] = a.get(chave, 0) + valor


def _modelo(total, nome):
    return total["modelos"].setdefault(nome, dict(dict.fromkeys(TIPOS, 0), peso=0.0, respostas=0))


def _somar_chave(mapa, chave, n=1):
    if chave:
        mapa[chave] = mapa.get(chave, 0) + n


def _turno(total, milissegundos):
    if milissegundos:
        total["turnos"] += 1
        total["tempo_turnos"] += milissegundos / 1000
        total["maior_turno"] = max(total["maior_turno"], milissegundos / 1000)


def _gasto(total, quando, modelo, tokens):
    peso = sum(tokens[t] * PESOS[t] for t in TIPOS)
    for t in TIPOS:
        total[t] += tokens[t]
    total["peso"] += peso
    dia = time.strftime("%Y-%m-%d", time.localtime(quando))
    total["dias"][dia] = total["dias"].get(dia, 0) + peso
    total["horas"][time.localtime(quando).tm_hour] += peso
    if peso:
        dados = _modelo(total, modelo)
        for t in TIPOS:
            dados[t] += tokens[t]
        dados["peso"] += peso


def _somar(total, conta, arquivo, desde):
    """Acumula em `total` o que esta sessão fez desde `desde`. Devolve se houve algo."""
    vistos, ferramentas, modelo, antes = set(), set(), "?", dict.fromkeys(TIPOS, 0)
    ativo, anterior, custo = False, None, None
    subagente = "subagents" in arquivo.parts
    for e in linhas(arquivo):
        quando = instante(e)
        dentro = quando >= desde
        if quando and dentro and not subagente:
            if anterior and 0 < quando - anterior <= PAUSA:
                total["ativo"] += quando - anterior
            anterior = quando
        if conta == "codex":
            p = e.get("payload")
            if not isinstance(p, dict):
                continue
            if e.get("type") == "turn_context":
                modelo = p.get("model") or modelo
                if dentro:
                    _somar_chave(total["esforco"], p.get("effort"))
            elif dentro and e.get("type") == "compacted":
                total["compactacoes"] += 1
            elif dentro and p.get("type") == "task_complete":
                _turno(total, p.get("duration_ms"))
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
                        _modelo(total, modelo)["respostas"] += 1
                    elif p.get("role") == "user" and texto and not texto.startswith(("<", "# AGENTS")):
                        total["pedidos"] += 1
                elif p.get("type") in ("custom_tool_call", "function_call"):
                    total["ferramentas"] += 1
                    _somar_chave(total["por_ferramenta"], p.get("name"))
                    entrada = str(p.get("input") or p.get("arguments") or "")
                    for caminho in re.findall(r"\*\*\* (?:Update|Add) File: ([^\n\\\"]+)", entrada):
                        _somar_chave(total["arquivos"], caminho.strip())
        else:
            if e.get("type") == "cost-state":
                custo = e  # acumulado da sessão: vale o último
            if dentro and e.get("type") == "system":
                if e.get("subtype") == "turn_duration":
                    _turno(total, e.get("durationMs"))
                elif e.get("subtype") == "compact_boundary":
                    total["compactacoes"] += 1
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
                    _somar_chave(total["por_ferramenta"], b.get("name"))
                    if b.get("name") in ("Edit", "Write", "NotebookEdit"):
                        _somar_chave(total["arquivos"], (b.get("input") or {}).get("file_path"))
            uso = m.get("usage")
            if uso and m.get("id") not in vistos:
                vistos.add(m.get("id"))
                total["respostas"] += 1
                _somar_chave(total["esforco"], e.get("effort"))
                if m.get("model") != "<synthetic>":
                    _modelo(total, m.get("model", "?"))["respostas"] += 1
                antes_peso = total["peso"]
                _gasto(total, quando, m.get("model", "?"), {
                    "entrada": uso.get("input_tokens", 0), "saida": uso.get("output_tokens", 0),
                    "cache_escrita": uso.get("cache_creation_input_tokens", 0),
                    "cache_leitura": uso.get("cache_read_input_tokens", 0)})
                if subagente:
                    total["peso_subagentes"] += total["peso"] - antes_peso
                ativo = True
        if dentro:
            total["ultima"] = max(total["ultima"], quando)
    if ativo and not subagente:
        total["sessoes"] += 1
    if ativo and custo:
        total["linhas_mais"] += custo.get("totalLinesAdded") or 0
        total["linhas_menos"] += custo.get("totalLinesRemoved") or 0
        total["custo"] += custo.get("totalCostUSD") or 0
    return ativo


def _fechar(total, dias):
    peso = total.pop("peso")
    total["modelos"] = sorted(
        (dict(d, nome=m, fatia=d["peso"] / peso) for m, d in total["modelos"].items() if d["peso"]),
        key=lambda d: -d["fatia"])
    total["subagentes"] = total.pop("peso_subagentes") / peso if peso else 0
    for chave in ("por_ferramenta", "arquivos", "esforco"):
        total[chave] = sorted(total[chave].items(), key=lambda x: -x[1])[:8]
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
        juntar(projetos.setdefault(pasta, novo_total()), parcial)

    saida = {}
    for conta, projetos in somas.items():
        desde, usado = janelas[conta]
        primeiro = int((agora - desde) // 86400)
        dias = [time.strftime("%Y-%m-%d", time.localtime(agora - n * 86400))
                for n in range(min(primeiro, 7), -1, -1)]
        geral = novo_total()
        for total in projetos.values():
            juntar(geral, total)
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
