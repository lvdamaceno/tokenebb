#!/usr/bin/env node
// O Tokentide é escrito em Python: este arquivo só acha o Python e repassa o comando.
const { spawnSync } = require('child_process');
const path = require('path');

const programa = path.join(__dirname, '..', 'tokentide.py');
const candidatos = process.platform === 'win32'
  ? [['py', ['-3']], ['python', []]]
  : [['python3', []], ['python', []]];

for (const [nome, extra] of candidatos) {
  const teste = spawnSync(nome, [...extra, '-c', 'import sys; sys.exit(sys.version_info < (3, 9))']);
  if (teste.status === 0) {
    const r = spawnSync(nome, [...extra, programa, ...process.argv.slice(2)], { stdio: 'inherit' });
    process.exit(r.status === null ? 1 : r.status);
  }
}
console.error('Tokentide needs Python 3.9+ / precisa do Python 3.9+: https://www.python.org/downloads/');
process.exit(1);
