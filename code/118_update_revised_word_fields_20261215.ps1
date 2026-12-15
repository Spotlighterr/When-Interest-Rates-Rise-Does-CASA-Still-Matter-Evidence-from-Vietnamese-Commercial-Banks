param([Parameter(Mandatory=$true)][string]$DocumentPath,[Parameter(Mandatory=$true)][string]$PreviewPath)
$ErrorActionPreference='Stop'
$taskPath=(Resolve-Path -LiteralPath $DocumentPath).Path
$taskPreview=[IO.Path]::GetFullPath($PreviewPath)
if(Test-Path -LiteralPath $taskPreview){throw 'Preserve existing preview'}
$taskExisting=[bool](Get-Process WINWORD -ErrorAction SilentlyContinue)
$taskApp=$null;$taskDoc=$null
try {
  $taskApp=if($taskExisting){[Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')}else{New-Object -ComObject Word.Application}
  if(-not $taskExisting){$taskApp.Visible=$false;$taskApp.DisplayAlerts=0;$taskApp.AutomationSecurity=3}
  $taskDoc=$taskApp.Documents.Open($taskPath,$false,$false,$false)
  $taskDoc.Fields.Update() | Out-Null
  $taskDoc.Repaginate()
  foreach($taskToc in $taskDoc.TablesOfContents){$taskToc.Update()}
  $taskDoc.Repaginate();$taskDoc.Save();$taskDoc.ExportAsFixedFormat($taskPreview,17)
  $taskRecord=[ordered]@{word_version=$taskApp.Version;pages=$taskDoc.ComputeStatistics(2);toc_count=$taskDoc.TablesOfContents.Count;updated_at_utc=[DateTime]::UtcNow.ToString('o')}
  $taskDoc.Close(0);[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($taskDoc);$taskDoc=$null
  $taskRecord.document_sha256=(Get-FileHash -LiteralPath $taskPath -Algorithm SHA256).Hash
  $taskRecord | ConvertTo-Json | Set-Content -LiteralPath (Join-Path (Split-Path $taskPreview) 'word_update_check.json') -Encoding utf8
  $taskRecord | ConvertTo-Json
} finally {
  if($null -ne $taskDoc){$taskDoc.Close(0);[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($taskDoc)}
  if($null -ne $taskApp){if(-not $taskExisting){$taskApp.Quit()};[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($taskApp)}
}
