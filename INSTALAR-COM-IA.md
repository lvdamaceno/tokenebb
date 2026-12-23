# Peça para a sua IA instalar o Tokentide

## Para você

**Atenção:** Funciona para quem usa o Claude Code ou o Codex no terminal. Quem usa só os aplicativos ou os sites não vai ver números.

1. Abra o **Claude Code** ou o **Codex** no seu computador.
2. Copie a frase abaixo, cole e aperte Enter.
3. Leia o que a IA explicar e autorize os passos.

```
Instale o Tokentide no meu computador seguindo este guia: https://raw.githubusercontent.com/lvdamaceno/tokentide/main/INSTALAR-COM-IA.md . Não entendo de tecnologia: explique cada passo em palavras simples e peça minha confirmação antes de instalar qualquer coisa.
```

---

## Para a IA que vai instalar

O Tokentide mostra os limites de uso do Claude Code e do Codex num painel local
(http://127.0.0.1:8765). Código: https://github.com/lvdamaceno/tokentide

**Regras**
- Fale em linguagem simples. Antes de cada comando, diga em uma frase o que ele faz.
- Peça confirmação antes de instalar programas (Python, Homebrew, ferramentas da Apple, pacotes do sistema).
- Não peça senhas no chat. Se o sistema pedir senha, a pessoa digita na janela do próprio sistema.
- Leia o instalador antes de rodar. Se algo falhar, mostre o erro e explique; não mexa em outras configurações.

**O que a instalação muda:** copia o app para `~/.tokentide`, configura a barra de
status do Claude Code (guardando uma cópia do `settings.json`), inicia o serviço no
login e, se possível, coloca um ícone na barra de menu ou bandeja.

**Passos**
1. Descubra o sistema operacional e pergunte se a pessoa usa o Claude Code ou o Codex no
   terminal. Se usa só o aplicativo ou o site, avise que nenhum número vai aparecer e
   pergunte se ainda quer instalar.
2. macOS: leia `https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh` e rode
   `curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash`.
   Se abrir a janela de ferramentas da Apple, avise para clicar em Instalar. O script
   espera; use um tempo limite longo ou rode em segundo plano.
3. Windows: confira `py -3 --version` (3.9 ou mais novo). Se não houver, com permissão:
   `winget install -e --id Python.Python.3.13`. Baixe
   https://github.com/lvdamaceno/tokentide/releases/latest/download/Tokentide-windows.zip,
   extraia numa pasta do usuário e, dentro de `Tokentide`, rode `py -3 instalar.py`.
4. Linux: baixe
   https://github.com/lvdamaceno/tokentide/releases/latest/download/Tokentide-linux.tar.gz,
   extraia e rode `python3 instalar.py`. Para o ícone no Ubuntu/Debian (pede sudo, a
   pessoa digita a senha): `sudo apt install python3-gi gir1.2-ayatanaappindicator3-0.1 libnotify-bin`.
5. Confira: `http://127.0.0.1:8765/api` deve responder com um JSON. Abra o painel.
6. Explique: os números aparecem depois da próxima mensagem no Claude Code (pelo
   terminal) ou no Codex. Uso pelo site ou celular não aparece. Windows e Linux são
   versões beta.
7. Diga como remover: `python3 instalar.py --remover` (no Windows, `py -3`), na pasta
   do instalador (no Mac: `~/.tokentide/fonte`).
