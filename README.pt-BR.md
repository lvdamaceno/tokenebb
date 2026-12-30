<img src="docs/logo.svg" width="88" alt="">

# Tokenebb

[![Sponsor](https://img.shields.io/badge/%E2%99%A5-Apoiar-0d7490?style=for-the-badge)](https://github.com/sponsors/lvdamaceno)

**A maré dos seus limites de IA.** Veja os limites do Claude Code e do Codex em um
só lugar, saiba quando renovam e passe o trabalho para a IA que ainda tem folga.

🇺🇸 [**Read in English**](README.md) · **Português** · [Site](https://lvdamaceno.github.io/tokenebb/pt/)

- [Funções](#funções) · [Requisitos](#requisitos) · [Instalar](#instalar)
- [Painel](#painel) · [Barra de menu](#barra-de-menu-macos) · [Terminal](#terminal)
- [Avisos](#avisos) · [Passar o bastão](#passar-o-bastão) · [Fila da renovação](#fila-da-renovação)
- [Como funciona](#como-funciona) · [Privacidade e segurança](#privacidade-e-segurança)
- [Problemas comuns](#problemas-comuns) · [Limitações](#limitações) · [Desenvolvimento](#desenvolvimento)

> **Só para quem usa no terminal.** Funciona para quem usa o Claude Code ou o Codex no terminal. Quem usa só os aplicativos ou os sites não vai ver números.

## Funções

| | |
|---|---|
| **Limites** | Janelas de 5 horas e semanal de cada conta, com contagem regressiva |
| **Use agora** | Qual conta tem mais folga neste momento |
| **Avisos** | Janela renovada, 80% usados ou semana prestes a sobrar; se quiser, no celular ou no Telegram |
| **Planejador e diagnóstico** | Começo uma tarefa grande ou espero? E por que os números não aparecem |
| **Passar o bastão** | Resume a sessão de um projeto para outra IA continuar |
| **Fila da renovação** | Roda uma tarefa quando o limite volta |
| **Skill do Claude Code e do Codex** | Pergunte com suas palavras, dentro da conversa |
| **Para onde foi** | Quais projetos gastaram a semana: tokens por modelo, horários, ferramentas, arquivos mais editados e gráfico diário |
| **Interfaces** | Painel web, terminal, app de barra de menu no macOS e bandeja no Windows/Linux (beta), em português ou inglês |

Dá para encaixar outras IAs com um pequeno arquivo JSON: veja [PROVEDORES.md](PROVEDORES.md).

## Quais IAs

| IA | O que aparece |
|---|---|
| Claude Code, Codex | Limites, renovação, bastão, fila e uso por projeto |
| Gemini CLI, Copilot CLI, Qwen Code (beta) | Respostas e tokens usados; essas ferramentas não gravam o limite |
| Qualquer outra | Limites por um pequeno arquivo JSON, veja [PROVEDORES.md](PROVEDORES.md) |

Escolha quais aparecem pelos botões no painel, ou com `tokenebb hide <id>` / `show <id>`.

## Requisitos

- Python 3.9 ou mais novo, sem bibliotecas externas.
- Claude Code (plano Pro ou Max) e/ou Codex CLI (plano do ChatGPT).
- App de menu no macOS: ferramentas de linha de comando do Xcode (`xcode-select --install`).

| Sistema | Situação |
|---|---|
| macOS | Usado no dia a dia |
| Linux | Deve funcionar, **ainda não testado à mão** |
| Windows | Deve funcionar, **ainda não testado à mão** |

Relatos de quem usa Linux e Windows são muito bem-vindos.

## Instalar

**Não entende de tecnologia?** [Peça para a sua IA instalar](INSTALAR-COM-IA.md): é só copiar uma frase no Claude Code ou no Codex.

### No Mac, do jeito fácil

Abra o **Terminal** (aperte ⌘ + espaço e digite "Terminal"), cole a linha abaixo e
aperte Return:

```sh
curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.sh | bash
```

Se a Apple pedir para instalar ferramentas de desenvolvedor, clique em **Instalar**,
espere e rode o comando de novo. O painel abre sozinho. Depois clique em
**Permitir** nas notificações. Você precisa ter o Claude Code ou o Codex
instalado e logado.

### Linux, em uma linha (beta)

```sh
curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.sh | bash
```

Pergunta antes de instalar os pacotes do ícone da bandeja (apt, dnf ou pacman). No GNOME o ícone pode precisar da extensão AppIndicator.

### Windows, em uma linha (beta)

No **PowerShell**:

```powershell
irm https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.ps1 | iex
```

Oferece instalar o Python se faltar. Os dois instaladores passam nos testes automáticos; ninguém os testou ainda num computador pessoal, então relatos são bem-vindos.
Prefere um arquivo? [zip do Windows](https://github.com/lvdamaceno/tokenebb/releases/latest/download/Tokenebb-windows.zip) · [tar.gz do Linux](https://github.com/lvdamaceno/tokenebb/releases/latest/download/Tokenebb-linux.tar.gz).

### Homebrew

```sh
brew install lvdamaceno/tap/tokenebb
tokenebb install
```

### npm

Precisa de Node e Python 3.9+.

```sh
npm install -g tokenebb
tokenebb install
```

### Pelo código-fonte (todos os sistemas)

```sh
git clone https://github.com/lvdamaceno/tokenebb.git
cd tokenebb
python3 instalar.py
```

No Windows, use `python` no lugar de `python3`.

As contas são detectadas sozinhas: `~/.claude`, `~/.claude-*`, `CLAUDE_CONFIG_DIR`
e o Codex (`~/.codex` ou `CODEX_HOME`). Para escolher quais contas do Claude
acompanhar, informe os nomes na primeira instalação:

```sh
python3 instalar.py trabalho=~/.claude-trabalho estudos=~/.claude-estudos
```

Depois abra http://127.0.0.1:8765. Os números do Claude aparecem após a primeira
mensagem no Claude Code; os do Codex vêm da sua sessão mais recente.

### O que o instalador muda

- Copia o app para `~/.tokenebb/app`.
- Configura uma barra de status em cada conta do Claude para coletar os limites. A
  sua barra atual continua funcionando, e antes o `settings.json` é copiado para
  `settings.json.before-tokenebb`.
- Inicia o serviço no login (LaunchAgent no macOS, autostart no Linux, pasta
  Inicializar no Windows).
- Cria o comando `tokenebb` em `~/.local/bin` (macOS e Linux; confira se essa pasta
  está no seu `PATH`). No Windows, rode `python %USERPROFILE%\.tokenebb\app\tokenebb.py`.
- No macOS, cria o app `~/Applications/Tokenebb.app`.
- Coloca a skill `tokenebb` em cada conta do Claude e, se você usar, no Codex.
- Só se você rodar `tokenebb warn on`: põe um hook no `settings.json` de cada conta do Claude.

### Atualizar e remover

```sh
git pull && python3 instalar.py                       # atualizar, pelo código-fonte
brew upgrade tokenebb && tokenebb install             # atualizar, Homebrew
npm install -g tokenebb@latest && tokenebb install    # atualizar, npm
python3 instalar.py --remover                         # remover (ou: tokenebb uninstall)
```

Nos instaladores de uma linha, rode a mesma linha de novo para atualizar.

Remover devolve a sua barra de status e apaga os itens de login, o comando e o app.
Seus dados ficam em `~/.tokenebb`; apague essa pasta para removê-los.

## Painel

http://127.0.0.1:8765, no tema claro por padrão, com botão para o tema escuro.

- **Limites:** a conta recomendada e um cartão por conta. Há também a aba **Passar o bastão**; clicar num cartão a abre, para
  passar o bastão de uma das sessões dela. O quadro "Tarefa grande agora?" diz se dá para começar.
- **Para onde foi:** por conta e por projeto, na janela semanal atual (ou nos
  últimos 7 dias): sessões, seus pedidos, respostas, ferramentas, tokens de entrada,
  saída e cache, detalhe por modelo, horários de uso, tempo de resposta, nível de
  esforço, arquivos mais editados e consumo diário.
- **Fila da renovação:** adicionar, acompanhar e remover tarefas e ler a saída.
- **Relatórios:** resumo, contas, projetos, hábitos e semanas anteriores.
- **Compartilhar:** cartões para redes sociais e o cartão do perfil do GitHub.
- **Comandos:** todos os comandos do terminal, um cartão para cada, prontos para copiar.
- **Ajustes:** pausas, bastão automático, celular, Telegram, avisos e orçamentos.
- **PT / EN:** troca o idioma em tudo.

## Barra de menu (macOS)

Mostra, ao lado de um ícone, a folga da janela mais apertada de cada conta. Em
"Aparência da barra" dá para escolher o ícone de cada conta, mostrar os nomes ou só
o logo. O menu lista cada janela com o horário de renovação e abre o painel.
Autorize as notificações quando o macOS perguntar. "Sair" fecha até o próximo login;
para reabrir, vá em `~/Applications`.

## Terminal

| Comando | O que faz |
|---|---|
| `tokenebb` | Limites atuais e qual conta usar |
| `tokenebb watch` | O mesmo, atualizado a cada 15 segundos |
| `tokenebb json` | Limites em JSON |
| `tokenebb pick [--id]` | Qual conta usar agora (`--id` para scripts) |
| `tokenebb projects` | Quais projetos gastaram o limite semanal |
| `tokenebb handoff [--from claude\|codex]` | Resumo da última sessão desta pasta |
| `tokenebb queue add <conta> "tarefa" [--edit]` | Roda nesta pasta quando o limite voltar |
| `tokenebb queue [list \| log <id> \| remove <id>]` | Gerencia a fila |
| `tokenebb lang pt\|en` | Troca o idioma |
| `tokenebb test` | Envia uma notificação de teste |
| `tokenebb plan` | Começo uma tarefa grande agora ou espero? |
| `tokenebb doctor` | Confere a instalação |
| `tokenebb serve` | Inicia o serviço à mão |

Os nomes das contas são `claude-<nome>` e `codex`; `tokenebb json` lista todos.

O **Use agora** ignora contas com alguma janela em 99% ou mais e escolhe a que tem
mais folga na janela mais apertada. Uma janela que renova em até 20 minutos conta
como livre.

## Skill do Claude Code e do Codex

O instalador coloca a skill `tokenebb` em cada conta do Claude Code, e no Codex
(`~/.agents/skills`) se você usar. Assim dá para pedir dentro da conversa, sem digitar comandos:

| Você diz | Ele roda |
|---|---|
| "Quanto ainda tenho de limite?" | `tokenebb json` |
| "Qual IA uso agora?" | `tokenebb pick` |
| "Como foi minha semana?" | `tokenebb report` |
| "Passa o bastão para o Codex" | `tokenebb handoff` |
| "Põe na fila uma revisão da API para quando renovar" | `tokenebb queue add` |

É só pedir. Para chamar pelo nome, digite `/tokenebb` no Claude Code ou `$tokenebb` no Codex,
seguido do pedido. Abra uma sessão nova depois de instalar. Os pedidos de permissão continuam
como sempre. Tarefas na fila
só leem, a menos que você peça para deixar editar. O `tokenebb uninstall` remove a skill, e uma
skill sua com o mesmo nome nunca é sobrescrita.

## Diagnóstico, planejador e mais avisos

| Comando | O que faz |
|---|---|
| `tokenebb doctor` | Confere a instalação e diz por que os números não aparecem |
| `tokenebb plan` | Começo uma tarefa grande agora ou espero a renovação? Também no painel |
| `tokenebb warn on` | O Claude Code mostra um aviso quando você manda um pedido com mais de 90% usados. Põe um hook no `settings.json` de cada conta; `warn off` tira |
| `tokenebb telegram on` | Avisos de limite pelo seu próprio bot do Telegram. O token fica em `~/.tokenebb/config.json` |
| `tokenebb updates on` | Consulta o GitHub uma vez por dia para saber se há versão nova |

A barra de status também mostra quando a conta atual vai acabar e a folga da outra IA.
`warn`, `telegram` e `updates` nascem desligados.

## Compartilhe a sua semana

- Aba **Compartilhar:** cartões da sua semana (foco, constância, entrega...), em formato quadrado ou stories. Sem nomes de projetos, arquivos ou contas.
- Os dois mostram seus **recordes semanais** por padrão, então uma semana fraca não baixa os números. Os recordes contam a partir de agora.
- **Cartão no perfil do GitHub** (desligado por padrão): ligue no fim da aba Compartilhar, ou `tokenebb github` mostra a prévia, `tokenebb github on` publica no repositório `usuario/usuario` uma vez por dia. Precisa do [GitHub CLI](https://cli.github.com) autenticado. Qualquer pessoa verá.

![Exemplo de cartão no perfil](docs/pt/perfil-exemplo.svg)

## Previsão, relatórios e ajustes

- **Previsão:** quando uma janela for acabar antes de renovar, o cartão diz quando.
- Aba **Relatórios:** resumo, contas lado a lado, projetos (com CSV), hábitos e semanas anteriores. `tokenebb report`.
- **Orçamento por projeto:** `tokenebb budget 30` na pasta avisa quando passar de 30% da semana.
- **Lembretes de pausa:** depois de 50 minutos de uso, lembra de esticar e beber água. `tokenebb breaks 45` / `off`.
- **Bastão automático** (desligado por padrão): `tokenebb auto-handoff on` grava o resumo aos 90%.
- **Aviso no celular** (desligado por padrão): `tokenebb phone on` e assine o tópico no app ntfy.

## Avisos

| Aviso | Quando |
|---|---|
| Janela renovada | Chega o horário de renovação de uma janela que você usou |
| Quase no limite | Uma janela chega a 80% (uma vez por janela) |
| Use antes que suma | A semana renova em até 24 horas com 40% ou mais sobrando |
| Tarefa concluída | Uma tarefa da fila termina ou falha |

No macOS, eles vêm do app da barra de menu; se ele estiver fechado ou sem permissão,
são enviados por AppleScript. Se você ligar, os avisos de limite também vão para o celular
(`tokenebb phone on`) ou o Telegram (`tokenebb telegram on`). O Linux usa `notify-send`; o Windows usa o balão da
bandeja. O computador precisa estar ligado e acordado.

## Passar o bastão

Quando uma IA estiver acabando, rode isto dentro da pasta do projeto (ou clique no
cartão da conta no painel):

```sh
tokenebb handoff
```

Ele grava `TOKENEBB_HANDOFF.md` com o primeiro pedido, os pedidos mais recentes, a
última resposta, os arquivos editados e o `git status`, e mostra o comando para
continuar na outra IA. É montado no seu computador, sem chamar nenhum modelo, então
funciona mesmo sem limite.

**Revise o arquivo antes de continuar:** o conteúdo vai para o outro provedor.
Formatos comuns de segredo são ocultados, sem garantia total. Coloque
`TOKENEBB_HANDOFF.md` no `.gitignore` do seu projeto.

## Fila da renovação

```sh
tokenebb queue add codex "revise o tratamento de erros da API"
tokenebb queue add claude-trabalho "atualize o changelog" --edit
```

- Roda depois que a janela esgotada renova, ou na próxima renovação de 5 horas.
- Usa as ferramentas oficiais: `claude -p` ou `codex exec`, uma tarefa por vez, com
  limite de 1 hora.
- **Só leitura por padrão** (modo `plan` no Claude, sandbox `read-only` no Codex).
  `--edit` permite alterar arquivos (`acceptEdits` / `workspace-write`). As permissões
  nunca são ignoradas, e as suas regras continuam valendo.
- Tarefas interrompidas por uma reinicialização não são refeitas.
- Ela roda sem supervisão e gasta a sua cota.
- No macOS, pode aparecer um pedido para o Python acessar a pasta do projeto.

## Como funciona

```
Claude Code ──barra de status─▶ coletor.py ──▶ ~/.tokenebb/claude/*.json ─┐
Codex ──arquivos de sessão (~/.codex/sessions) ──────────────────────────────┤
                                                                        ▼
                                          tokenebb.py serve (127.0.0.1:8765)
                                             │            │            │
                                         painel       menu        avisos, fila
```

O uso por projeto é calculado a partir dos históricos das sessões. Os tokens têm
pesos (entrada 1, saída 5, gravação de cache 1,25, leitura de cache 0,1) para dividir
o percentual semanal entre os projetos. É uma estimativa.

## Privacidade e segurança

- Limites, históricos e estatísticas ficam no seu computador. O Tokenebb não usa
  chave de API, não lê as credenciais das suas IAs e não envia telemetria.
- Só funções **desligadas por padrão** falam com fora: o aviso no celular (ntfy.sh) e o do
  Telegram enviam nomes das contas e percentuais; o cartão do GitHub publica os totais da semana;
  o aviso de versão nova consulta o GitHub e não envia nada seu.
- O painel atende só em `127.0.0.1`, confere o cabeçalho `Host` e exige, em toda ação,
  uma requisição da mesma origem com um cabeçalho próprio.
- O painel só grava em pastas que já têm uma sessão.
- Qualquer programa ou pessoa com acesso à sua porta local pode usar o painel; não o
  exponha na rede e evite usá-lo em computadores compartilhados.
- Conteúdo só chega a um provedor de IA por uma tarefa da fila ou por um bastão que
  você continuar.

## Problemas comuns

| Problema | O que conferir |
|---|---|
| "Sem dados ainda" no Claude | Mande uma mensagem no Claude Code com essa conta. Os limites exigem plano Pro ou Max |
| Números parecem antigos | Eles só atualizam quando você usa cada ferramenta |
| Não chega notificação | Rode `tokenebb test`; confira a permissão e o modo Foco / Não Perturbe |
| `tokenebb: command not found` | Coloque `~/.local/bin` no `PATH` |
| Painel não abre | Veja `~/.tokenebb/erros.log` (macOS) ou rode `tokenebb serve` |
| Porta 8765 ocupada | Mude `PORTA` em `comum.py` e `painel` nos arquivos de `menubar/`, e reinstale |
| Tarefa da fila falhou | `tokenebb queue log <id>`; confira o login da ferramenta |

## Limitações

- O chat do ChatGPT tem limites próprios, diferentes do Codex, e fica de fora.
- Uso pelo site ou celular só aparece no próximo uso pelo terminal.
- Depende de formatos de arquivos locais que podem mudar em novas versões.
- Cada computador mostra só o que foi registrado nele.

## Desenvolvimento

```sh
python3 -m unittest testes   # testes
python3 instalar.py          # testar suas mudanças
```

| Arquivo | Papel |
|---|---|
| `extras.py` / `perfil.py` | Previsão, planejador e avisos / cartão do GitHub |
| `gancho.py` / `diagnostico.py` | Aviso antes do pedido / `doctor` |
| `tokenebb.py` | Comandos, servidor HTTP e avisos |
| `fontes.py` / `coletor.py` | Lê os limites / coletor da barra de status do Claude |
| `sessoes.py` | Históricos: bastão e uso |
| `escolha.py` / `fila.py` | Escolha da conta / fila |
| `avisos.py` | Regras e notificações |
| `terminal.py` / `painel.html` | Saída no terminal / painel |
| `textos.py` | Traduções (o português é a chave) |
| `menubar/Tokenebb.swift` | App da barra de menu do macOS |
| `menubar/windows/` / `menubar/linux/` | Ícone da bandeja (beta) |
| `instalar.py` / `comum.py` | Instalador / caminhos e JSON |

Veja o [CONTRIBUTING.md](CONTRIBUTING.md).

---

Projeto independente, sem vínculo com a Anthropic ou a OpenAI. [Licença MIT](LICENSE).
