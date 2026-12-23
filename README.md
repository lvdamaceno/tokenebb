<img src="docs/logo.svg" width="88" alt="">

# Tokentide

[![Sponsor](https://img.shields.io/badge/%E2%99%A5-Sponsor-6d32d9?style=for-the-badge)](https://github.com/sponsors/lvdamaceno)

**The tide of your AI limits.** See your Claude Code and Codex usage limits in one
place, get told when they reset, and move your work to whichever AI still has room.

**English** · 🇧🇷 [**Leia em português**](README.pt-BR.md) · [Website](https://lvdamaceno.github.io/tokentide/)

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
| **Alerts** | Window reset, 80% used, or weekly quota about to go unused |
| **Handoff** | Summarizes a project's session so another AI can continue it |
| **Reset queue** | Runs a task when the limit comes back |
| **Usage** | Which projects used your week: tokens per model, hours of use, tools, most edited files, daily chart |
| **Interfaces** | Web dashboard, CLI, macOS menu bar app and Windows/Linux tray (beta), in English or Portuguese |

More providers can be plugged in with a small JSON file: see [PROVEDORES.md](PROVEDORES.md).

## Which AIs

| AI | What you see |
|---|---|
| Claude Code, Codex | Limits, resets, handoff, queue, usage by project |
| Gemini CLI, Copilot CLI, Qwen Code (beta) | Replies and tokens used; these tools do not record a limit |
| Anything else | Limits from a small JSON file, see [PROVEDORES.md](PROVEDORES.md) |

Choose which ones appear with the chips on the dashboard, or `tokentide hide <id>` / `show <id>`.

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
curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash
```

If an Apple window asks to install developer tools, click **Install**, wait, and
run the command again. The dashboard opens by itself. Then click **Allow** when
macOS asks about notifications. You still need Claude Code or Codex installed and
signed in.

### Linux, one line (beta)

```sh
curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash
```

Asks before installing the tray icon packages (apt, dnf or pacman). On GNOME the icon may need the AppIndicator extension.

### Windows, one line (beta)

In **PowerShell**:

```powershell
irm https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.ps1 | iex
```

Offers to install Python if it is missing. Both installers pass automated tests; nobody has tried them on a personal computer yet, so reports are welcome.
Prefer a file? [Windows zip](https://github.com/lvdamaceno/tokentide/releases/latest/download/Tokentide-windows.zip) · [Linux tar.gz](https://github.com/lvdamaceno/tokentide/releases/latest/download/Tokentide-linux.tar.gz).

### Homebrew

```sh
brew install lvdamaceno/tap/tokentide
tokentide install
```

### npm

Needs Node and Python 3.9+.

```sh
npm install -g tokentide
tokentide install
```

### From source (all systems)

```sh
git clone https://github.com/lvdamaceno/tokentide.git
cd tokentide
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

- Copies the app to `~/.tokentide/app`.
- Sets a status line in each Claude account to collect its limits. Your existing
  status line keeps running, and `settings.json` is first copied to
  `settings.json.before-tokentide`.
- Starts the background service at login (LaunchAgent on macOS, autostart entry
  on Linux, Startup folder on Windows).
- Adds the `tokentide` command to `~/.local/bin` (macOS and Linux; make sure it
  is in your `PATH`). On Windows, run `python %USERPROFILE%\.tokentide\app\tokentide.py`.
- On macOS, builds `~/Applications/Tokentide.app`.

### Update and uninstall

```sh
git pull && python3 instalar.py     # update
python3 instalar.py --remover       # uninstall
```

Uninstalling restores your status lines and removes the login items, the command
and the app. Your data stays in `~/.tokentide`; delete that folder to remove it.

## Dashboard

http://127.0.0.1:8765, light by default with a dark mode switch.

- **Limits** — the recommended account and one card per account. There is also a **Handoff** tab; clicking a card opens it, to
  create a handoff from one of its sessions.
- **Usage** — per account and per project for the current weekly window (or the
  last 7 days): sessions, your prompts, AI replies, tool calls, input, output and
  cache tokens, a per-model breakdown, hours of use, response times, effort level,
  most used tools, most edited files and daily usage.
- **Reset queue** — add, follow and remove tasks, and read their output.
- **Commands** — every CLI command, ready to copy.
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
| `tokentide` | Current limits and which account to use |
| `tokentide watch` | The same, refreshed every 15 seconds |
| `tokentide json` | Limits as JSON |
| `tokentide pick [--id]` | Which account to use now (`--id` for scripts) |
| `tokentide projects` | Which projects used the weekly limit |
| `tokentide handoff [--from claude\|codex]` | Summary of this folder's latest session |
| `tokentide queue add <account> "task" [--edit]` | Run in this folder when the limit is back |
| `tokentide queue [list \| log <id> \| remove <id>]` | Manage the queue |
| `tokentide lang pt\|en` | Change the language |
| `tokentide test` | Send a test notification |
| `tokentide serve` | Start the service by hand |

Account ids are `claude-<name>` and `codex`; `tokentide json` lists them.

**Use now** ignores accounts with any window at 99% or more and picks the one with
the most room in its tightest window. A window resetting within 20 minutes counts
as free.

## Share your week

- **Share** tab: cards with your week (focus, consistency, delivery...), as square or story images for social networks. No project, file or account names.
- **GitHub profile card** (off by default): `tokentide github` previews it, `tokentide github on` publishes it to your `username/username` repository once a day. Needs the [GitHub CLI](https://cli.github.com) signed in. Everyone can see it.

![Example profile card](docs/perfil-exemplo.svg)

## Forecast, reports and settings

- **Forecast:** when a window would run out before it resets, the card says when.
- **Reports** tab: summary, accounts side by side, projects (with CSV export), habits and past weeks. `tokentide report`.
- **Project budgets:** `tokentide budget 30` in a project folder alerts when it uses more than 30% of the week.
- **Break reminders:** after 50 minutes of AI use, a nudge to stretch and drink water. `tokentide breaks 45` / `off`.
- **Automatic handoff** (off by default): `tokentide auto-handoff on` writes the summary at 90%.
- **Phone alerts** (off by default): `tokentide phone on`, then subscribe to the topic in the ntfy app.

## Alerts

| Alert | When |
|---|---|
| Window reset | The reset time of a window you had used arrives |
| Almost at the limit | A window reaches 80% (once per window) |
| Use it or lose it | The week resets within 24 hours with 40% or more unused |
| Task finished | A queued task ends or fails |

On macOS they come from the menu bar app; if it is closed or not allowed, they
are sent through AppleScript. Linux uses `notify-send`; Windows uses a tray
balloon. Your computer must be on and awake.

## Handoff

When one AI is running out, run this inside the project folder (or click the
account's card in the dashboard):

```sh
tokentide handoff
```

It writes `TOKENTIDE_HANDOFF.md` with the first request, the latest requests, the
last answer, edited files and `git status`, and prints the command to continue in
the other AI. It is built locally, without calling any model, so it works even at
the limit.

**Review the file before continuing**: its contents go to the other provider.
Common secret formats are masked, but this is best effort. Add
`TOKENTIDE_HANDOFF.md` to your project's `.gitignore`.

## Reset queue

```sh
tokentide queue add codex "review the error handling in the API"
tokentide queue add claude-work "update the changelog" --edit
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
Claude Code ──status line──▶ coletor.py ──▶ ~/.tokentide/claude/*.json ─┐
Codex ──session files (~/.codex/sessions) ──────────────────────────────┤
                                                                        ▼
                                          tokentide.py serve (127.0.0.1:8765)
                                             │            │            │
                                         dashboard     menu bar     alerts, queue
```

Usage per project is computed from session transcripts. Tokens are weighted
(input 1, output 5, cache write 1.25, cache read 0.1) to split the weekly
percentage across projects. It is an estimate.

## Privacy and security

- Limits, transcripts and statistics stay on your computer. Tokentide uses no API
  keys, reads no credentials and sends no telemetry. The one exception is phone alerts,
  **off by default**: when on, account names and percentages go through ntfy.sh.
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
| No notification | Run `tokentide test`; check notification permission and Focus / Do Not Disturb |
| `tokentide: command not found` | Add `~/.local/bin` to your `PATH` |
| Dashboard does not open | See `~/.tokentide/erros.log` (macOS), or run `tokentide serve` |
| Port 8765 in use | Change `PORTA` in `comum.py` and `painel` in `menubar/Tokentide.swift`, then reinstall |
| Queued task failed | `tokentide queue log <id>`; check that the CLI is logged in |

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
| `tokentide.py` | CLI, HTTP server and alert loop |
| `fontes.py` / `coletor.py` | Read limits / Claude status line collector |
| `sessoes.py` | Transcripts: handoff and usage |
| `escolha.py` / `fila.py` | Account choice / reset queue |
| `avisos.py` | Alert rules and notifications |
| `terminal.py` / `painel.html` | Terminal output / dashboard |
| `textos.py` | Translations (Portuguese is the key) |
| `menubar/Tokentide.swift` | macOS menu bar app |
| `menubar/windows/` / `menubar/linux/` | Tray icon (beta) |
| `instalar.py` / `comum.py` | Installer / paths and JSON |

See [CONTRIBUTING.md](CONTRIBUTING.md).

---

Tokentide is an independent project, not affiliated with or endorsed by Anthropic
or OpenAI. [MIT License](LICENSE).
