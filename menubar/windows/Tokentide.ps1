# Tokentide na bandeja do Windows. Lê o mesmo servidor local do painel.
param([switch]$Print)
$ErrorActionPreference = 'Stop'
$painel = 'http://127.0.0.1:8765'
$prefs = Join-Path $HOME '.tokentide\bandeja.txt'

function Buscar($caminho, $menu) {
    $web = New-Object System.Net.WebClient
    $web.Encoding = [System.Text.Encoding]::UTF8
    if ($menu) { $web.Headers.Add('X-Tokentide-Menu', '1') }
    try { $web.DownloadString($painel + $caminho) | ConvertFrom-Json } finally { $web.Dispose() }
}
function Tr($pt, $en) { if ($script:dados -and $script:dados.idioma -eq 'en') { $en } else { $pt } }
function Livre($j) { if ($j.renovada) { 100 } else { [Math]::Max(0, 100 - [int][Math]::Round($j.usado)) } }
function Duracao($segundos) {
    $t = [TimeSpan]::FromSeconds([Math]::Max(0, $segundos))
    if ($t.Days) { '{0}d {1}h' -f $t.Days, $t.Hours } elseif ($t.Hours) { '{0}h {1}min' -f $t.Hours, $t.Minutes } else { '{0}min' -f $t.Minutes }
}
function Janelas($conta) { @($conta.janelas.PSObject.Properties) }
function Menor($conta) { (Janelas $conta | ForEach-Object { Livre $_.Value } | Measure-Object -Minimum).Minimum }
function Linhas($conta) {
    if (-not (Janelas $conta)) { if ($conta.linhas) { return $conta.linhas }; return Tr 'sem dados ainda' 'no data yet' }
    $agora = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
    foreach ($nome in '5h', 'semana') {
        $j = $conta.janelas.$nome
        if (-not $j) { continue }
        $quando = if ($j.renovada) { Tr 'renovada' 'reset' } else { (Tr 'renova em ' 'resets in ') + (Duracao ($j.renova - $agora)) }
        if ($j.acaba) { $quando += ' - ' + (Tr 'acaba em ' 'runs out in ') + (Duracao ($j.acaba - $agora)) }
        $rotulo = if ($nome -eq '5h') { Tr '5 horas' '5 hours' } else { Tr 'Semana' 'Week' }
        '{0}: {1}% {2} - {3}' -f $rotulo, (Livre $j), (Tr 'livre' 'free'), $quando
    }
}

if ($Print) {  # para conferir sem a interface
    $script:dados = Buscar '/api'
    foreach ($c in $dados.contas) { $c.nome; Linhas $c | ForEach-Object { "  $_" } }
    return
}

Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$unico = $false
$trava = New-Object System.Threading.Mutex($true, 'TokentideBandeja', [ref]$unico)
if (-not $unico) { return }  # já está aberto

function Estilo { if (Test-Path $prefs) { (Get-Content $prefs -Raw).Trim() } else { 'numero' } }

# Ícone desenhado na hora: o logo, ou a menor folga em número sobre o violeta.
function Icone($numero) {
    $img = New-Object System.Drawing.Bitmap 32, 32
    $g = [System.Drawing.Graphics]::FromImage($img)
    $g.SmoothingMode = 'AntiAlias'; $g.TextRenderingHint = 'AntiAliasGridFit'
    $g.FillEllipse((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(109, 50, 217))), 0, 0, 31, 31)
    if ($null -eq $numero) {
        $g.FillPie((New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(201, 168, 255))), 5, 5, 21, 21, 0, 180)
        $g.DrawEllipse((New-Object System.Drawing.Pen ([System.Drawing.Color]::White), 2), 5, 5, 21, 21)
    } else {
        $tamanho = if ($numero -ge 100) { 12 } else { 17 }
        $fonte = New-Object System.Drawing.Font 'Segoe UI', $tamanho, ([System.Drawing.FontStyle]::Bold), ([System.Drawing.GraphicsUnit]::Pixel)
        $formato = New-Object System.Drawing.StringFormat
        $formato.Alignment = 'Center'; $formato.LineAlignment = 'Center'
        $g.DrawString("$numero", $fonte, [System.Drawing.Brushes]::White, (New-Object System.Drawing.RectangleF 0, 0, 32, 32), $formato)
    }
    $g.Dispose()
    $cabo = $img.GetHicon(); $img.Dispose()
    $cabo
}

Add-Type -Namespace Tokentide -Name Nativo -MemberDefinition '[DllImport("user32.dll")] public static extern bool DestroyIcon(IntPtr h);'
$bandeja = New-Object System.Windows.Forms.NotifyIcon
$menu = New-Object System.Windows.Forms.ContextMenuStrip
$bandeja.ContextMenuStrip = $menu
$script:cabo = [IntPtr]::Zero

function Item($lista, $texto, $acao) {
    $i = $lista.Add($texto)
    if (-not $acao) { $acao = { Start-Process $painel } }
    $i.add_Click($acao)
    $i
}

function Atualizar {
    try { $script:dados = Buscar '/api' } catch { $script:dados = $null }
    $com = @(if ($dados) { $dados.contas | Where-Object { Janelas $_ } })
    $numero = if ((Estilo) -eq 'numero' -and $com) { ($com | ForEach-Object { Menor $_ } | Measure-Object -Minimum).Minimum } else { $null }
    $novo = Icone $numero
    $bandeja.Icon = [System.Drawing.Icon]::FromHandle($novo)
    if ($script:cabo -ne [IntPtr]::Zero) { [void][Tokentide.Nativo]::DestroyIcon($script:cabo) }
    $script:cabo = $novo
    $dica = 'Tokentide ' + (($com | ForEach-Object { '{0} {1}%' -f $(if ($_.externa) { $_.nome } else { $_.id -replace '^claude-', '' -replace '^codex$', 'GPT' }), (Menor $_) }) -join ' - ')
    $bandeja.Text = $dica.Substring(0, [Math]::Min(63, $dica.Length))  # limite do Windows
    Montar
}

function Montar {
    $menu.Items.Clear()
    if ($dados) {
        [void](Item $menu.Items $dados.sugestao)
        foreach ($c in $dados.contas) {
            [void]$menu.Items.Add('-')
            $estrela = if ($c.id -eq $dados.melhor) { '  *' } else { '' }
            $titulo = Item $menu.Items ($c.nome + $estrela)
            $titulo.Font = New-Object System.Drawing.Font $menu.Font, ([System.Drawing.FontStyle]::Bold)
            Linhas $c | ForEach-Object { [void](Item $menu.Items "    $_") }
        }
    } else {
        [void](Item $menu.Items 'O serviço do Tokentide não está respondendo / service not responding')
    }
    [void]$menu.Items.Add('-')
    $aparencia = Item $menu.Items (Tr 'Aparência do ícone' 'Icon appearance') { }
    foreach ($op in @(@('numero', (Tr 'Menor número' 'Lowest number')), @('logo', (Tr 'Só o logo' 'Logo only')))) {
        $i = $aparencia.DropDownItems.Add($op[1])
        $i.Tag = $op[0]; $i.Checked = (Estilo) -eq $op[0]
        $i.add_Click({ param($quem) New-Item -ItemType Directory -Force (Split-Path $prefs) | Out-Null; Set-Content $prefs $quem.Tag; Atualizar })
    }
    [void](Item $menu.Items (Tr 'Abrir painel' 'Open dashboard'))
    [void](Item $menu.Items (Tr 'Sair' 'Quit') { $bandeja.Visible = $false; [System.Windows.Forms.Application]::Exit() })
}

$bandeja.add_DoubleClick({ Start-Process $painel })
$bandeja.add_BalloonTipClicked({ Start-Process $painel })
$lento = New-Object System.Windows.Forms.Timer
$lento.Interval = 30000; $lento.add_Tick({ Atualizar }); $lento.Start()
$rapido = New-Object System.Windows.Forms.Timer
$rapido.Interval = 3000
$rapido.add_Tick({
    try { foreach ($a in (Buscar '/api/menu' $true).avisos) { $bandeja.ShowBalloonTip(10000, $a.titulo, $a.texto, 'Info') } } catch { }
})
$rapido.Start()
Atualizar
$bandeja.Visible = $true
[System.Windows.Forms.Application]::Run()
$bandeja.Dispose()
