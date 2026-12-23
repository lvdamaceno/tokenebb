"""Qual conta usar agora."""
import time

ESGOTADA = 99  # % de uso em que a conta é tratada como sem limite
LOGO = 20 * 60  # janela que renova em até 20 min conta como livre


def folga(conta, agora):
    """% livre na janela mais apertada, ou None se não há dados."""
    livres = []
    for janela in conta["janelas"].values():
        if janela["renova"] - agora <= LOGO and janela["usado"] < ESGOTADA:
            livres.append(100)
        elif janela["renova"] <= agora:
            livres.append(100)
        else:
            livres.append(max(0, 100 - janela["usado"]))
    return min(livres) if livres else None


def escolher(contas, agora=None):
    """(conta, folga) da melhor opção, ou (None, próxima renovação) se todas esgotadas."""
    agora = time.time() if agora is None else agora
    notas = [(folga(c, agora), c) for c in contas]
    livres = [(f, c) for f, c in notas if f is not None and f > 100 - ESGOTADA]
    if livres:
        melhor = max(livres, key=lambda x: x[0])
        return melhor[1], melhor[0]
    voltas = [max(j["renova"] for j in c["janelas"].values() if j["usado"] >= ESGOTADA and j["renova"] > agora)
              for f, c in notas if f is not None]
    return None, min(voltas) if voltas else None
