"""Português é a chave; este arquivo traz o inglês. Vale para CLI, avisos, painel e instalador."""
import functools
import locale
import os
import subprocess
import sys

import comum


@functools.lru_cache(maxsize=None)
def detectar():
    """Idioma do sistema: português se for pt, senão inglês."""
    nome = os.environ.get("LANG") or ""
    try:
        if sys.platform == "darwin":
            saida = subprocess.run(["defaults", "read", "-g", "AppleLanguages"],
                                   capture_output=True, text=True, timeout=10).stdout
            nome = saida.split('"')[1] if '"' in saida else nome
        elif os.name == "nt":
            nome = locale.getdefaultlocale()[0] or nome
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        pass
    return "pt" if nome.lower().startswith("pt") else "en"


def idioma():
    return comum.ler(comum.CONFIG).get("idioma") or detectar()


def definir(novo):
    if novo not in ("pt", "en"):
        raise ValueError("pt | en")
    config = comum.ler(comum.CONFIG)
    config["idioma"] = novo
    comum.gravar(comum.CONFIG, config)


def T(texto):
    return EN.get(texto, texto) if idioma() == "en" else texto


EN = {
    # avisos
    "de 5 horas": "5-hour", "semanal": "weekly",
    "%s renovou": "%s reset", "Janela %s liberada de novo.": "Your %s window is available again.",
    "%s quase no limite": "%s is almost at its limit", "%.0f%% da janela %s usados.": "%.0f%% of the %s window used.",
    "%s: não desperdice": "%s: use it or lose it",
    "A semana renova em %.0fh e ainda sobram %.0f%%.": "The week resets in %.0fh and %.0f%% is still unused.",
    "Notificações funcionando.": "Notifications are working.",
    "Tarefa %s": "Task %s", "%s (tokenebb queue log %s)": "%s (tokenebb queue log %s)",
    # terminal
    "5 horas": "5 hours", "semana": "week", "Semana": "Week", "sem dados ainda": "no data yet",
    "renovada": "reset", "renova em %s": "resets in %s", "%3d%% livre": "%3d%% free",
    "Use agora: %s (%.0f%% livre na janela mais apertada)": "Use now: %s (%.0f%% free in its tightest window)",
    "Tudo esgotado. A primeira volta em %s.": "Everything is used up. The first one is back in %s.",
    "Sem dados suficientes para sugerir.": "Not enough data for a suggestion.",
    "%s · %.0f%% da semana usados": "%s · %.0f%% of the week used",
    "  %3.0f%% do gasto%s  %s": "  %3.0f%% of spend%s  %s", " ≈ %.0f%% do limite": " ≈ %.0f%% of limit",
    "       %d sessões · %d pedidos · entrada %s · saída %s · cache %s": "       %d sessions · %d prompts · input %s · output %s · cache %s",
    "Sem sessões nos últimos 7 dias.": "No sessions in the last 7 days.",
    "Estimativa pelos tokens registrados neste computador; ignora a diferença entre modelos.": "Estimate based on tokens logged on this computer; it ignores differences between models.",
    # comandos
    "Ver limites": "Limits", "Passar o bastão": "Handoff", "Fila da renovação": "Reset queue", "Sistema": "System",
    "Limites de todas as contas e qual usar agora": "Limits for every account and which one to use now",
    "Atualiza a tela a cada 15 segundos (Ctrl+C sai)": "Refreshes every 15 seconds (Ctrl+C quits)",
    "Os limites em JSON, para scripts": "Limits as JSON, for scripts",
    "Qual conta usar agora": "Which account to use now",
    "Só o identificador da conta, para scripts": "Only the account id, for scripts",
    "Quais projetos gastaram o limite da semana": "Which projects used up the weekly limit",
    "Resume a sessão mais recente da pasta atual": "Summarizes the latest session in the current folder",
    "Força o resumo da sessão do Claude": "Summarizes the Claude session",
    "Força o resumo da sessão do Codex": "Summarizes the Codex session",
    'tokenebb queue add codex "tarefa"': 'tokenebb queue add codex "task"',
    'tokenebb queue add codex "tarefa" --edit': 'tokenebb queue add codex "task" --edit',
    "Roda na pasta atual quando o limite voltar, só lendo": "Runs in the current folder when the limit is back, read-only",
    "O mesmo, podendo alterar arquivos": "Same, allowed to change files",
    "Lista as tarefas": "Lists the tasks", "Mostra o que a IA respondeu": "Shows what the AI answered",
    "Tira a tarefa da fila": "Removes the task from the queue",
    "Troca o idioma": "Changes the language", "Manda uma notificação de teste": "Sends a test notification",
    "Liga o painel à mão (o instalador já deixa ligado)": "Starts the dashboard by hand (the installer already does)",
    "Instala ou atualiza, na pasta do projeto": "Installs or updates, from the project folder",
    "Desinstala, mantendo os dados": "Uninstalls, keeping your data",
    # CLI e servidor
    "Escolha um projeto da lista.": "Pick a project from the list.",
    "Escolha a conta e escreva a tarefa.": "Pick an account and write the task.",
    "Sem registro ainda.": "No log yet.",
    "O sistema bloqueou o acesso à pasta. Libere o Python em Ajustes > Privacidade > Arquivos e Pastas, ou rode `tokenebb handoff` nela.": "The system blocked access to the folder. Allow Python in Settings > Privacy > Files and Folders, or run `tokenebb handoff` inside it.",
    "Leia %s e continue": "Read %s and continue",
    "Essa sessão não está mais na lista. Recarregue a página.": "That session is no longer listed. Reload the page.",
    "Não há conversa para resumir nessa sessão.": "There is no conversation to summarize in that session.",
    'Uso: tokenebb queue add <%s> "tarefa" [--edit]': 'Usage: tokenebb queue add <%s> "task" [--edit]',
    "Na fila (%s). Roda a partir de %s, %s.": "Queued (%s). Runs from %s, %s.",
    "podendo editar arquivos": "allowed to edit files",
    "só lendo (use --edit para permitir edições)": "read-only (use --edit to allow changes)",
    "Fila vazia.": "The queue is empty.", "Removida.": "Removed.", "Não encontrei essa tarefa.": "Task not found.",
    "Nenhuma sessão encontrada para este diretório.": "No session found for this folder.",
    "Resumo de %s salvo em %s": "Summary of %s saved to %s",
    "Revise o arquivo: ao continuar, o conteúdo vai para a outra IA.": "Review the file: when you continue, its contents go to the other AI.",
    "Continuar com:  %s": "Continue with:  %s", "Uso: tokenebb lang pt|en": "Usage: tokenebb lang pt|en",
    "Tokenebb em %s": "Tokenebb at %s",
    "não encontrei o programa `%s` no PATH": "could not find the `%s` program in PATH",
    "esperando": "waiting", "rodando": "running", "feita": "done", "falhou": "failed", "interrompida": "interrupted",
    # resumo de passagem
    "[oculto]": "[hidden]", "# Passagem de bastão (%s, %s)": "# Handoff (%s, %s)",
    "Continue o trabalho abaixo. Confira os arquivos antes de mudar algo.": "Continue the work below. Check the files before changing anything.",
    "## Pedido inicial": "## First request", "## Últimos pedidos": "## Latest requests",
    "## Última resposta da IA anterior": "## Last answer from the previous AI",
    "## Arquivos editados": "## Edited files",
    # instalador e coletor
    "%s: %.0f%% usado": "%s: %.0f%% used",
    "Não consegui ler %s; nada foi alterado nele.": "Could not read %s; it was not changed.",
    "Já existe outro %s; atalho não criado.": "Another %s already exists; shortcut not created.",
    "Sem o Swift: app de menu não instalado (rode `xcode-select --install`).": "Swift not found: menu bar app not installed (run `xcode-select --install`).",
    "Não consegui iniciar %s; ele abre no próximo login.": "Could not start %s; it will open at next login.",
    "Removido. Se o painel ainda estiver aberto no Windows/Linux, ele fecha ao reiniciar.": "Removed. If the dashboard is still running on Windows/Linux, it stops after a restart.",
    "Conta inválida: %s (use nome=pasta)": "Invalid account: %s (use name=folder)",
    "Encontrei %s em %s": "Found %s in %s", "Codex: encontrado": "Codex: found", "Codex: não encontrado": "Codex: not found",
    "Instalado. Painel em %s": "Installed. Dashboard at %s",
    # painel
    "Limites": "Limits", "Para onde foi": "Usage", "Comandos": "Commands", "Recomendado": "Recommended",
    "Use agora": "Use now", "livre": "free", "usado": "used", "na janela mais apertada": "in its tightest window",
    "Clique em uma conta para passar o bastão dela para outra IA.": "Click an account to hand its work off to another AI.",
    "Sem dados ainda. Mande uma mensagem no terminal com esta conta.": "No data yet. Send a message from the terminal with this account.",
    "Atualizado há": "Updated", "atrás": "ago", "Renovada": "Reset", "Renova em": "Resets in",
    "Resume uma sessão para você continuar na outra IA. O arquivo é salvo na pasta do projeto.": "Summarizes a session so you can continue in the other AI. The file is saved in the project folder.",
    "Sessão": "Session", "Gerar resumo": "Create summary", "Procurando sessões…": "Looking for sessions…",
    "Nenhuma sessão recente desta conta": "No recent session for this account",
    "Salvo em": "Saved to", "Revise antes de continuar: o conteúdo vai para a outra IA.": "Review it before continuing: its contents go to the other AI.",
    "Copiar": "Copy", "Copiado": "Copied", "Lendo as sessões…": "Reading sessions…",
    "Sessões": "Sessions", "Seus pedidos": "Your prompts", "Respostas da IA": "AI replies",
    "Ferramentas usadas": "Tool calls", "Entrada nova": "Fresh input", "Saída": "Output",
    "Cache gravado": "Cache writes", "Cache lido": "Cache reads", "Veio do cache": "From cache",
    "Saída por pedido": "Output per prompt", "Modelos": "Models", "Consumo por dia": "Daily usage",
    "do período": "of the period", "últimos 7 dias": "last 7 days", "da semana usados": "of the week used",
    "Desde": "Since", "do gasto": "of spend", "do limite": "of limit", "última atividade": "last activity",
    "Estimativa pelos tokens registrados neste computador. O \"% do limite\" reparte o uso da semana entre os projetos e ignora a diferença de preço entre modelos.": "Estimate based on tokens logged on this computer. \"% of limit\" splits the week's usage across projects and ignores price differences between models.",
    "Nova tarefa": "New task", "Ela roda sozinha quando o limite da conta voltar.": "It runs on its own when the account's limit is back.",
    "Conta": "Account", "Projeto": "Project", "O que a IA deve fazer?": "What should the AI do?",
    "Colocar na fila": "Add to queue", "Tarefa na fila.": "Task queued.", "Não consegui falar com o Tokenebb.": "Could not reach Tokenebb.",
    "Ver resposta": "Show answer", "Esconder resposta": "Hide answer", "Remover": "Remove",
    "Roda a partir de": "Runs from", "Prevista para": "Scheduled for", "pode alterar arquivos": "may change files",
    "só leitura": "read-only", "Nenhuma tarefa na fila.": "No tasks in the queue.",
    "O Tokenebb não está respondendo. Os números acima podem estar velhos.": "Tokenebb is not responding. The numbers above may be stale.",
    "Quase no limite": "Almost at the limit", "Carregando…": "Loading…",
    "Recordes semanais": "Weekly records",
    "Recordes": "Records",
    "Esta semana": "This week",
    "meu horário de pico": "my peak hour",
    "ferramentas usadas": "tools used",
    "linhas alteradas": "lines changed",
    "Instale o GitHub CLI (cli.github.com) e rode: gh auth login": "Install the GitHub CLI (cli.github.com) and run: gh auth login",
    "Crie no GitHub o repositório público %s (com README) e tente de novo.": "Create the public repository %s on GitHub (with a README) and try again.",
    "Cartão enviado. Cole esta linha no README do seu perfil:": "Card sent. Paste this line into your profile README:",
    "Prévia em %s. Para publicar no seu perfil: tokenebb github on": "Preview at %s. To publish it on your profile: tokenebb github on",
    "Mostra um cartão de uso no seu perfil do GitHub": "Shows a usage card on your GitHub profile",
    "Cartão no perfil do GitHub": "GitHub profile card",
    "Publica uma vez por dia os totais da sua semana no seu perfil. Qualquer pessoa verá. Sem nomes de projetos. Precisa do GitHub CLI autenticado.": "Publishes your weekly totals to your profile once a day. Anyone can see it. No project names. Needs the GitHub CLI signed in.",
    "Cole esta linha no README do seu perfil:": "Paste this line into your profile README:",
    "Compartilhar": "Share",
    "Enquanto a cidade dormia, o trabalho andava.": "While the city slept, the work moved on.",
    "Comecei cedo e o dia rendeu.": "Started early and the day paid off.",
    "Tarde produtiva, do jeito que eu gosto.": "A productive afternoon, just how I like it.",
    "Fim de dia também é hora de construir.": "Evenings are for building too.",
    "Foco": "Focus",
    "de trabalho em movimento": "of work in motion",
    "Ideias saindo do papel, uma de cada vez.": "Ideas leaving the drawing board, one at a time.",
    "Constância": "Consistency",
    "dia construindo": "day building",
    "dias construindo": "days building",
    "Um passo por dia vai longe.": "One step a day goes a long way.",
    "Entrega": "Delivery",
    "linhas alteradas com as IAs": "lines changed with the AIs",
    "Construir, revisar, simplificar e repetir.": "Build, review, simplify, repeat.",
    "Várias frentes": "Many fronts",
    "projetos tocados": "projects moved forward",
    "Cada um andou um pouco mais.": "Each one got a little further.",
    "Parceria": "Teamwork",
    "pedidos feitos às IAs": "prompts sent to the AIs",
    "Boas perguntas, bons resultados.": "Good questions, good results.",
    "Melhor horário": "Best hour",
    "meu pico da semana": "my peak this week",
    "pedidos": "prompts",
    "IA": "AI",
    "DIÁRIO DE BORDO": "SHIP'S LOG",
    "medido no meu computador pelo Tokenebb": "measured on my computer by Tokenebb",
    "Copiar imagem": "Copy image",
    "Baixar imagem": "Download image",
    "Atualiza sozinho a cada minuto": "Updates itself every minute",
    "Escolha um cartão. Nomes de projetos, arquivos e contas nunca aparecem. Para postar a imagem, copie ou baixe e anexe.": "Pick a card. Project, file and account names never show up. To post the image, copy or download it and attach it.",
    "Violeta": "Violet",
    "Escuro": "Dark",
    "Claro": "Light",
    "Quadrado": "Square",
    "Stories": "Stories",
    "Ainda não há atividade nesta semana para mostrar.": "No activity to show this week yet.",
    "Projeto": "Project", "IAs": "AIs", "com as IAs trabalhando": "with the AIs working", "contas": "accounts", "Destaques": "Highlights",
    "Projeto que mais levou tempo": "Project that took the most time", "Dia mais puxado": "Busiest day", "Modelo mais usado": "Most used model",
    "Comparação entre contas": "Accounts side by side", "Conta": "Account", "Livre": "Free", "Tempo por projeto": "Time per project",
    "Todos os projetos": "All projects", "Baixar CSV": "Download CSV", "Pedidos por sessão": "Prompts per session", "Tempo por pedido": "Time per prompt",
    "Resumo": "Summary", "Contas": "Accounts", "Hábitos": "Habits", "Histórico": "History", "Semana atual de cada conta": "Each account's current week",
    "Levante e estique o corpo por uns minutos.": "Get up and stretch for a few minutes.", "Hora de beber um copo de água.": "Time to drink a glass of water.",
    "Olhe para algo distante por 20 segundos e pisque bastante.": "Look at something far away for 20 seconds and blink a few times.",
    "Ajeite a postura, solte os ombros e respire fundo.": "Fix your posture, relax your shoulders and take a deep breath.",
    "Faça uma pausa": "Take a break", "%d min seguidos. %s": "%d min in a row. %s", "Uso: tokenebb breaks <minutos|off>": "Usage: tokenebb breaks <minutes|off>",
    "Lembra de fazer pausa e beber água a cada 50 min de uso": "Reminds you to take a break and drink water every 50 min of use",
    "Lembretes de pausa": "Break reminders", "Depois de um tempo seguido usando as IAs, lembra de esticar, beber água e descansar os olhos. Uma parada de 10 minutos zera a contagem.": "After a long stretch of using the AIs, reminds you to stretch, drink water and rest your eyes. A 10-minute stop resets the count.",
    "Minutos": "Minutes", "a cada (minutos)": "every (minutes)", "até %s%% da semana": "up to %s%% of the week",
    "Projeto acima do orçamento": "Project over budget", "%s usou %.0f%% da semana (orçamento: %.0f%%).": "%s used %.0f%% of the week (budget: %.0f%%).",
    "Bastão pronto": "Handoff ready", "%s está quase no limite. Resumo salvo em %s.": "%s is almost at its limit. Summary saved in %s.",
    "# Relatório da semana (%s)": "# Weekly report (%s)", "Usado: %.0f%% · livre: %.0f%%": "Used: %.0f%% · free: %.0f%%",
    "Semana anterior: %.0f%%": "Previous week: %.0f%%", "Sem dados ainda nesta semana.": "No data yet this week.",
    "Relatório da semana pronto": "Weekly report ready", "Veja na aba Relatórios ou rode: tokenebb report": "See the Reports tab or run: tokenebb report",
    "Uso: tokenebb budget <%|off>  (na pasta do projeto)": "Usage: tokenebb budget <%|off>  (in the project folder)",
    "Uso: tokenebb %s on|off": "Usage: tokenebb %s on|off", "Tarefa na frente.": "Task moved to the front.",
    "Instale o app ntfy no celular e assine este tópico: %s": "Install the ntfy app on your phone and subscribe to this topic: %s",
    "Os avisos de limite (nomes das contas e percentuais) passam pelo serviço ntfy.sh.": "Limit alerts (account names and percentages) go through the ntfy.sh service.",
    "Não consegui enviar. Ligue antes com: tokenebb phone on": "Could not send. Turn it on first: tokenebb phone on",
    "no ritmo atual acaba %s": "at this pace runs out %s", "Relatório da semana": "Weekly report",
    "Este projeto pode usar até 30% da semana": "This project may use up to 30% of the week",
    "Deixa o resumo pronto quando o limite chega a 90%": "Has the summary ready when the limit hits 90%",
    "Avisos de limite no celular, pelo ntfy.sh": "Limit alerts on your phone, through ntfy.sh",
    "Relatórios": "Reports", "Ajustes": "Settings", "Acaba": "Runs out", "No ritmo atual, acaba": "At this pace, runs out",
    "Semanas anteriores": "Past weeks", "O histórico começa a ser guardado a partir de agora.": "History is recorded from now on.",
    "Bastão automático": "Automatic handoff", "Aos 90% de uma janela, grava o resumo na pasta do projeto mais recente daquela conta.": "At 90% of a window, writes the summary into that account's most recent project folder.",
    "Avisos no celular": "Phone alerts", "Usa o serviço externo ntfy.sh: os nomes das contas e os percentuais passam por ele. Instale o app ntfy e assine o tópico.": "Uses the external ntfy.sh service: account names and percentages go through it. Install the ntfy app and subscribe to the topic.",
    "Tópico": "Topic", "Orçamento por projeto": "Budget per project", "Avisa quando um projeto passar da parte da semana que você definir.": "Alerts when a project goes over the share of the week you set.",
    "% da semana": "% of the week", "Salvar": "Save", "Ligado": "On", "Desligado": "Off", "Passar na frente": "Move to front",
    "Dica: %s do gasto foi em modelos Opus. Tarefas simples podem ir no Sonnet e render mais.": "Tip: %s of the spend went to Opus models. Simple tasks can run on Sonnet and last longer.",
    "Recolher menu": "Collapse menu", "Abrir menu": "Expand menu",
    "1. De qual IA é o trabalho?": "1. Which AI did the work?", "2. Qual conversa?": "2. Which conversation?",
    "%s: %d respostas · %s tokens": "%s: %d replies · %s tokens", "Hoje": "Today", "7 dias": "7 days",
    "Limite não informado por esta ferramenta (beta)": "This tool does not report a limit (beta)",
    "Conta desconhecida.": "Unknown account.", "Uso: tokenebb show|hide <%s>": "Usage: tokenebb show|hide <%s>",
    "Lista as IAs e quais estão escondidas": "Lists the AIs and which are hidden",
    "Esconde uma IA do painel, dos menus e dos avisos": "Hides an AI from the dashboard, menus and alerts",
    "Volta a mostrar": "Shows it again", "Mostrar:": "Show:",
    "A fila só roda em contas do Claude Code e do Codex.": "The queue only runs on Claude Code and Codex accounts.",
    "Ícone da bandeja não instalado. No Ubuntu/Debian: sudo apt install python3-gi gir1.2-ayatanaappindicator3-0.1 libnotify-bin": "Tray icon not installed. On Ubuntu/Debian: sudo apt install python3-gi gir1.2-ayatanaappindicator3-0.1 libnotify-bin",
    "Nenhuma conta ainda. Use o Claude Code ou o Codex uma vez e rode: tokenebb install": "No accounts yet. Use Claude Code or Codex once, then run: tokenebb install",
    "Modelo": "Model", "Parte do gasto": "Share of spend", "Respostas": "Replies", "Nada registrado.": "Nothing recorded.",
    "Horário de pico": "Peak hour", "Tempo ativo": "Active time", "Tempo médio de resposta": "Average response time",
    "Resposta mais longa": "Longest response", "Nível de esforço": "Effort level", "Gasto em subagentes": "Spent in subagents",
    "Conversas compactadas": "Compacted conversations", "Linhas alteradas": "Lines changed", "Valor equivalente na API": "API-equivalent value",
    "Detalhe por modelo": "Breakdown by model", "Horários de uso": "Hours of use", "Ritmo de trabalho": "Work rhythm",
    "Ferramentas mais usadas": "Most used tools", "Arquivos mais editados": "Most edited files", "Tema escuro": "Dark theme",
    "Desligado, a IA só lê.": "When off, the AI can only read.", "Permitir que altere arquivos": "Allow it to change files",
    "Tarefa": "Task", "Semana usada": "Week used", "sessões": "sessions", "tokens escritos pela IA": "tokens written by the AI",
    "tokens reaproveitados": "tokens reused", "Projetos": "Projects", "Clique em um projeto para ver os detalhes.": "Click a project to see the details.",
    "Roda em instantes": "Runs right away", "Deixe algo pronto e a IA começa quando o limite voltar.": "Leave something ready and the AI starts when the limit is back.", "Limites de IA": "AI limits",
}
