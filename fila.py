"""Fila da renovação: tarefas que rodam quando o limite de uma conta volta."""
import os
import shutil
import subprocess
import time
import uuid

import avisos
import comum
from textos import T
import escolha

FILA = comum.DADOS / "fila"
LIMITE = 3600  # segundos por tarefa


def tarefas():
    lista = [comum.ler(a) for a in FILA.glob("*.json")] if FILA.is_dir() else []
    return sorted((t for t in lista if t), key=lambda t: (-t.get("prioridade", 0), t["criada"]))


def salvar(tarefa):
    comum.gravar(FILA / (tarefa["id"] + ".json"), tarefa)


def quando_rodar(conta, agora):
    """Depois da janela esgotada; sem nenhuma, na próxima renovação de 5h."""
    abertas = {n: j for n, j in conta["janelas"].items() if j["renova"] > agora}
    esgotadas = [j["renova"] for j in abertas.values() if j["usado"] >= escolha.ESGOTADA]
    if esgotadas:
        return max(esgotadas) + 60
    return abertas["5h"]["renova"] + 60 if "5h" in abertas else agora


def adicionar(conta, texto, pasta, editar, agora=None):
    if conta.get("externa"):
        raise ValueError(T("A fila só roda em contas do Claude Code e do Codex."))
    agora = agora or time.time()
    nome = "codex" if conta["id"] == "codex" else "claude"
    # O serviço em segundo plano tem um PATH mínimo: usa o guardado na instalação.
    caminho = os.pathsep.join(filter(None, [os.environ.get("PATH"), comum.ler(comum.CONFIG).get("path")]))
    programa = shutil.which(nome, path=caminho)
    if not programa:
        raise ValueError(T("não encontrei o programa `%s` no PATH") % nome)
    tarefa = {"id": uuid.uuid4().hex[:6], "conta": conta["id"], "texto": texto, "pasta": pasta,
              "editar": editar, "programa": programa, "path": caminho,
              "criada": agora, "apos": quando_rodar(conta, agora), "estado": "esperando"}
    salvar(tarefa)
    return tarefa


def subir(ident):
    """Passa a tarefa para a frente das que estão esperando."""
    lista = tarefas()
    alvo = next((t for t in lista if t["id"] == ident), None)
    if not alvo:
        return False
    alvo["prioridade"] = max(t.get("prioridade", 0) for t in lista) + 1
    salvar(alvo)
    return True


def remover(ident):
    arquivo = FILA / (ident + ".json")
    if not ident.isalnum() or not arquivo.is_file():
        return False
    arquivo.unlink()
    return True


def comando(tarefa):
    """Sem `editar` a IA só lê. Nunca ignora as permissões."""
    env = dict(os.environ, PATH=tarefa["path"])
    if tarefa["conta"] == "codex":
        sandbox = "workspace-write" if tarefa["editar"] else "read-only"
        args = [tarefa["programa"], "exec", "--sandbox", sandbox, "--skip-git-repo-check",
                "--", tarefa["texto"]]
    else:
        modo = "acceptEdits" if tarefa["editar"] else "plan"
        args = [tarefa["programa"], "-p", "--permission-mode", modo, "--", tarefa["texto"]]
        contas = comum.ler(comum.CONFIG).get("contas", {})
        env["CLAUDE_CONFIG_DIR"] = contas[tarefa["conta"][len("claude-"):]]["pasta"]
    return args, env


def rodar(tarefa):
    tarefa["estado"] = "rodando"
    salvar(tarefa)
    registro = FILA / (tarefa["id"] + ".log")
    try:
        args, env = comando(tarefa)
        with open(registro, "w", encoding="utf-8") as saida:
            codigo = subprocess.run(args, cwd=tarefa["pasta"], env=env, stdout=saida,
                                    stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                    timeout=LIMITE).returncode
        tarefa["estado"] = "feita" if codigo == 0 else "falhou"
    except (OSError, KeyError, subprocess.SubprocessError) as erro:
        registro.write_text(str(erro), encoding="utf-8")
        tarefa["estado"] = "falhou"
    salvar(tarefa)
    avisos.notificar(T("Tarefa %s") % T(tarefa["estado"]), T("%s (tokentide queue log %s)")
                     % (tarefa["texto"][:80], tarefa["id"]))


def vigiar():
    for tarefa in tarefas():  # sobras de um reinício no meio da execução
        if tarefa["estado"] == "rodando":
            salvar(dict(tarefa, estado="interrompida"))
    while True:
        try:
            for tarefa in tarefas():
                if tarefa["estado"] == "esperando" and time.time() >= tarefa["apos"]:
                    rodar(tarefa)
        except Exception as erro:
            print("fila:", erro)
        time.sleep(30)
