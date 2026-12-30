<img src="docs/logo.svg" width="88" alt="">

# Tokenebb

[![Sponsor](https://img.shields.io/badge/%E2%99%A5-Sponsor-0d7490?style=for-the-badge)](https://github.com/sponsors/lvdamaceno)

**The tide of your AI limits.** See your Claude Code and Codex usage limits in one
place, get told when they reset, and move your work to whichever AI still has room.

**English** · 🇧🇷 [**Leia em português**](README.pt-BR.md) · [Website](https://lvdamaceno.github.io/tokenebb/)

- [Features](#features) · [Requirements](#requirements) · [Install](#install)
- [Dashboard](#dashboard) · [Menu bar](#menu-bar-macos) · [Command line](#command-line)
- [Alerts](#alerts) · [Handoff](#handoff) · [Reset queue](#reset-queue)
- [How it works](#how-it-works) · [Privacy and security](#privacy-and-security)
- [Troubleshooting](#troubleshooting) · [Limitations](#limitations) · [Development](#development)

> **Terminal users only.** Works if you use Claude Code or Codex in the terminal. If you only use the apps or the websites, no numbers will show up.

## Features

| | |
|---|---|
| **Limits** | 5-hour and weekly windows for every account, with reset countdowns |
| **Use now** | Which account has the most room at this moment |
| **Alerts** | Window reset, 80% used, or weekly quota about to go unused; optionally on your phone or Telegram |
| **Planner and doctor** | Start a big task now or wait? And why numbers are missing |
| **Handoff** | Summarizes a project's session so another AI can continue it |
| **Reset queue** | Runs a task when the limit comes back |
| **Claude Code and Codex skill** | Ask in plain words, inside the conversation |
| **Usage** | Which projects used your week: tokens per model, hours of use, tools, most edited files, daily chart |
| **Interfaces** | Web dashboard, CLI, macOS menu bar app and Windows/Linux tray (beta), in English or Portuguese |

More providers can be plugged in with a small JSON file: see [PROVEDORES.md](PROVEDORES.md).

## Which AIs

| AI | What you see |
|---|---|
| Claude Code, Codex | Limits, resets, handoff, queue, usage by project |
| Gemini CLI, Copilot CLI, Qwen Code (beta) | Replies and tokens used; these tools do not record a limit |
| Anything else | Limits from a small JSON file, see [PROVEDORES.md](PROVEDORES.md) |

Choose which ones appear with the chips on the dashboard, or `tokenebb hide <id>` / `show <id>`.

## Requirements

- Python 3.9 or newer. No third-party packages.
- Claude Code (Pro or Max plan) and/or Codex CLI (ChatGPT plan).
- For the macOS menu bar app: Xcode command line tools (`xcode-select --install`).

| System | Status |
|---|---|
| macOS | Used daily |
| Linux | Should work, **not yet tested by hand** |
| Windows | Should work, **not yet tested by hand** |

Reports from Linux and Windows are very welcome.

## Install

**Not technical?** [Ask your AI to install it](INSTALL-WITH-AI.md): copy one sentence into Claude Code or Codex.

### macOS, the easy way

Open **Terminal** (press ⌘ + space and type "Terminal"), paste this and press Return:

```sh
curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.sh | bash
```

If an Apple window asks to install developer tools, click **Install**, wait, and
run the command again. The dashboard opens by itself. Then click **Allow** when
macOS asks about notifications. You still need Claude Code or Codex installed and
signed in.

### Linux, one line (beta)

```sh
curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.sh | bash
```

Asks before installing the tray icon packages (apt, dnf or pacman). On GNOME the icon may need the AppIndicator extension.

### Windows, one line (beta)

In **PowerShell**:

```powershell
irm https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.ps1 | iex
```

Offers to install Python if it is missing. Both installers pass automated tests; nobody has tried them on a personal computer yet, so reports are welcome.
Prefer a file? [Windows zip](https://github.com/lvdamaceno/tokenebb/releases/latest/download/Tokenebb-windows.zip) · [Linux tar.gz](https://github.com/lvdamaceno/tokenebb/releases/latest/download/Tokenebb-linux.tar.gz).

### Homebrew

```sh
brew install lvdamaceno/tap/tokenebb
tokenebb install
```

### npm

Needs Node and Python 3.9+.

```sh
npm install -g tokenebb
tokenebb install
```

### From source (all systems)

```sh
git clone https://github.com/lvdamaceno/tokenebb.git
cd tokenebb
python3 instalar.py
```

On Windows use `python` instead of `python3`.

Accounts are detected automatically: `~/.claude`, `~/.claude-*`,
`CLAUDE_CONFIG_DIR` and Codex (`~/.codex` or `CODEX_HOME`). To choose which
Claude accounts to follow, name them on the first install:

```sh
python3 instalar.py work=~/.claude-work personal=~/.claude-personal
```

Then open http://127.0.0.1:8765. Claude numbers appear after your first message in
Claude Code; Codex numbers come from your latest session.

### What the installer changes

- Copies the app to `~/.tokenebb/app`.
- Sets a status line in each Claude account to collect its limits. Your existing
  status line keeps running, and `settings.json` is first copied to
  `settings.json.before-tokenebb`.
- Starts the background service at login (LaunchAgent on macOS, autostart entry
  on Linux, Startup folder on Windows).
- Adds the `tokenebb` command to `~/.local/bin` (macOS and Linux; make sure it
  is in your `PATH`). On Windows, run `python %USERPROFILE%\.tokenebb\app\tokenebb.py`.
- On macOS, builds `~/Applications/Tokenebb.app`.
- Adds the `tokenebb` skill to each Claude account and, if you use it, to Codex.
- Only if you run `tokenebb warn on`: adds a hook to each Claude account's `settings.json`.

### Update and uninstall

```sh
git pull && python3 instalar.py                       # update, from source
brew upgrade tokenebb && tokenebb install             # update, Homebrew
npm install -g tokenebb@latest && tokenebb install    # update, npm
python3 instalar.py --remover                         # uninstall (or: tokenebb uninstall)
```

With the one-line installers, run the same line again to update.

Uninstalling restores your status lines and removes the login items, the command
and the app. Your data stays in `~/.tokenebb`; delete that folder to remove it.

## Dashboard

http://127.0.0.1:8765, light by default with a dark mode switch.

- **Limits** — the recommended account and one card per account. There is also a **Handoff** tab; clicking a card opens it, to
  create a handoff from one of its sessions. The "Big task now?" box says whether to start or wait.
- **Usage** — per account and per project for the current weekly window (or the
  last 7 days): sessions, your prompts, AI replies, tool calls, input, output and
  cache tokens, a per-model breakdown, hours of use, response times, effort level,
  most used tools, most edited files and daily usage.
- **Reset queue** — add, follow and remove tasks, and read their output.
- **Reports** — summary, accounts, projects, habits and past weeks.
- **Share** — social cards and the GitHub profile card.
- **Commands** — every CLI command, one card each, ready to copy.
- **Settings** — break reminders, automatic handoff, phone, Telegram, warnings and budgets.
- **PT / EN** — changes the language everywhere.

## Menu bar (macOS)

Shows the free share of each account's tightest window next to an icon. Under
"Menu bar appearance" you can pick each account's icon, or show names or just
the logo. The menu lists every window with its reset time and opens
the dashboard. Allow notifications when macOS asks. "Quit" closes it until the
next login; reopen it from `~/Applications`.

## Command line

| Command | What it does |
|---|---|
| `tokenebb` | Current limits and which account to use |
| `tokenebb watch` | The same, refreshed every 15 seconds |
| `tokenebb json` | Limits as JSON |
| `tokenebb pick [--id]` | Which account to use now (`--id` for scripts) |
| `tokenebb projects` | Which projects used the weekly limit |
| `tokenebb handoff [--from claude\|codex]` | Summary of this folder's latest session |
| `tokenebb queue add <account> "task" [--edit]` | Run in this folder when the limit is back |
| `tokenebb queue [list \| log <id> \| remove <id>]` | Manage the queue |
| `tokenebb lang pt\|en` | Change the language |
| `tokenebb test` | Send a test notification |
| `tokenebb plan` | Start a big task now, or wait? |
| `tokenebb doctor` | Check the setup |
| `tokenebb serve` | Start the service by hand |

Account ids are `claude-<name>` and `codex`; `tokenebb json` lists them.

**Use now** ignores accounts with any window at 99% or more and picks the one with
the most room in its tightest window. A window resetting within 20 minutes counts
as free.

## Claude Code and Codex skill

The installer adds a `tokenebb` skill to each Claude Code account, and to Codex
(`~/.agents/skills`) if you use it, so you can ask inside a conversation instead of typing
commands:

| You say | It runs |
|---|---|
| "How much limit do I have left?" | `tokenebb json` |
| "Which AI should I use now?" | `tokenebb pick` |
| "How was my week?" | `tokenebb report` |
| "Hand this off to Codex" | `tokenebb handoff` |
| "Queue a review of the API for after the reset" | `tokenebb queue add` |

Just ask. To call it by name, type `/tokenebb` in Claude Code or `$tokenebb` in Codex, followed
by the request. Open a new session after installing. Permission prompts work as usual. Queued tasks
only read unless you explicitly ask to let them edit. `tokenebb uninstall` removes the skill,
and an existing skill with the same name is never overwritten.

## Doctor, planner and more alerts

| Command | What it does |
|---|---|
| `tokenebb doctor` | Checks the setup and says why numbers are missing |
| `tokenebb plan` | Start a big task now, or wait for the reset? Also on the dashboard |
| `tokenebb warn on` | Claude Code shows a warning when you send a prompt with over 90% used. Adds a hook to each account's `settings.json`; `warn off` removes it |
| `tokenebb telegram on` | Limit alerts through your own Telegram bot. The token is stored in `~/.tokenebb/config.json` |
| `tokenebb updates on` | Asks GitHub once a day whether there is a new version |

The status line also shows when the current account will run out and how much room the other AI
has. `warn`, `telegram` and `updates` start turned off.

## Share your week

- **Share** tab: cards with your week (focus, consistency, delivery...), as square or story images for social networks. No project, file or account names.
- Both show your **weekly records** by default, so a slow week does not lower the numbers. Records are kept from now on.
- **GitHub profile card** (off by default): turn it on at the bottom of the Share tab, or `tokenebb github` previews it, `tokenebb github on` publishes it to your `username/username` repository once a day. Needs the [GitHub CLI](https://cli.github.com) signed in. Everyone can see it.

![Example profile card](docs/perfil-exemplo.svg)

## Forecast, reports and settings

- **Forecast:** when a window would run out before it resets, the card says when.
- **Reports** tab: summary, accounts side by side, projects (with CSV export), habits and past weeks. `tokenebb report`.
- **Project budgets:** `tokenebb budget 30` in a project folder alerts when it uses more than 30% of the week.
- **Break reminders:** after 50 minutes of AI use, a nudge to stretch and drink water. `tokenebb breaks 45` / `off`.
- **Automatic handoff** (off by default): `tokenebb auto-handoff on` writes the summary at 90%.
- **Phone alerts** (off by default): `tokenebb phone on`, then subscribe to the topic in the ntfy app.

## Alerts

| Alert | When |
|---|---|
| Window reset | The reset time of a window you had used arrives |
| Almost at the limit | A window reaches 80% (once per window) |
| Use it or lose it | The week resets within 24 hours with 40% or more unused |
| Task finished | A queued task ends or fails |

On macOS they come from the menu bar app; if it is closed or not allowed, they
are sent through AppleScript. If you turn them on, limit alerts also go to your phone
(`tokenebb phone on`) or Telegram (`tokenebb telegram on`). Linux uses `notify-send`; Windows uses a tray
balloon. Your computer must be on and awake.

## Handoff

When one AI is running out, run this inside the project folder (or click the
account's card in the dashboard):

```sh
tokenebb handoff
```

It writes `TOKENEBB_HANDOFF.md` with the first request, the latest requests, the
last answer, edited files and `git status`, and prints the command to continue in
the other AI. It is built locally, without calling any model, so it works even at
the limit.

**Review the file before continuing**: its contents go to the other provider.
Common secret formats are masked, but this is best effort. Add
`TOKENEBB_HANDOFF.md` to your project's `.gitignore`.

## Reset queue

```sh
tokenebb queue add codex "review the error handling in the API"
tokenebb queue add claude-work "update the changelog" --edit
```

- Runs after the exhausted window resets, or at the next 5-hour reset.
- Uses the official CLIs: `claude -p` or `codex exec`, one task at a time, with a
  1-hour timeout.
- **Read-only by default** (Claude `plan` mode, Codex `read-only` sandbox).
  `--edit` allows file changes (`acceptEdits` / `workspace-write`). Permissions
  are never bypassed, and your own allow rules still apply.
- Tasks interrupted by a restart are not retried.
- It runs unattended and uses your quota.
- On macOS you may be asked to let Python access the project folder.

## How it works

```
Claude Code ──status line──▶ coletor.py ──▶ ~/.tokenebb/claude/*.json ─┐
Codex ──session files (~/.codex/sessions) ──────────────────────────────┤
                                                                        ▼
                                          tokenebb.py serve (127.0.0.1:8765)
                                             │            │            │
                                         dashboard     menu bar     alerts, queue
```

Usage per project is computed from session transcripts. Tokens are weighted
(input 1, output 5, cache write 1.25, cache read 0.1) to split the weekly
percentage across projects. It is an estimate.

## Privacy and security

- Limits, transcripts and statistics stay on your computer. Tokenebb uses no API
  keys, reads none of your AI credentials and sends no telemetry.
- Only features that are **off by default** reach outside: phone alerts (ntfy.sh) and Telegram
  alerts send account names and percentages; the GitHub card publishes your weekly totals; the
  new version notice asks GitHub for the latest release and sends none of your data.
- The dashboard listens only on `127.0.0.1`, checks the `Host` header, and
  requires a same-origin request with a custom header for every action.
- The panel only writes to folders that already have a session.
- Any program or user with access to your local port can use the dashboard, so
  do not expose it to a network, and avoid it on shared computers.
- Content reaches an AI provider only through a queued task or a handoff you
  continue.

## Troubleshooting

| Problem | What to check |
|---|---|
| "No data yet" for Claude | Send a message in Claude Code with that account. Limits require a Pro or Max plan |
| Numbers look old | They update only when you use each tool |
| No notification | Run `tokenebb test`; check notification permission and Focus / Do Not Disturb |
| `tokenebb: command not found` | Add `~/.local/bin` to your `PATH` |
| Dashboard does not open | See `~/.tokenebb/erros.log` (macOS), or run `tokenebb serve` |
| Port 8765 in use | Change `PORTA` in `comum.py` and `painel` in `menubar/Tokenebb.swift`, then reinstall |
| Queued task failed | `tokenebb queue log <id>`; check that the CLI is logged in |

## Limitations

- ChatGPT chat limits are separate from Codex and are not included.
- Usage from websites or phones shows up only after your next CLI use.
- It relies on local file formats that may change in new versions of those tools.
- Each computer shows only what was recorded on it.

## Development

```sh
python3 -m unittest testes   # tests
python3 instalar.py          # try your changes
```

| File | Role |
|---|---|
| `extras.py` / `perfil.py` | Forecast, planner and alerts / GitHub card |
| `gancho.py` / `diagnostico.py` | Warning before a prompt / `doctor` |
| `tokenebb.py` | CLI, HTTP server and alert loop |
| `fontes.py` / `coletor.py` | Read limits / Claude status line collector |
| `sessoes.py` | Transcripts: handoff and usage |
| `escolha.py` / `fila.py` | Account choice / reset queue |
| `avisos.py` | Alert rules and notifications |
| `terminal.py` / `painel.html` | Terminal output / dashboard |
| `textos.py` | Translations (Portuguese is the key) |
| `menubar/Tokenebb.swift` | macOS menu bar app |
| `menubar/windows/` / `menubar/linux/` | Tray icon (beta) |
| `instalar.py` / `comum.py` | Installer / paths and JSON |

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

Tokenebb is an independent project, not affiliated with or endorsed by Anthropic
or OpenAI. [MIT License](LICENSE).
