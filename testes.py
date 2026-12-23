"""python -m unittest testes"""
from pathlib import Path
import consumo
import unittest
import fontes

import avisos
import coletor
import escolha
import fila
import sessoes
import terminal


def conta(usado, renova):
    return [{"id": "c", "nome": "Claude", "janelas": {"5h": {"usado": usado, "renova": renova}}}]


class Avisos(unittest.TestCase):
    def test_avisa_renovacao_uma_vez(self):
        estado = {}
        self.assertEqual(avisos.avaliar(conta(30, 1000), estado, 500), [])
        self.assertEqual(len(avisos.avaliar(conta(30, 1000), estado, 1001)), 1)
        self.assertEqual(avisos.avaliar(conta(30, 1000), estado, 1031), [])

    def test_nao_avisa_janela_que_ja_estava_vencida(self):
        self.assertEqual(avisos.avaliar(conta(30, 1000), {}, 5000), [])

    def test_alerta_de_limite_uma_vez_por_janela(self):
        estado = {}
        self.assertEqual(len(avisos.avaliar(conta(85, 20000), estado, 500)), 1)
        self.assertEqual(avisos.avaliar(conta(90, 20005), estado, 530), [])


class Mesclagem(unittest.TestCase):
    def test_sessao_antiga_nao_sobrescreve(self):
        nova = {"usado": 40, "renova": 20000}
        self.assertEqual(coletor.mesclar(nova, {"usado": 90, "renova": 2000}), nova)
        self.assertEqual(coletor.mesclar(nova, {"usado": 10, "renova": 20000}), nova)
        self.assertEqual(coletor.mesclar(nova, {"usado": 5, "renova": 38000})["usado"], 5)

    def test_desperdicio(self):
        contas = [{"id": "c", "nome": "Claude", "janelas": {"semana": {"usado": 30, "renova": 50000}}}]
        estado = {}
        self.assertEqual(len(avisos.avaliar(contas, estado, 1000)), 1)
        self.assertEqual(avisos.avaliar(contas, estado, 1030), [])


def c(ident, cinco, semana):
    return {"id": ident, "janelas": {"5h": {"usado": cinco, "renova": 20000},
                                     "semana": {"usado": semana, "renova": 500000}}}


class Novidades(unittest.TestCase):
    def test_escolhe_a_mais_folgada(self):
        self.assertEqual(escolha.escolher([c("a", 80, 10), c("b", 30, 40)], 0)[0]["id"], "b")

    def test_tudo_esgotado(self):
        self.assertEqual(escolha.escolher([c("a", 100, 10)], 0), (None, 20000))

    def test_quando_a_fila_roda(self):
        self.assertEqual(fila.quando_rodar(c("a", 30, 40), 0), 20060)
        self.assertEqual(fila.quando_rodar(c("a", 30, 100), 0), 500060)

    def test_comandos_do_painel_existem_na_cli(self):
        import tokentide
        for _, itens in terminal.COMANDOS:
            for comando, _texto in itens:
                if comando.startswith("tokentide "):
                    self.assertIn("tokentide " + comando.split()[1], tokentide.__doc__)

    def test_oculta_segredos(self):
        texto = sessoes.ocultar("senha=abc123 sk-abcdefghij0123456789 postgres://u:p@host")
        for segredo in ("abc123", "sk-abc", "u:p@"):
            self.assertNotIn(segredo, texto)


    def test_aviso_vai_para_o_menu_so_se_ele_estiver_ativo(self):
        import tempfile
        from pathlib import Path
        from unittest import mock

        pasta = Path(tempfile.mkdtemp())
        with mock.patch.object(avisos, "MENU", pasta / "menu.json"), \
                mock.patch.object(avisos, "PENDENTES", pasta / "pendentes.json"), \
                mock.patch.object(avisos, "notificar_pelo_sistema") as sistema:
            avisos.notificar("a", "b")
            self.assertEqual(sistema.call_count, 1)
            avisos.consulta_do_menu(True)
            avisos.notificar("c", "d")
            self.assertEqual(sistema.call_count, 1)
            self.assertEqual(avisos.consulta_do_menu(True), [{"titulo": "c", "texto": "d"}])
            self.assertEqual(avisos.consulta_do_menu(True), [])


class Traducao(unittest.TestCase):
    def test_todo_texto_tem_ingles(self):
        import ast
        import re
        from pathlib import Path

        import textos

        raiz = Path(__file__).parent
        usados = set()
        for arquivo in raiz.glob("*.py"):
            for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
                if (isinstance(no, ast.Call) and getattr(no.func, "id", "") == "T"
                        and isinstance(no.args[0], ast.Constant)):
                    usados.add(no.args[0].value)
        pagina = (raiz / "painel.html").read_text(encoding="utf-8")
        usados |= set(re.findall(r"\bt\('((?:[^'\\]|\\.)*)'\)", pagina))
        usados |= set(re.findall(r'data-t>([^<]+)<', pagina))
        usados |= set(re.findall(r'data-rotulo="([^"]+)"', pagina))
        for grupo, itens in terminal.COMANDOS:
            usados.add(grupo)
            usados.update(descricao for _, descricao in itens)
        self.assertEqual(sorted(usados - set(textos.EN)), [])

class Site(unittest.TestCase):
    def test_pagina_em_portugues_esta_atualizada(self):
        import importlib.util
        from pathlib import Path

        docs = Path(__file__).parent / "docs"
        spec = importlib.util.spec_from_file_location("gerar_pt", docs / "gerar_pt.py")
        gerador = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gerador)
        atual = (docs / "pt" / "index.html").read_text(encoding="utf-8")
        self.assertEqual(atual, gerador.gerar(), "rode: python3 docs/gerar_pt.py")


class Estatisticas(unittest.TestCase):
    def test_juntar_soma_e_respeita_maximos(self):
        a, b = sessoes.novo_total(), sessoes.novo_total()
        a.update(maior_turno=5, pedidos=1)
        b.update(maior_turno=3, pedidos=2)
        b["horas"][9] = 4
        b["por_ferramenta"]["Edit"] = 2
        sessoes.juntar(a, b)
        self.assertEqual((a["maior_turno"], a["pedidos"], a["horas"][9], a["por_ferramenta"]), (5, 3, 4, {"Edit": 2}))


class BandejaLinux(unittest.TestCase):
    def test_textos_da_bandeja(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent / "menubar" / "linux"))
        import tokentide_menu as menu
        janela = {"usado": 30, "renova": 3700, "renovada": False}
        conta = {"id": "codex", "nome": "Codex", "janelas": {"5h": janela}}
        dados = {"idioma": "en", "contas": [conta]}
        self.assertEqual(menu.resumo(dados), "GPT 70%")
        self.assertEqual(menu.resumo(dados, "logo"), "")
        self.assertEqual(menu.linhas(dados, conta, agora=0), ["5 hours: 70% free · resets in 1h 1min"])


class Provedores(unittest.TestCase):
    def test_le_outra_ia_e_ignora_arquivo_ruim(self):
        import tempfile
        with tempfile.TemporaryDirectory() as pasta:
            pasta = Path(pasta)
            (pasta / "gemini.json").write_text(
                '{"name": "Gemini", "windows": {"5h": {"used_percent": 130, "resets_at": 99}}}', encoding="utf-8")
            (pasta / "ruim.json").write_text('{"windows": {"5h": {"used_percent": "x"}}}', encoding="utf-8")
            (pasta / "codex.json").write_text("{}", encoding="utf-8")
            contas = fontes.externas(pasta)
        self.assertEqual([c["id"] for c in contas], ["gemini"])
        self.assertEqual(contas[0]["janelas"]["5h"], {"usado": 100.0, "renova": 99.0})
        with self.assertRaises(ValueError):
            fila.adicionar(contas[0], "x", ".", False)


class OutrasFerramentas(unittest.TestCase):
    def test_consumo_do_gemini_sem_contar_duas_vezes(self):
        import json, tempfile, time
        with tempfile.TemporaryDirectory() as casa:
            chats = Path(casa) / ".gemini/tmp/abc/chats"
            chats.mkdir(parents=True)
            agora = time.time()
            quando = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(agora - 60))
            resposta = {"id": "m1", "type": "gemini", "timestamp": quando, "tokens": {"total": 1500}}
            (chats / "session-x.jsonl").write_text(
                "\n".join([json.dumps({"sessionId": "s"}), json.dumps(resposta), "lixo", json.dumps(resposta)]),
                encoding="utf-8")
            contas = consumo.contas(Path(casa), agora)
        self.assertEqual([c["id"] for c in contas], ["gemini"])
        self.assertIn("1 ", contas[0]["linhas"][1])
        self.assertIn("1.5k", contas[0]["linhas"][1])
        self.assertEqual(contas[0]["janelas"], {})


if __name__ == "__main__":
    unittest.main()
