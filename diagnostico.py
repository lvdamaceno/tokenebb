"""`tokenebb doctor`: por que os números não aparecem."""
import sys
import time
import urllib.request
from pathlib import Path

import comum
import fontes
import instalar
from textos import T


def painel_responde():
    try:
        urllib.request.urlopen("http://127.0.0.1:%d/api" % comum.PORTA, timeout=5).close()
        return True
    except OSError:
        return False


def verificar(agora=None, responde=painel_responde):
    """[(está certo?, frase)]. Só lê; nunca mostra tokens nem conteúdo de conversa."""
    agora = time.time() if agora is None else agora
    itens = [(sys.version_info >= (3, 9), "Python %d.%d" % sys.version_info[:2]),
             (True, "Tokenebb " + comum.VERSAO),
             (responde(), T("Painel em http://127.0.0.1:%d (se falhar, rode: tokenebb install)") % comum.PORTA)]
    contas = comum.ler(comum.CONFIG).get("contas", {})
    codex = (fontes.CODEX / "sessions").is_dir()
    if not contas and not codex:
        itens.append((False, T("Nenhuma conta encontrada. Use o Claude Code ou o Codex uma vez e rode: tokenebb install")))
    for conta, info in contas.items():
        nome = info.get("nome", conta)
        ajustes = comum.ler(Path(info["pasta"]) / "settings.json")
        coleta = "coletor.py" in (ajustes.get("statusLine") or {}).get("command", "")
        itens.append((coleta, T("%s: coleta ligada na barra de status (se falhar, rode: tokenebb install)") % nome))
        dados = comum.ler(comum.CLAUDE / (conta + ".json"))
        if not dados.get("janelas"):
            itens.append((False, T("%s: sem números. Abra o Claude Code no terminal e mande uma mensagem (planos Pro e Max).") % nome))
        else:
            itens.append((True, T("%s: números de %.0f h atrás") % (nome, (agora - dados.get("atualizado", agora)) / 3600)))
        itens.append((instalar.arquivo_da_skill(info).is_file(), T("%s: skill instalada") % nome))
    if codex:
        dados = fontes.codex()
        itens.append((bool(dados), T("Codex: números encontrados") if dados else T("Codex: sem números. Mande uma mensagem no Codex.")))
    return itens


def texto():
    return "\n".join("%s %s" % ("ok " if certo else "!! ", frase) for certo, frase in verificar())
