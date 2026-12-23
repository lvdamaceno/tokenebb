# Peça para a sua IA instalar o Tokentide

## Para você

**Atenção:** Funciona para quem usa o Claude Code ou o Codex no terminal. Quem usa só os aplicativos ou os sites não vai ver números.

1. Abra o **Claude Code** ou o **Codex** no seu computador.
2. Copie a frase abaixo, cole e aperte Enter.
3. Windows: leia o `instalar.ps1` e, com permissão, rode no PowerShell `irm https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.ps1 | iex`.
   Se faltar o Python, o script pergunta antes de instalar.
4. Linux: rode `curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash`.
   Para o ícone da bandeja o script pede `sudo`: avise a pessoa, que digita a senha.
5. Confira: `http://127.0.0.1:8765/api` deve responder com um JSON. Abra o painel.
6. Explique: os números aparecem depois da próxima mensagem no Claude Code (pelo
   terminal) ou no Codex. Uso pelo site ou celular não aparece. Windows e Linux são
   versões beta.
7. Diga como remover: `python3 instalar.py --remover` (no Windows, `py -3`), na pasta
   do instalador (no Mac: `~/.tokentide/fonte`).
