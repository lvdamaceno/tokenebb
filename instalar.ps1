# Instalador do Tokentide para Windows. No PowerShell:
#   irm https://raw.githubusercontent.com/lvdamaceno/tokentide/main/instalar.ps1 | iex
# So caracteres ASCII: o PowerShell 5.1 le arquivos sem BOM como ANSI.
& {
    $ErrorActionPreference = 'Stop'
    $pt = (Get-UICulture).Name -like 'pt*'
    function Dizer($p, $e) { if ($pt) { Write-Host $p } else { Write-Host $e } }

    function Achar-Python {
        foreach ($nome in 'py', 'python', 'python3') {
            $cmd = Get-Command $nome -ErrorAction SilentlyContinue
            if (-not $cmd) { continue }
            try {
                $exe = & $cmd.Source -c "import sys; print(sys.executable if sys.version_info >= (3, 9) else '')" 2>$null
                if ($exe -and (Test-Path $exe)) { return $exe }
            } catch { }  # o atalho da Microsoft Store responde sem ser um Python
        }
        Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue |
            Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
    }

    $python = Achar-Python
    if (-not $python) {
        Dizer 'O Tokentide precisa do Python, que nao esta instalado.' 'Tokentide needs Python, which is not installed.'
        $ok = ''
        if (Get-Command winget -ErrorAction SilentlyContinue) {
            $ok = Read-Host $(if ($pt) { 'Instalar o Python agora? (s/N)' } else { 'Install Python now? (y/N)' })
        }
        if ($ok -notmatch '^[sSyY]') {
            Dizer 'Instale em https://www.python.org/downloads/ e cole o comando de novo.' 'Install it from https://www.python.org/downloads/ and paste the command again.'
            return
        }
        winget install -e --id Python.Python.3.13 --scope user
        $python = Achar-Python
        if (-not $python) {
            Dizer 'Feche o PowerShell, abra de novo e cole o comando.' 'Close PowerShell, open it again and paste the command.'
            return
        }
    }

    $origem = if ($env:TOKENTIDE_ORIGEM) { $env:TOKENTIDE_ORIGEM } else { 'https://github.com/lvdamaceno/tokentide/archive/refs/heads/main.zip' }
    $destino = Join-Path $env:USERPROFILE '.tokentide\fonte'
    $temp = Join-Path $env:TEMP ('tokentide-' + [guid]::NewGuid())
    New-Item -ItemType Directory -Path $temp | Out-Null
    Dizer 'Baixando o Tokentide...' 'Downloading Tokentide...'
    if (Test-Path $origem) { Copy-Item $origem "$temp\t.zip" }
    else {
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest $origem -OutFile "$temp\t.zip" -UseBasicParsing
    }
    Expand-Archive "$temp\t.zip" "$temp\x"
    if (Test-Path $destino) { Remove-Item $destino -Recurse -Force }
    New-Item -ItemType Directory -Path (Split-Path $destino) -Force | Out-Null
    Move-Item (Get-ChildItem "$temp\x" -Directory | Select-Object -First 1).FullName $destino
    Remove-Item $temp -Recurse -Force

    if ($env:TOKENTIDE_SO_BAIXAR) { return }
    & $python "$destino\instalar.py"
    if ($LASTEXITCODE) { Dizer 'A instalacao falhou.' 'The install failed.'; return }
    if (-not $env:CI) { Start-Process 'http://127.0.0.1:8765' }
    Dizer 'Pronto! Painel em http://127.0.0.1:8765' 'Done! Dashboard at http://127.0.0.1:8765'
    Dizer "Para remover: python `"$destino\instalar.py`" --remover" "To uninstall: python `"$destino\instalar.py`" --remover"
}
