<img src="docs/logo.svg" width="88" alt="">

# Tokentide

**A maré dos seus limites de IA.** Veja os limites do Claude Code e do Codex em um
só lugar, saiba quando renovam e passe o trabalho para a IA que ainda tem folga.

[Site](https://lvdamaceno.github.io/tokentide/) · [English](README.md)

## Funções

| | |
|---|---|
| **Limites** | Janelas de 5 horas e semanal de cada conta, com contagem regressiva |
| **Use agora** | Qual conta tem mais folga neste momento |
| **Avisos** | Janela renovada, 80% usados ou semana prestes a sobrar |
| **Passar o bastão** | Resume a sessão de um projeto para outra IA continuar |
| **Fila da renovação** | Roda uma tarefa quando o limite volta |
| **Para onde foi** | Sessões, pedidos, tokens, modelos e consumo diário por projeto |
| **Interfaces** | Painel web, terminal e app de barra de menu no macOS, em português ou inglês |

## Requisitos

- Python 3.9 ou mais novo, sem bibliotecas externas.
- Claude Code (plano Pro ou Max) e/ou Codex CLI (plano do ChatGPT).
- App de menu no macOS: ferramentas de linha de comando do Xcode (`xcode-select --install`).

O uso diário é no macOS. **Linux e Windows ainda não foram testados à mão.**

## Instalar

### No Mac, do jeito fácil

Abra o **Terminal** (aperte ⌘ + espaço e digite "Terminal"), cole a linha abaixo e
aperte Return:

```sh
curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash
```

Se a Apple pedir para instalar ferramentas de desenvolvedor, clique em **Instalar**,
espere e rode o comando de novo. O painel abre sozinho. Depois clique em
**Permitir** nas notificações. Você precisa ter o Claude Code ou o Codex
instalado e logado.

### Bandeja no Windows e no Linux (beta)

Baixe o [Tokentide-windows.zip](https://github.com/lvdamaceno/tokentide/releases/latest/download/Tokentide-windows.zip) (rode `Instalar-Windows.cmd`) ou o [Tokentide-linux.tar.gz](https://github.com/lvdamaceno/tokentide/releases/latest/download/Tokentide-linux.tar.gz) (rode `./instalar-linux.sh`). Precisa de Python 3.9+. Ainda não testado em Windows ou Linux de verdade: relatos são bem-vindos.

### Homebrew

```sh
brew install lvdamaceno/tap/tokentide
tokentide install
```

### Pelo código-fonte (todos os sistemas)

```sh
git clone https://github.com/lvdamaceno/tokentide.git
cd tokentide
python3 instalar.py
```

No Windows, use `python`. As contas (`~/.claude`, `~/.claude-*` e Codex) são
detectadas sozinhas. Para escolher as do Claude na primeira instalação:

```sh
python3 instalar.py trabalho=~/.claude-trabalho estudos=~/.claude-estudos
```

Abra http://127.0.0.1:8765. Os números do Claude aparecem depois da primeira
mensagem no Claude Code.

**O instalador** copia o app para `~/.tokentide/app`, configura a barra de status de
cada conta do Claude (a sua continua funcionando, e o `settings.json` é copiado
antes), inicia o serviço no login, cria o comando `tokentide` em `~/.local/bin`
(macOS e Linux) e, no macOS, o app `~/Applications/Tokentide.app`.

Atualizar: `git pull && python3 instalar.py`. Remover: `python3 instalar.py --remover`
(os dados ficam em `~/.tokentide`).

## Painel, menu e terminal

- **Painel:** abas Limites (clique no cartão para passar o bastão), Para onde foi,
  Fila da renovação e Comandos. O botão PT / EN troca o idioma.
- **Menu do Mac:** mostra a folga de cada conta com um ícone (em "Aparência da barra"
  dá pra trocar os ícones, mostrar os nomes ou só o logo) e abre o painel. Autorize as
  notificações quando o macOS perguntar.

| Comando | O que faz |
|---|---|
| `tokentide` / `tokentide watch` | Limites, uma vez ou ao vivo |
| `tokentide pick [--id]` | Qual conta usar agora |
| `tokentide projects` | Quais projetos gastaram a semana |
| `tokentide handoff [--from claude\|codex]` | Resumo da sessão desta pasta |
| `tokentide queue add <conta> "tarefa" [--edit]` | Roda quando o limite voltar |
| `tokentide queue [list \| log <id> \| remove <id>]` | Gerencia a fila |
| `tokentide lang pt\|en` | Troca o idioma |
| `tokentide json` / `test` / `serve` | JSON / notificação de teste / serviço à mão |

## Avisos

Renovação de janela usada; 80% de uso (uma vez por janela); sobra de 40% ou mais a
menos de 24 h da renovação semanal; e fim de tarefa da fila. O computador precisa
estar ligado e acordado.

## Passar o bastão

`tokentide handoff`, dentro da pasta do projeto, grava `TOKENTIDE_HANDOFF.md` com os
pedidos, a última resposta, os arquivos editados e o `git status`. É montado
localmente, então funciona mesmo sem limite. **Revise antes de continuar:** o
conteúdo vai para a outra IA. Segredos comuns são ocultados, sem garantia total.

## Fila da renovação

A tarefa roda com `claude -p` ou `codex exec` quando o limite volta, uma por vez,
com limite de 1 hora. **Só leitura por padrão**; `--edit` permite alterar arquivos.
As permissões nunca são ignoradas. Ela roda sem supervisão e gasta a sua cota.

## Privacidade

Tudo fica no seu computador: sem chave de API, sem ler credenciais, sem telemetria.
O painel só atende em `127.0.0.1`. Não o exponha na rede. Conteúdo só chega a um
provedor de IA pela fila ou por um bastão que você continuar.

## Problemas comuns

| Problema | O que conferir |
|---|---|
| "Sem dados ainda" | Mande uma mensagem no Claude Code com essa conta |
| Não chega notificação | `tokentide test`; permissão e modo Foco / Não Perturbe |
| `tokentide` não encontrado | `~/.local/bin` no `PATH` |
| Painel não abre | `~/.tokentide/erros.log` (macOS) ou `tokentide serve` |
| Tarefa falhou | `tokentide queue log <id>`; confira o login da CLI |

## Limitações

O chat do ChatGPT tem limites próprios e fica de fora; uso pelo site ou celular só
aparece no próximo uso da CLI; os formatos dos arquivos locais podem mudar; o "%
do limite" por projeto é uma estimativa.

## Desenvolvimento

Testes: `python3 -m unittest testes`. Veja [CONTRIBUTING.md](CONTRIBUTING.md) e a
tabela de arquivos no [README em inglês](README.md#development).

---

Projeto independente, sem vínculo com a Anthropic ou a OpenAI. [Licença MIT](LICENSE).
