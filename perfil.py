"""Cartão de uso no perfil do GitHub. Desligado por padrão: publica os seus números.

Envia um SVG ao repositório usuario/usuario pelo `gh` (GitHub CLI) já autenticado.
Só totais: nenhum nome de projeto, arquivo ou conta entra no cartão.
"""
import base64
import datetime
import json
import os
import shutil
import subprocess
from xml.sax.saxutils import escape

import comum
import fontes
import sessoes
from textos import T

ARQUIVO = "tokenebb.svg"
PREVIA = comum.DADOS / ARQUIVO
RECORDES = comum.DADOS / "recordes.json"
SOMADOS = ("ativo", "pedidos", "projetos", "dias_ativos", "linhas", "sessoes", "ferramentas", "saida", "ias")
SITE = "https://lvdamaceno.github.io/tokenebb/"


def numeros(contas=None):
    contas = fontes.todas() if contas is None else contas
    gasto = sessoes.por_projeto(contas)
    totais = [g["total"] for g in gasto.values() if g["total"]["pedidos"]]
    pastas = {p["pasta"] for g in gasto.values() for p in g["projetos"] if p["pedidos"]}
    soma = lambda chave: sum(t[chave] for t in totais)
    dias, modelos = {}, {}
    for t in totais:
        for dia, peso in t["dias"]:
            dias[dia] = dias.get(dia, 0) + peso
        for m in t["modelos"]:
            modelos[m["nome"]] = modelos.get(m["nome"], 0) + m["peso"]
    horas = [sum(t["horas"][h] for t in totais) for h in range(24)]
    return {"ativo": soma("ativo"), "pedidos": soma("pedidos"), "sessoes": soma("sessoes"),
            "ferramentas": soma("ferramentas"), "saida": soma("saida"),
            "linhas": soma("linhas_mais") + soma("linhas_menos"), "projetos": len(pastas), "ias": len(totais),
            "dias": sorted(dias.items())[-7:], "dias_ativos": min(7, sum(1 for peso in dias.values() if peso > 0)), "pico": horas.index(max(horas)) if any(horas) else None,
            "modelo": max(modelos, key=modelos.get) if modelos else ""}


def registrar(n):
    """Guarda o maior valor semanal de cada número: uma semana fraca não baixa o cartão."""
    r = comum.ler(RECORDES)
    if n["ativo"] >= r.get("ativo", 0):  # gráfico, horário e modelo vêm da semana mais ativa
        r.update(dias=n["dias"], pico=n["pico"], modelo=n["modelo"])
    for chave in SOMADOS:
        r[chave] = max(r.get(chave, 0), n[chave])
    comum.DADOS.mkdir(parents=True, exist_ok=True)
    comum.gravar(RECORDES, r)
    return r


def recordes(contas=None):
    return registrar(numeros(contas))


def acompanhar(contas, estado, agora):
    """Confere os recordes a cada 6 horas (ler as sessões é caro)."""
    if agora - estado.get("recordes_em", 0) >= 6 * 3600:
        estado["recordes_em"] = agora
        recordes(contas)


def _curto(n):
    pt = T("Semana") == "Semana"
    for limite, sufixo in ((1000000, " mi" if pt else "M"), (1000, " mil" if pt else "k")):
        if n >= limite:
            texto = "%.1f" % (n / limite)
            return (texto.replace(".", ",") if pt else texto) + sufixo
    return str(int(n))


def cartao(n, hoje=None):
    """Um cartão largo que se ajusta à largura do README do perfil (sem altura fixa)."""
    horas, minutos = int(n["ativo"] // 3600), int(n["ativo"] % 3600 // 60)
    itens = [("%dh %02dmin" % (horas, minutos), T("Tempo ativo")), (_curto(n["pedidos"]), T("pedidos")),
             (str(n["projetos"]), T("projetos tocados")), (str(n["dias_ativos"]), T("dias construindo")),
             (_curto(n["linhas"]), T("linhas alteradas")), (str(n["sessoes"]), T("sessões")),
             (_curto(n["ferramentas"]), T("ferramentas usadas")), (_curto(n["saida"]), T("tokens escritos pela IA"))]
    partes = []

    def texto(x, y, classe, valor, extra=""):
        partes.append('<text x="%d" y="%d" class="%s"%s>%s</text>' % (x, y, classe, extra, escape(str(valor))))

    hoje = hoje or datetime.date.today()
    texto(32, 46, "t", T("DIÁRIO DE BORDO"))
    texto(818, 46, "p", "%s · %s" % (T("Recordes semanais"), hoje.strftime("%d/%m/%Y")), ' text-anchor="end"')
    for i, (valor, rotulo) in enumerate(itens):
        x, y = 32 + i % 4 * 200, 100 + i // 4 * 72
        texto(x, y, "n", valor)
        texto(x, y + 21, "r", rotulo)
    partes.append('<path d="M32 222H818" stroke="#fff" stroke-opacity=".18"/>')
    maior = max([peso for _, peso in n["dias"]] + [1])
    for i, (dia, peso) in enumerate(n["dias"]):
        altura = max(3, round(peso / maior * 54))
        x = 32 + i * 46
        partes.append('<rect x="%d" y="%d" width="28" height="%d" rx="4" fill="#c4a7ff"/>' % (x, 296 - altura, altura))
        texto(x + 14, 314, "p", "%s/%s" % (dia[8:10], dia[5:7]), ' text-anchor="middle"')
    detalhes = [(T("Horário de pico"), "%dh" % n["pico"] if n["pico"] is not None else "-"),
                (T("Modelo mais usado"), n["modelo"][:28] or "-"), (T("IAs"), str(n["ias"]))]
    for i, (rotulo, valor) in enumerate(detalhes):
        texto(420, 252 + i * 28, "r", rotulo)
        texto(818, 252 + i * 28, "v", valor, ' text-anchor="end"')
    texto(32, 348, "p", "Tokenebb · " + SITE)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="100%%" viewBox="0 0 850 368" role="img">'
            '<title>Tokenebb</title><defs><linearGradient id="f" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#2e1065"/><stop offset="1" stop-color="#6d28d9"/></linearGradient></defs>'
            '<style>text{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#fff}'
            '.t{font-size:18px;font-weight:800;letter-spacing:1px}.n{font-size:30px;font-weight:800}'
            '.v{font-size:15px;font-weight:700}.r{font-size:13px;fill:#d9c7ff}.p{font-size:12px;fill:#d9c7ff}</style>'
            '<rect width="850" height="368" rx="14" fill="url(#f)"/>%s</svg>\n' % "".join(partes))


def _gh(*args, entrada=None):
    # o serviço em segundo plano não herda o PATH do terminal
    caminho = shutil.which("gh") or next((p for p in ("/opt/homebrew/bin/gh", "/usr/local/bin/gh") if os.path.exists(p)), None)
    if not caminho:
        raise RuntimeError(T("Instale o GitHub CLI (cli.github.com) e rode: gh auth login"))
    r = subprocess.run([caminho] + list(args), input=entrada, capture_output=True, text=True, encoding="utf-8", timeout=60)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1][:200])
    return r.stdout


def publicar(svg):
    """Grava o cartão no repositório do perfil. Devolve a linha para colar no README."""
    eu = json.loads(_gh("api", "user"))
    repo = "%s/%s" % (eu["login"], eu["login"])
    try:
        _gh("api", "repos/" + repo)
    except RuntimeError:
        raise RuntimeError(T("Crie no GitHub o repositório público %s (com README) e tente de novo.") % repo)
    rota = "repos/%s/contents/%s" % (repo, ARQUIVO)
    try:
        atual = json.loads(_gh("api", rota))
    except RuntimeError:
        atual = {}
    if base64.b64decode(atual.get("content", "")).decode("utf-8", "replace") != svg:
        # e-mail "noreply" para o commit não expor o endereço da pessoa
        autor = {"name": eu["login"], "email": "%s+%s@users.noreply.github.com" % (eu["id"], eu["login"])}
        corpo = {"message": "tokenebb: update card", "content": base64.b64encode(svg.encode("utf-8")).decode(),
                 "author": autor, "committer": autor}
        if atual.get("sha"):
            corpo["sha"] = atual["sha"]
        _gh("api", "-X", "PUT", rota, "--input", "-", entrada=json.dumps(corpo))
    return "[![Tokenebb](%s)](%s)" % (ARQUIVO, SITE)


def ligado():
    return bool(comum.ler(comum.CONFIG).get("github"))


def ligar(sim):
    config = comum.ler(comum.CONFIG)
    config["github"] = bool(sim)
    comum.gravar(comum.CONFIG, config)


def atualizar(contas=None):
    n = recordes(contas)
    if not n["pedidos"]:
        raise RuntimeError(T("Ainda não há atividade nesta semana para mostrar."))
    return publicar(cartao(n))


def diario(contas, estado, agora):
    """Uma vez por dia; se falhar, tenta de novo em uma hora."""
    hoje = datetime.date.fromtimestamp(agora).isoformat()
    if not ligado() or estado.get("github_dia") == hoje or agora - estado.get("github_tentativa", 0) < 3600:
        return
    estado["github_tentativa"] = agora
    atualizar(contas)
    estado["github_dia"] = hoje
