<#
.SYNOPSIS
Coleta, confere e envia os textos dos repositórios de legislação a partir deste computador.

.DESCRIPTION
Um repositório só é enviado quando todas as normas dele passam na conferência. Se alguma falhar,
os textos voltam ao que eram e o motivo fica em registros\.

.EXAMPLE
.\atualizar.ps1 br-leis-estaduais-municipais
#>
param(
    [Parameter(Mandatory)] [string] $Raiz,
    [Parameter(ValueFromRemainingArguments)] [string[]] $Repositorios,
    [switch] $SemEnviar
)

$env:PYTHONUTF8 = '1'
$Coletor = Join-Path $Raiz 'ferramentas\.venv\Scripts\br-legislacao.exe'
$Gerados = 'textos', 'llms.txt', 'relatorio-coleta.json'

function Invoke-Registrado([string] $Registro, [string] $Comando) {
    # O cmd evita que o PowerShell 5 trate como erro o que o git escreve na saída de diagnóstico.
    # As aspas externas e o /s preservam as aspas dos caminhos com espaço.
    cmd /s /c "`"$Comando >> `"$Registro`" 2>&1`""
    return $LASTEXITCODE -eq 0
}

function Update-Repositorio([string] $Nome) {
    $pasta = Join-Path $Raiz "repositorios\$Nome"
    $entrada = Join-Path $Raiz "entrada\$Nome"
    $registro = Join-Path $Raiz ("registros\{0}-{1:yyyy-MM-dd-HHmm}.log" -f $Nome, (Get-Date))
    $git = "git -C `"$pasta`""

    if (-not (Invoke-Registrado $registro "$git pull --ff-only")) {
        return "não atualizado: o git pull falhou; veja $registro"
    }
    $coleta = "`"$Coletor`" coletar --raiz `"$pasta`" --entrada `"$entrada`" --exigir-todas"
    if (-not (Invoke-Registrado $registro $coleta)) {
        # Só os arquivos gerados voltam atrás; uma ficha editada em catalogo\ é preservada.
        $null = Invoke-Registrado $registro "$git restore $Gerados"
        $null = Invoke-Registrado $registro "$git clean -fdq textos"
        return "não enviado: alguma norma falhou; veja $registro"
    }
    if ($SemEnviar) { return 'coletado e conferido; envio dispensado' }
    $null = Invoke-Registrado $registro "$git add -A"
    if (Invoke-Registrado $registro "$git diff --cached --quiet") { return 'sem mudança' }
    $enviou = (Invoke-Registrado $registro "$git commit -m `"Atualiza textos coletados no computador`"") -and
        (Invoke-Registrado $registro "$git push origin HEAD:main")
    if ($enviou) { return 'enviado' }
    return "não enviado: o git recusou; veja $registro"
}

$registroDoNucleo = Join-Path $Raiz 'registros\br-legislacao-nucleo.log'
$nucleo = Join-Path $Raiz 'repositorios\br-legislacao-nucleo'
if (-not (Invoke-Registrado $registroDoNucleo "git -C `"$nucleo`" pull --ff-only")) {
    Write-Host "Aviso: o conversor não foi atualizado; veja $registroDoNucleo"
}

if (-not $Repositorios) {
    # Sem catálogo não há o que coletar: fica de fora o núcleo.
    $Repositorios = Get-ChildItem (Join-Path $Raiz 'repositorios') -Directory |
        Where-Object { Test-Path (Join-Path $_.FullName 'catalogo') } |
        ForEach-Object Name
}
$falhou = $false
foreach ($nome in $Repositorios) {
    Write-Host "${nome}: coletando..."
    $resultado = Update-Repositorio $nome
    if ($resultado -like 'não*') { $falhou = $true }
    Write-Host "${nome}: $resultado"
}
exit [int] $falhou
