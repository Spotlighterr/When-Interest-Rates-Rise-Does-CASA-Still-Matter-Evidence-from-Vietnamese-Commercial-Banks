param([Parameter(Mandatory=$true)][string]$DocxPath)
$ErrorActionPreference = 'Stop'
$ProjectRoot = (Resolve-Path "$PSScriptRoot\..").Path
$InputFile = (Resolve-Path -LiteralPath $DocxPath).Path
$DraftRoot = [IO.Path]::GetFullPath((Join-Path $ProjectRoot 'outputs\drafts')) + [IO.Path]::DirectorySeparatorChar
if (-not $InputFile.StartsWith($DraftRoot,[StringComparison]::OrdinalIgnoreCase)) { throw 'Only project draft outputs are accepted.' }
if (Get-Process WINWORD -ErrorAction SilentlyContinue) { throw 'An existing Word process is active; preserve the user session and skip automation.' }
$PdfFile = [IO.Path]::ChangeExtension($InputFile,'.pdf')
if (Test-Path -LiteralPath $PdfFile) { throw 'Preserve existing PDF; use a new draft version.' }
$InputHash = (Get-FileHash -LiteralPath $InputFile -Algorithm SHA256).Hash
$WordApp = $null
$WordDocument = $null
try {
    $WordApp = New-Object -ComObject Word.Application
    $WordApp.Visible = $false
    $WordApp.DisplayAlerts = 0
    $WordApp.AutomationSecurity = 3
    $WordDocument = $WordApp.Documents.Open($InputFile,$false,$true,$false)
    $WordDocument.ExportAsFixedFormat($PdfFile,17)
    $WordDocument.Close(0)
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($WordDocument)
    $WordDocument = $null
    $WordVersion = $WordApp.Version
    if ($InputHash -ne (Get-FileHash -LiteralPath $InputFile -Algorithm SHA256).Hash) { throw 'Read-only source bytes changed.' }
    $Result = [ordered]@{input=$InputFile; input_sha256=$InputHash; output=$PdfFile;
        output_sha256=(Get-FileHash -LiteralPath $PdfFile -Algorithm SHA256).Hash;
        word_version=$WordVersion; exported_at_utc=[DateTime]::UtcNow.ToString('o');
        source_opened_read_only=$true; source_bytes_unchanged=$true; visual_inspection_completed=$false}
    $Result | ConvertTo-Json | Set-Content -LiteralPath ([IO.Path]::ChangeExtension($InputFile,'.pdf_export.json')) -Encoding utf8
    $Result | ConvertTo-Json
} finally {
    if ($null -ne $WordDocument) { $WordDocument.Close(0); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($WordDocument) }
    if ($null -ne $WordApp) { $WordApp.Quit(); [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($WordApp) }
}
