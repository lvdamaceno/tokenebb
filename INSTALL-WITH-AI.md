# Ask your AI to install Tokentide

## For you

**Note:** Works if you use Claude Code or Codex in the terminal. If you only use the apps or the websites, no numbers will show up.

1. Open **Claude Code** or **Codex** on your computer.
2. Copy the sentence below, paste it and press Enter.
3. Read what the AI explains and approve the steps.

```
Install Tokentide on my computer following this guide: https://raw.githubusercontent.com/lvdamaceno/tokentide/main/INSTALL-WITH-AI.md . I am not technical: explain each step in plain words and ask for my confirmation before installing anything.
```

---

## For the AI doing the install

Tokentide shows Claude Code and Codex usage limits in a local dashboard
(http://127.0.0.1:8765). Source: https://github.com/lvdamaceno/tokentide

**Rules**
- Use plain language. Before each command, say in one sentence what it does.
- Ask before installing software (Python, Homebrew, Apple tools, system packages).
- Never ask for passwords in chat. If the system needs one, the person types it in the system prompt.
- Read the installer before running it. If something fails, show and explain the error; do not change other settings.

**What the install changes:** copies the app to `~/.tokentide`, sets the Claude Code
status line (keeping a copy of `settings.json`), starts the service at login and,
when possible, adds a menu bar or tray icon.

**Steps**
1. Find out the operating system and ask whether the person uses Claude Code or Codex in
   the terminal. If they only use the app or website, say no numbers will show up and ask
   whether they still want to install.
2. macOS: read `https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh`, then run
   `curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash`.
   If Apple's tools window opens, tell the person to click Install. The script waits;
   use a long timeout or run it in the background.
3. Windows: check `py -3 --version` (3.9 or newer). If missing, with permission:
   `winget install -e --id Python.Python.3.13`. Download
   https://github.com/lvdamaceno/tokentide/releases/latest/download/Tokentide-windows.zip,
   extract it to a user folder and, inside `Tokentide`, run `py -3 instalar.py`.
4. Linux: download
   https://github.com/lvdamaceno/tokentide/releases/latest/download/Tokentide-linux.tar.gz,
   extract and run `python3 instalar.py`. For the icon on Ubuntu/Debian (needs sudo,
   the person types the password): `sudo apt install python3-gi gir1.2-ayatanaappindicator3-0.1 libnotify-bin`.
5. Check that `http://127.0.0.1:8765/api` returns JSON, then open the dashboard.
6. Explain: numbers show up after the next message in Claude Code (in the terminal)
   or Codex. Web or phone usage does not show. Windows and Linux are beta.
7. Say how to remove it: `python3 instalar.py --remover` (`py -3` on Windows), from
   the installer folder (on Mac: `~/.tokentide/fonte`).
