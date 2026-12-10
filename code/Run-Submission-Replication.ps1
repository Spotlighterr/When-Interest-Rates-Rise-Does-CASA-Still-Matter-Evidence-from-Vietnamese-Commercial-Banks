param([string]$RscriptPath = '')
$ErrorActionPreference = 'Stop'
$taskRoot = $PSScriptRoot
if (-not (Test-Path -LiteralPath (Join-Path $taskRoot 'data\analysis_input.csv'))) {
    $taskRoot = Split-Path -Parent $PSScriptRoot
}
if (-not $RscriptPath) {
    $taskCommand = Get-Command Rscript.exe -ErrorAction SilentlyContinue
    if ($taskCommand) { $RscriptPath = $taskCommand.Source }
}
if (-not $RscriptPath) {
    $taskInstall = Get-ItemProperty -LiteralPath 'HKCU:\Software\R-core\R' -ErrorAction SilentlyContinue
    if ($taskInstall) { $RscriptPath = Join-Path $taskInstall.InstallPath 'bin\Rscript.exe' }
}
if (-not $RscriptPath -or -not (Test-Path -LiteralPath $RscriptPath)) {
    throw 'Rscript unavailable. Pass -RscriptPath with the installed Rscript.exe path.'
}
Push-Location -LiteralPath $taskRoot
try {
    & $RscriptPath 'code/00_check_environment.R'
    if ($LASTEXITCODE -ne 0) { throw 'R dependency check failed; see its package-install instructions.' }
    & $RscriptPath 'code/08_submission_analysis.R' 'data/analysis_input.csv' '9999'
    if ($LASTEXITCODE -ne 0) { throw 'Analysis failed; preserve the output and inspect the R error.' }
} finally { Pop-Location }
