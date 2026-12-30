"""Gera docs/pt/index.html a partir de docs/index.html (atributos data-pt).

Rode depois de editar a página: python3 docs/gerar_pt.py
"""
import re
from pathlib import Path

DOCS = Path(__file__).parent
BASE = "https://lvdamaceno.github.io/tokenebb/"
TROCAS = [
    ('aria-label="Dark theme"', 'aria-label="Tema escuro"'),
    ('<html lang="en">', '<html lang="pt-BR">'),
    ("Tokenebb: Claude Code and Codex usage limit tracker", "Tokenebb: monitor de limites do Claude Code e do Codex"),
    ('content="Free, open source tracker for Claude Code and Codex usage limits: 5-hour and weekly reset times, alerts, AI handoff, dashboard, CLI and Mac menu bar."',
     'content="Monitor grátis e de código aberto dos limites do Claude Code e do Codex: renovação de 5 horas e semanal, avisos, passagem entre IAs, painel, terminal e Mac."'),
    ('content="Both AI limits in one place, with reset alerts, handoff and a reset queue. Free and open source."',
     'content="Os limites das duas IAs em um só lugar, com avisos, passagem de bastão e fila da renovação. Grátis e aberto."'),
    ('<link rel="canonical" href="%s">' % BASE, '<link rel="canonical" href="%spt/">' % BASE),
    ('<meta property="og:url" content="%s">' % BASE, '<meta property="og:url" content="%spt/">' % BASE),
    ('content="en_US"', 'content="pt_BR"'),
    ('content="%sog.png"' % BASE, 'content="%spt/og.png"' % BASE),
    ('href="apple-touch-icon.png"', 'href="../apple-touch-icon.png"'),
    ("register('sw.js')", "register('../sw.js')"),
    ('<a id="idioma" href="pt/" hreflang="pt-BR" lang="pt-BR" aria-label="Português">PT</a>', '<a id="idioma" href="../" hreflang="en" lang="en" aria-label="English">EN</a>'),
]


def gerar():
    pagina = (DOCS / "index.html").read_text(encoding="utf-8")
    for antes, depois in TROCAS:
        assert antes in pagina, antes
        pagina = pagina.replace(antes, depois)
    return re.sub(r'<(\w+)([^<>]*?) data-pt="([^"]*)"([^<>]*)>(.*?)</\1>',
                  lambda m: "<%s%s%s>%s</%s>" % (m[1], m[2], m[4], m[3], m[1]), pagina, flags=re.S)


if __name__ == "__main__":
    (DOCS / "pt").mkdir(exist_ok=True)
    (DOCS / "pt" / "index.html").write_text(gerar(), encoding="utf-8")
