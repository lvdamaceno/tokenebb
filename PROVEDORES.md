# Outras IAs / Other AI providers

Claude Code e Codex são lidos automaticamente. Para mostrar outra IA, grave um JSON
em `~/.tokentide/provedores/<id>.json` (`<id>`: letras minúsculas, números e hífen).

Claude Code and Codex are read automatically. To show another AI, write a JSON file
to `~/.tokentide/provedores/<id>.json` (`<id>`: lowercase letters, digits, hyphens).

```json
{
  "name": "Minha IA",
  "windows": {
    "5h": { "used_percent": 40, "resets_at": 1798000000 },
    "week": { "used_percent": 12, "resets_at": 1798400000 }
  },
  "updated_at": 1797990000
}
```

| Campo / Field | |
|---|---|
| `name` | Nome exibido / display name |
| `windows` | `5h` e/ou `week` / one or both |
| `used_percent` | 0–100 |
| `resets_at` | Unix time (segundos / seconds) |
| `updated_at` | Opcional; padrão: data do arquivo / optional, defaults to the file date |

Ela aparece no painel, no terminal, nos menus, nos avisos e no "Use agora". Passar o
bastão, fila e "Para onde foi" continuam só no Claude Code e no Codex.

It shows up in the dashboard, terminal, menus, alerts and "Use now". Handoff, queue
and usage-by-project remain Claude Code and Codex only.

Quem coleta os números é o seu script: o Tokentide só lê o arquivo. Nunca grave
chaves ou senhas nele. / Your script collects the numbers; Tokentide only reads the
file. Never put keys or passwords in it.
