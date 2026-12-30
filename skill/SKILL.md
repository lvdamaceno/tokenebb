---
name: tokenebb
description: Usage limits of Claude Code and Codex through the local tokenebb tool. Use when the user asks how much limit or quota is left, when it resets, which AI or account to use now, what used up their week, or wants to hand work over to another AI or queue a task for after the reset.
---

# Tokenebb

Run the installed program with `{{CMD}} <command>`. Answer in the user's language, short.

| The user wants | Command |
|---|---|
| Limits left and reset times | `json` (`renova` is a Unix time: show it as local time) |
| Which account to use now | `pick` |
| Weekly report | `report` |
| Start a big task now or wait? | `plan` |
| Numbers missing or something broken | `doctor` |
| What used the week, per project | `projects` |
| Hand this project over to another AI | `handoff` (add `--from claude` or `--from codex`) |
| Run a task after the reset | `queue add <account id> "task"` (ids from `accounts`) |
| See the queue or a result | `queue list`, `queue log <id>` |

Rules:

- Queued tasks only read. Add `--edit` only if the user explicitly asked to let the task change files.
- After `handoff`, tell the user to review the file before another AI reads it.
- `phone`, `telegram`, `warn`, `updates`, `github`, `auto-handoff`, `budget`, `breaks`, `hide`, `show`, `lang`, `install` and `uninstall` change settings or publish data: run them only when the user asks for that. `{{CMD}} help` lists the options.
