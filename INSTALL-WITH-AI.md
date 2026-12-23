# Ask your AI to install Tokentide

## For you

**Note:** Works if you use Claude Code or Codex in the terminal. If you only use the apps or the websites, no numbers will show up.

1. Open **Claude Code** or **Codex** on your computer.
2. Copy the sentence below, paste it and press Enter.
3. Windows: read `instalar.ps1` and, with permission, run in PowerShell `irm https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.ps1 | iex`.
   If Python is missing, the script asks before installing it.
4. Linux: run `curl -fsSL https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.sh | bash`.
   For the tray icon the script asks for `sudo`: tell the person, who types the password.
5. Check that `http://127.0.0.1:8765/api` returns JSON, then open the dashboard.
6. Explain: numbers show up after the next message in Claude Code (in the terminal)
   or Codex. Web or phone usage does not show. Windows and Linux are beta.
7. Say how to remove it: `python3 instalar.py --remover` (`py -3` on Windows), from
   the installer folder (on Mac: `~/.tokentide/fonte`).
