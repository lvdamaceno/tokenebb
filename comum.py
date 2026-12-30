"""Caminhos e leitura/escrita de JSON usados por todo o Tokenebb."""
import json
import os
import shutil
import tempfile
from pathlib import Path

DADOS = Path(os.environ.get("TOKENEBB_HOME") or Path.home() / ".tokenebb")
APP = DADOS / "app"
CONFIG = DADOS / "config.json"
CLAUDE = DADOS / "claude"  # um JSON por conta, gravado pelo coletor
AVISOS = DADOS / "avisos.json"
PROVEDORES = DADOS / "provedores"  # outras IAs: um JSON por conta
PORTA = 8765
VERSAO = "0.10.0"  # igual ao package.json (um teste confere)
JANELAS = {"5h": "five_hour", "semana": "seven_day"}


def ler(caminho, padrao=None):
    try:
        with open(caminho, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {} if padrao is None else padrao


def gravar(caminho, dados):
    """Grava de forma atômica: quem lê nunca vê um arquivo pela metade."""
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(caminho.parent), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    if caminho.exists():  # mantém as permissões do arquivo original
        shutil.copymode(str(caminho), tmp)
    os.replace(tmp, str(caminho))
