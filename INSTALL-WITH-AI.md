# Ask your AI to install Tokenebb

## For you

**Note:** Works if you use Claude Code or Codex in the terminal. If you only use the apps or the websites, no numbers will show up.

1. Open **Claude Code** or **Codex** on your computer.
2. Copy the sentence below, paste it and press Enter.
3. Read what the AI explains and approve the steps.

```
Install Tokenebb on my computer following this guide: https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/INSTALL-WITH-AI.md . I am not technical: explain each step in plain words and ask for my confirmation before installing anything.
```

---

## For the AI doing the install

Tokenebb shows Claude Code and Codex usage limits in a local dashboard
(http://127.0.0.1:8765). Source: https://github.com/lvdamaceno/tokenebb

**Rules**
- Use plain language. Before each command, say in one sentence what it does.
- Ask before installing software (Python, Homebrew, Apple tools, system packages).
- Never ask for passwords in chat. If the system needs one, the person types it in the system prompt.
- Read the installer before running it. If something fails, show and explain the error; do not change other settings.

**What the install changes:** copies the app to `~/.tokenebb`, sets the Claude Code
status line (keeping a copy of `settings.json`), adds the `tokenebb` skill to Claude
Code and Codex, starts the service at login and,
when possible, adds a menu bar or tray icon.

**Steps**
1. Find out the operating system and ask whether the person uses Claude Code or Codex in
   the terminal. If they only use the app or website, say no numbers will show up and ask
   whether they still want to install.
2. macOS: read `https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.sh`, then run
   `curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.sh | bash`.
   If Apple's tools window opens, tell the person to click Install. The script waits;
   use a long timeout or run it in the background.
3. Windows: read `instalar.ps1` and, with permission, run in PowerShell `irm https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.ps1 | iex`.
   If Python is missing, the script asks before installing it.
4. Linux: run `curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokenebb/main/instalar.sh | bash`.
   For the tray icon the script asks for `sudo`: tell the person, who types the password.
5. Check that `http://127.0.0.1:8765/api` returns JSON, then open the dashboard.
6. Explain: numbers show up after the next message in Claude Code (in the terminal)
   or Codex. Web or phone usage does not show. Windows and Linux are beta.
7. Say how to remove it: `python3 instalar.py --remover` (`py -3` on Windows), from
   the installer folder (on Mac: `~/.tokenebb/fonte`).
