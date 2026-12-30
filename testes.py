"""python -m unittest testes"""
from pathlib import Path
import consumo
import extras
import comum
import json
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
        import tokenebb
        for _, itens in terminal.COMANDOS:
            for comando, _texto in itens:
                if comando.startswith("tokenebb "):
                    self.assertIn("tokenebb " + comando.split()[1], tokenebb.__doc__)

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
        import tokenebb_menu as menu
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


class Extras(unittest.TestCase):
    def test_previsao_fila_e_orcamento(self):
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as pasta:
            pasta = Path(pasta)
            with mock.patch.object(extras, "HISTORICO", pasta / "h.json"), \
                 mock.patch.object(comum, "CONFIG", pasta / "c.json"), mock.patch.object(fila, "FILA", pasta / "f"):
                conta = {"id": "codex", "nome": "Codex", "janelas": {"5h": {"usado": 40, "renova": 100000}}}
                extras.registrar([conta], agora=1000)
                conta["janelas"]["5h"]["usado"] = 70
                extras.prever([conta], agora=2200)  # +30% em 1200 s: faltam 30%, mais 1200 s
                self.assertAlmostEqual(conta["janelas"]["5h"]["acaba"], 3400)

                extras.definir_orcamento("/p/site", 30)
                projetos = {"codex": {"projetos": [{"pasta": "/p/site", "limite": 45}]}}
                estado = {}
                self.assertEqual(len(extras.estouros(projetos, estado)), 1)
                self.assertEqual(extras.estouros(projetos, estado), [])

                for ident, criada in (("a", 1), ("b", 2)):
                    fila.salvar({"id": ident, "criada": criada})
                fila.subir("b")
                self.assertEqual([t["id"] for t in fila.tarefas()], ["b", "a"])
                self.assertIsNone(extras.celular())
                self.assertFalse(extras.mandar_para_celular("x", "y"))  # desligado: nada sai


class Pausas(unittest.TestCase):
    def test_avisa_apos_uso_seguido_e_zera_na_parada(self):
        from unittest import mock
        with mock.patch.object(extras, "intervalo_de_pausa", return_value=50):
            estado = {}
            self.assertEqual([m for t in range(0, 2999, 300) for m in extras.pausa(estado, True, t)], [])
            self.assertEqual(len(extras.pausa(estado, True, 3000)), 1)
            extras.pausa(estado, False, 3100)
            self.assertEqual(extras.pausa(estado, True, 9000), [])


class Perfil(unittest.TestCase):
    N = {"ativo": 3700, "pedidos": 1200, "linhas": 50, "projetos": 2, "ias": 2, "sessoes": 4, "ferramentas": 9, "saida": 2500000,
         "dias": [("2026-01-01", 5), ("2026-01-02", 0)], "dias_ativos": 1, "pico": 21, "modelo": "a<b"}

    def test_cartao_so_com_totais(self):
        import perfil
        svg = perfil.cartao(self.N)
        import xml.dom.minidom
        xml.dom.minidom.parseString(svg.encode("utf-8"))
        self.assertIn("1h 01min", svg)

    def test_semana_fraca_nao_baixa_os_recordes(self):
        import tempfile
        from pathlib import Path
        from unittest import mock
        import comum
        import perfil
        with tempfile.TemporaryDirectory() as d, mock.patch.object(comum, "DADOS", Path(d)), mock.patch.object(perfil, "RECORDES", Path(d) / "r.json"):
            perfil.registrar(self.N)
            r = perfil.registrar(dict(self.N, ativo=10, pedidos=5000, pico=3))
        self.assertEqual((r["ativo"], r["pedidos"], r["pico"]), (3700, 5000, 21))

    def test_publica_com_email_noreply(self):
        from unittest import mock
        import perfil
        enviado = []

        def gh(*args, entrada=None):
            if entrada:
                enviado.append(json.loads(entrada))
            if args[-1].endswith(".svg"):
                raise RuntimeError("404")
            return '{"login": "ana", "id": 7}'

        with mock.patch.object(perfil, "_gh", gh):
            self.assertIn("tokenebb.svg", perfil.publicar("<svg/>"))
        self.assertEqual(enviado[0]["author"]["email"], "7+ana@users.noreply.github.com")


class Migracao(unittest.TestCase):
    def test_leva_os_dados_do_nome_antigo(self):
        import tempfile
        from pathlib import Path
        from unittest import mock
        import comum
        import instalar
        with tempfile.TemporaryDirectory() as d:
            casa = Path(d)
            (casa / ".tokentide" / "app").mkdir(parents=True)
            (casa / ".tokentide" / "config.json").write_text("{}")
            with mock.patch.object(comum, "DADOS", casa / ".tokenebb"), mock.patch.object(comum, "APP", casa / ".tokenebb" / "app"):
                self.assertTrue(instalar.migrar(casa, "linux"))
                self.assertFalse(instalar.migrar(casa, "linux"))
            self.assertTrue((casa / ".tokenebb" / "config.json").is_file())
            self.assertFalse((casa / ".tokentide").exists())


class Skill(unittest.TestCase):
    def test_instala_e_remove_sem_tocar_na_alheia(self):
        import tempfile
        import instalar
        with tempfile.TemporaryDirectory() as d:
            info = {"pasta": d}
            arquivo = instalar.arquivo_da_skill(info)
            instalar.instalar_skill(info)
            self.assertNotIn("{{CMD}}", arquivo.read_text(encoding="utf-8"))
            instalar.remover_skill(info)
            self.assertFalse(arquivo.parent.exists())
            arquivo.parent.mkdir()
            arquivo.write_text("outra", encoding="utf-8")
            instalar.instalar_skill(info)
            instalar.remover_skill(info)
            self.assertEqual(arquivo.read_text(encoding="utf-8"), "outra")


class FuncoesNovas(unittest.TestCase):
    def test_versao_igual_ao_pacote(self):
        pacote = json.loads(Path(__file__).with_name("package.json").read_text(encoding="utf-8"))
        self.assertEqual(comum.VERSAO, pacote["version"])

    def test_planejador(self):
        def texto(usado, **mais):
            c = [{"id": "c", "nome": "C", "janelas": {"5h": dict(usado=usado, renova=20000, **mais)}}]
            return extras.planejar(c, 10000)[0]["texto"]
        self.assertEqual(len({texto(10), texto(80), texto(100), texto(50, acaba=11000)}), 4)

    def test_aviso_antes_uma_vez_por_janela(self):
        import tempfile
        from unittest import mock
        import gancho
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            comum.gravar(pasta / "a.json", {"janelas": {"5h": {"usado": 95, "renova": 20000}}})
            with mock.patch.object(comum, "CLAUDE", pasta), mock.patch.object(gancho, "AVISADOS", pasta / "g.json"):
                self.assertIn("95%", gancho.mensagem("a", 100))
                self.assertIsNone(gancho.mensagem("a", 130))

    def test_hook_preserva_os_alheios(self):
        import tempfile
        import instalar
        with tempfile.TemporaryDirectory() as d:
            arquivo = Path(d) / "settings.json"
            alheio = {"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": "outro"}]}]}}
            comum.gravar(arquivo, alheio)
            instalar.alerta_na_conta("a", {"pasta": d}, True)
            instalar.alerta_na_conta("a", {"pasta": d}, True)
            self.assertEqual(len(comum.ler(arquivo)["hooks"]["UserPromptSubmit"]), 2)
            instalar.alerta_na_conta("a", {"pasta": d}, False)
            self.assertEqual(comum.ler(arquivo), alheio)


if __name__ == "__main__":
    unittest.main()
