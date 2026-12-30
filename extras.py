"""Previsão de término, histórico de semanas, orçamento por projeto, bastão automático,
aviso no celular e relatório semanal."""
import json
import secrets
import sys
import time
import urllib.request

import comum
from textos import T

HISTORICO = comum.DADOS / "historico.json"
RELATORIOS = comum.DADOS / "relatorios"
NTFY = "https://ntfy.sh/"
TELEGRAM = "https://api.telegram.org/bot%s/%s"
ULTIMA = "https://api.github.com/repos/lvdamaceno/tokenebb/releases/latest"
VERSAO_VISTA = comum.DADOS / "versao.json"
HORIZONTE = {"5h": (3600, 600), "semana": (86400, 7200)}  # (olha para trás, mínimo medido)
BASTAO_EM = 90  # % de uso que dispara o bastão automático
SEMANAS = 12
PAUSA_PADRAO = 50  # minutos seguidos até o lembrete; 0 desliga
DESCANSO = 10 * 60  # parado esse tempo, já conta como pausa


def _hora(renova):
    return int(round(renova / 3600.0) * 3600)  # a hora de renovação oscila alguns segundos


def registrar(contas, agora=None):
    """Guarda o uso atual: amostras recentes (previsão) e o pico de cada semana (histórico)."""
    agora = time.time() if agora is None else agora
    dados = comum.ler(HISTORICO)
    amostras, semanas = dados.setdefault("amostras", {}), dados.setdefault("semanas", {})
    mudou = False
    for conta in contas:
        for nome, j in conta["janelas"].items():
            if j["renova"] <= agora:
                continue
            chave, renova = "%s/%s" % (conta["id"], nome), _hora(j["renova"])
            a = amostras.get(chave)
            if not a or a["renova"] != renova:
                a = amostras[chave] = {"renova": renova, "pontos": []}
            pontos = a["pontos"]
            if not pontos or pontos[-1][1] != j["usado"] or agora - pontos[-1][0] >= 300:
                pontos.append([agora, j["usado"]])
                alcance = HORIZONTE.get(nome, HORIZONTE["semana"])[0]
                a["pontos"] = [p for p in pontos if agora - p[0] <= alcance]
                mudou = True
            if nome == "semana":
                lista = semanas.setdefault(conta["id"], {})
                antes = lista.get(str(renova), 0)
                if j["usado"] > antes or str(renova) not in lista:
                    lista[str(renova)] = max(antes, j["usado"])
                    for velha in sorted(lista, key=int)[:-SEMANAS]:
                        del lista[velha]
                    mudou = True
    if mudou:
        comum.gravar(HISTORICO, dados)


def prever(contas, agora=None):
    """Põe em cada janela `acaba`: quando chega a 100% no ritmo atual, se for antes de renovar."""
    agora = time.time() if agora is None else agora
    amostras = comum.ler(HISTORICO).get("amostras", {})
    for conta in contas:
        for nome, j in conta["janelas"].items():
            a = amostras.get("%s/%s" % (conta["id"], nome))
            if not a or a["renova"] != _hora(j["renova"]) or j["renova"] <= agora or j["usado"] >= 100:
                continue
            alcance, minimo = HORIZONTE.get(nome, HORIZONTE["semana"])
            recentes = [p for p in a["pontos"] if agora - p[0] <= alcance]
            if not recentes:
                continue
            inicio, usado = recentes[0]
            if agora - inicio < minimo or j["usado"] <= usado:
                continue
            acaba = agora + (100 - j["usado"]) * (agora - inicio) / (j["usado"] - usado)
            if acaba < j["renova"]:
                j["acaba"] = acaba


def semanas(contas):
    """{id: [(renovação, % usado)]}, da semana mais antiga para a atual."""
    guardado = comum.ler(HISTORICO).get("semanas", {})
    return {c["id"]: [(int(r), u) for r, u in sorted(guardado[c["id"]].items(), key=lambda x: int(x[0]))]
            for c in contas if c["id"] in guardado}


def definir_orcamento(pasta, pct):
    """% da semana que este projeto pode gastar; 0 ou menos remove."""
    config = comum.ler(comum.CONFIG)
    orcamentos = config.setdefault("orcamentos", {})
    if pct > 0:
        orcamentos[str(pasta)] = min(100.0, float(pct))
    else:
        orcamentos.pop(str(pasta), None)
    comum.gravar(comum.CONFIG, config)


def estouros(projetos, estado):
    """Avisos de projeto acima do orçamento: um por projeto, conta e semana."""
    config = comum.ler(comum.CONFIG)
    orcamentos = config.get("orcamentos", {}) if config.get("orcamento_ligado", True) else {}
    mensagens = []
    for conta, info in projetos.items():
        for p in info["projetos"]:
            teto, gasto = orcamentos.get(p.get("pasta")), p.get("limite")
            if teto is None or gasto is None or gasto <= teto:
                continue
            chave = "orcamento/%s/%s" % (conta, p["pasta"])
            if time.time() < estado.get(chave, 0):
                continue
            estado[chave] = time.time() + 7 * 86400
            mensagens.append((T("Projeto acima do orçamento"),
                              T("%s usou %.0f%% da semana (orçamento: %.0f%%).")
                              % (p["pasta"].rstrip("/\\").replace("\\", "/").split("/")[-1], gasto, teto)))
    return mensagens


def bastao_automatico(contas, estado, agora=None):
    """Perto do limite, já deixa o resumo pronto no projeto mais recente daquela conta."""
    if not comum.ler(comum.CONFIG).get("bastao_auto"):
        return []
    import sessoes
    agora = time.time() if agora is None else agora
    mensagens = []
    for conta in contas:
        if conta.get("externa"):
            continue
        cheias = [j for j in conta["janelas"].values() if j["usado"] >= BASTAO_EM and j["renova"] > agora]
        chave = "bastao/%s" % conta["id"]
        if not cheias or agora < estado.get(chave, 0):
            continue
        sessao = next((s for s in sessoes.recentes(limite=30) if s["conta"] == conta["id"]), None)
        if sessao and sessoes.passar_bastao(sessao["pasta"], conta["id"]):
            estado[chave] = min(j["renova"] for j in cheias)
            mensagens.append((T("Bastão pronto"), T("%s está quase no limite. Resumo salvo em %s.")
                              % (conta["nome"], sessao["pasta"])))
    return mensagens


def intervalo_de_pausa():
    return comum.ler(comum.CONFIG).get("pausas", PAUSA_PADRAO)


def definir_pausa(minutos):
    config = comum.ler(comum.CONFIG)
    config["pausas"] = 0 if minutos <= 0 else max(10, min(240, int(minutos)))
    comum.gravar(comum.CONFIG, config)


def em_atividade(agora):
    """Alguma conversa de IA mudou há pouco (é o que dá para saber sem vigiar o teclado)."""
    import sessoes
    return next(iter(sessoes.arquivos(agora - DESCANSO)), None) is not None


def pausa(estado, ativo, agora):
    minutos = intervalo_de_pausa()
    if not minutos or not ativo:
        estado.pop("pausa", None)
        return []
    bloco = estado.get("pausa")
    if not bloco or agora - bloco["visto"] > DESCANSO:  # voltou de uma parada
        bloco = {"inicio": agora, "visto": agora, "vez": (bloco or {}).get("vez", 0)}
    bloco["visto"] = agora
    estado["pausa"] = bloco
    if agora - bloco["inicio"] < minutos * 60:
        return []
    dicas = [T("Levante e estique o corpo por uns minutos."), T("Hora de beber um copo de água."),
             T("Olhe para algo distante por 20 segundos e pisque bastante."),
             T("Ajeite a postura, solte os ombros e respire fundo.")]
    feito = round((agora - bloco["inicio"]) / 60)
    estado["pausa"] = {"inicio": agora, "visto": agora, "vez": bloco["vez"] + 1}
    return [(T("Faça uma pausa"), T("%d min seguidos. %s") % (feito, dicas[bloco["vez"] % len(dicas)]))]


def celular(ligar=None):
    """Tópico do ntfy.sh (ou None). `ligar` True cria um tópico difícil de adivinhar; False apaga."""
    config = comum.ler(comum.CONFIG)
    if ligar is not None:
        if ligar:
            config.setdefault("celular", "tokenebb-" + secrets.token_hex(12))
        else:
            config.pop("celular", None)
        comum.gravar(comum.CONFIG, config)
    return config.get("celular")


def mandar_para_celular(titulo, texto):
    """Só chamado para avisos de limite: nunca leva nome de projeto nem texto de tarefa."""
    topico = celular()
    if not topico:
        return False
    corpo = json.dumps({"topic": topico, "title": titulo, "message": texto}).encode("utf-8")
    try:
        urllib.request.urlopen(urllib.request.Request(NTFY, data=corpo), timeout=10).close()
        return True
    except (OSError, ValueError) as erro:
        print("celular:", erro, file=sys.stderr)
        return False


def _telegram(token, metodo, dados=None):
    """O token vai na URL: os erros daqui nunca podem ser impressos com ela."""
    corpo = None if dados is None else json.dumps(dados).encode("utf-8")
    pedido = urllib.request.Request(TELEGRAM % (token, metodo), data=corpo,
                                    headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=10) as resposta:
        return json.loads(resposta.read().decode("utf-8"))["result"]


def conectar_telegram(token):
    """Guarda o bot do usuário e a conversa que já mandou mensagem para ele."""
    if not token.replace(":", "").replace("-", "").replace("_", "").isalnum():
        raise ValueError(T("Token inválido."))
    try:
        eventos = _telegram(token, "getUpdates")
    except (OSError, ValueError, KeyError):
        raise ValueError(T("O Telegram recusou o token.")) from None
    conversas = [e["message"]["chat"]["id"] for e in eventos
                 if e.get("message", {}).get("chat", {}).get("type") == "private"]
    if not conversas:
        raise ValueError(T("Mande uma mensagem para o seu bot no Telegram e rode de novo."))
    config = comum.ler(comum.CONFIG)
    config["telegram"] = {"token": token, "chat": conversas[-1]}
    comum.gravar(comum.CONFIG, config)
    comum.CONFIG.chmod(0o600)


def desligar_telegram():
    config = comum.ler(comum.CONFIG)
    config.pop("telegram", None)
    comum.gravar(comum.CONFIG, config)


def mandar_para_telegram(titulo, texto):
    """Como o ntfy: só avisos de limite."""
    bot = comum.ler(comum.CONFIG).get("telegram")
    if not bot:
        return False
    try:
        _telegram(bot["token"], "sendMessage", {"chat_id": bot["chat"], "text": titulo + "\n" + texto})
        return True
    except (OSError, ValueError, KeyError) as erro:
        print("telegram:", type(erro).__name__, file=sys.stderr)
        return False


def _relogio(epoch, agora):
    mesmo_dia = time.localtime(epoch)[:3] == time.localtime(agora)[:3]
    return time.strftime("%H:%M" if mesmo_dia else "%d/%m %H:%M", time.localtime(epoch))


def planejar(contas, agora=None):
    """Para cada conta: dá para começar uma tarefa grande agora ou é melhor esperar?"""
    agora = time.time() if agora is None else agora
    saida = []
    for conta in contas:
        abertas = [j for j in conta["janelas"].values() if j["renova"] > agora]
        if not conta["janelas"]:
            continue
        cheias = [j for j in abertas if j["usado"] >= 99]
        curtas = [j for j in abertas if j.get("acaba") and j["acaba"] - agora < 3600]
        livre = min([100 - j["usado"] for j in abertas] or [100])
        if cheias:
            texto = T("Espere: volta às %s.") % _relogio(max(j["renova"] for j in cheias), agora)
        elif curtas:
            j = min(curtas, key=lambda j: j["acaba"])
            texto = T("Tarefa grande, espere: no ritmo atual acaba às %s e renova às %s.") % (
                _relogio(j["acaba"], agora), _relogio(j["renova"], agora))
        elif livre < 25:
            apertada = min(abertas, key=lambda j: 100 - j["usado"])
            texto = T("Só tarefas pequenas: %.0f%% livre até %s.") % (livre, _relogio(apertada["renova"], agora))
        else:
            texto = T("Pode começar: %.0f%% livre.") % livre
        saida.append({"id": conta["id"], "nome": conta["nome"], "texto": texto})
    return saida


def _numeros(versao):
    return tuple(int(p) for p in versao.lstrip("v").split("."))


def versao_nova():
    """A versão publicada, se for mais nova que esta e o aviso estiver ligado."""
    if not comum.ler(comum.CONFIG).get("avisar_versao"):
        return None
    vista = comum.ler(VERSAO_VISTA).get("versao")
    try:
        return vista if vista and _numeros(vista) > _numeros(comum.VERSAO) else None
    except ValueError:
        return None


def procurar_versao(estado, agora=None):
    """Uma consulta por dia ao GitHub, só com o aviso ligado; notifica cada versão uma vez."""
    agora = time.time() if agora is None else agora
    if not comum.ler(comum.CONFIG).get("avisar_versao") or agora < estado.get("versao_em", 0):
        return []
    estado["versao_em"] = agora + 86400
    try:
        with urllib.request.urlopen(ULTIMA, timeout=10) as resposta:
            comum.gravar(VERSAO_VISTA, {"versao": json.loads(resposta.read())["tag_name"].lstrip("v")})
    except (OSError, ValueError, KeyError) as erro:
        print("versao:", erro, file=sys.stderr)
    nova = versao_nova()
    if not nova or estado.get("versao") == nova:
        return []
    estado["versao"] = nova
    return [(T("Tokenebb %s disponível") % nova, T("Atualize pelo mesmo caminho que usou para instalar."))]


def relatorio(contas, projetos):
    linhas = [T("# Relatório da semana (%s)") % time.strftime("%d/%m/%Y")]
    historico = semanas(contas)
    for conta in contas:
        semana = conta["janelas"].get("semana")
        linhas += ["", "## " + conta["nome"]]
        if semana and not semana.get("renovada"):
            linhas.append(T("Usado: %.0f%% · livre: %.0f%%") % (semana["usado"], 100 - semana["usado"]))
        anteriores = historico.get(conta["id"], [])[:-1]
        if anteriores:
            linhas.append(T("Semana anterior: %.0f%%") % anteriores[-1][1])
        for p in projetos.get(conta["id"], {}).get("projetos", [])[:5]:
            nome = str(p.get("pasta", "?")).rstrip("/\\").replace("\\", "/").split("/")[-1]
            gasto = p.get("limite")
            linhas.append("- %s%s" % (nome, "" if gasto is None else " ≈ %.0f%%" % gasto))
        if len(linhas) and linhas[-1] == "## " + conta["nome"]:
            linhas.append(T("Sem dados ainda nesta semana."))
    return "\n".join(linhas)


def relatorio_de_sexta(contas, estado, agora=None):
    """Sexta depois das 17h, uma vez por semana: grava o relatório e avisa."""
    local = time.localtime(time.time() if agora is None else agora)
    marca = time.strftime("%Y-%W", local)
    if local.tm_wday != 4 or local.tm_hour < 17 or estado.get("relatorio") == marca:
        return []
    import sessoes
    RELATORIOS.mkdir(parents=True, exist_ok=True)
    (RELATORIOS / (marca + ".md")).write_text(relatorio(contas, sessoes.por_projeto(contas)), encoding="utf-8")
    estado["relatorio"] = marca
    return [(T("Relatório da semana pronto"), T("Veja na aba Relatórios ou rode: tokenebb report"))]
