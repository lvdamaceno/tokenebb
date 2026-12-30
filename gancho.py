"""Hook UserPromptSubmit do Claude Code: avisa quando o limite está no fim.

Uso (configurado por `tokenebb warn on`):  python gancho.py <conta>
Só mostra uma mensagem na tela; não bloqueia o pedido nem entra no contexto da IA.
"""
import json
import sys
import time

import comum
from textos import T

LIMITE = 90  # % de uso
AVISADOS = comum.DADOS / "gancho.json"


def mensagem(conta, agora=None):
    """Texto do aviso, uma vez por janela; None se há folga."""
    agora = time.time() if agora is None else agora
    janelas = comum.ler(comum.CLAUDE / (conta + ".json")).get("janelas", {})
    avisados = comum.ler(AVISADOS)
    for nome, j in janelas.items():
        chave = "%s/%s" % (conta, nome)
        if j["usado"] < LIMITE or j["renova"] <= agora or abs(j["renova"] - avisados.get(chave, 0)) <= 600:
            continue
        avisados[chave] = j["renova"]
        comum.gravar(AVISADOS, avisados)
        return T("Tokenebb: %.0f%% do limite %s usados, renova às %s. Antes de uma tarefa grande, considere `tokenebb handoff`.") % (
            j["usado"], T("de 5 horas") if nome == "5h" else T("semanal"),
            time.strftime("%H:%M" if nome == "5h" else "%d/%m %H:%M", time.localtime(j["renova"])))
    return None


if __name__ == "__main__":
    try:
        sys.stdin.buffer.read()
        texto = mensagem(sys.argv[1])
        if texto:
            print(json.dumps({"systemMessage": texto}))
    except Exception:  # um aviso nunca pode atrapalhar o pedido
        pass
