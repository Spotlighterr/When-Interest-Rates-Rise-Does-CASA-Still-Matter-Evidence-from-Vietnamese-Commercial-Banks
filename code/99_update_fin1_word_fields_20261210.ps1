$ErrorActionPreference='Stop'
$ProjectRoot=(Resolve-Path "$PSScriptRoot\..").Path
$DocPath=Join-Path $ProjectRoot 'outputs\drafts\2026-12-07\Group2_Phase2_v31.docx'
$Preview=Join-Path $ProjectRoot 'outputs\latex\2026-12-10_fin1_v1\Word_companion_preview.pdf'
if(Test-Path -LiteralPath $Preview){throw 'Preserve prior preview'}
if(Get-Process WINWORD -ErrorAction SilentlyContinue){throw 'Preserve the existing Word session'}
$App=$null;$Doc=$null
try {
  $App=New-Object -ComObject Word.Application
  $App.Visible=$false;$App.DisplayAlerts=0;$App.AutomationSecurity=3
  $Doc=$App.Documents.Open($DocPath,$false,$false,$false)
  foreach($tocName in @('TOC 1','TOC 2')) {
    try {
      $style=$Doc.Styles.Item($tocName)
      $style.Font.Name='Times New Roman';$style.Font.Size=12;$style.Font.Color=0
      $style.Font.Bold=($tocName -eq 'TOC 1')
      $style.ParagraphFormat.LineSpacingRule=0
      $style.ParagraphFormat.SpaceBefore=0;$style.ParagraphFormat.SpaceAfter=2
    } catch { Write-Output "TOC style unavailable: $tocName" }
  }
  [void]$Doc.Fields.Update()
  $Doc.Repaginate()
  foreach($toc in $Doc.TablesOfContents){$toc.Update()}
  $Doc.Repaginate()
  $Doc.Save()
  $Doc.ExportAsFixedFormat($Preview,17)
  $result=[ordered]@{document=$DocPath;preview=$Preview;word_version=$App.Version;toc_count=$Doc.TablesOfContents.Count;pages=$Doc.ComputeStatistics(2);exported_at_utc=[DateTime]::UtcNow.ToString('o');document_sha256=(Get-FileHash -LiteralPath $DocPath -Algorithm SHA256).Hash}
  $result | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $ProjectRoot 'outputs\latex\2026-12-10_fin1_v1\word_export_record.json') -Encoding utf8
  $result | ConvertTo-Json
} finally {
  if($null -ne $Doc){$Doc.Close(0);[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($Doc)}
  if($null -ne $App){$App.Quit();[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($App)}
}
