param([Parameter(Mandatory=$true)][string]$PptxPath,[Parameter(Mandatory=$true)][string]$OutputDirectory,[switch]$TemplatePreview,[int[]]$SlidesToRender=@(),[switch]$UseExistingApplication)
$ErrorActionPreference='Stop'
$taskInput=(Resolve-Path -LiteralPath $PptxPath).Path
$taskOutput=[IO.Path]::GetFullPath($OutputDirectory)
if(Test-Path -LiteralPath $taskOutput){throw 'Preserve earlier render output; choose a new directory'}
$taskExisting=[bool](Get-Process POWERPNT -ErrorAction SilentlyContinue)
if($taskExisting -and -not $UseExistingApplication){throw 'An existing PowerPoint session is active; preserve it'}
[void](New-Item -ItemType Directory -Path $taskOutput)
$taskHash=(Get-FileHash -LiteralPath $taskInput -Algorithm SHA256).Hash
$taskApp=$null;$taskDeck=$null
try {
  $taskApp=if($taskExisting){[Runtime.InteropServices.Marshal]::GetActiveObject('PowerPoint.Application')}else{New-Object -ComObject PowerPoint.Application}
  $taskDeck=$taskApp.Presentations.Open($taskInput,-1,0,0)
  $taskSlideNumbers=if($SlidesToRender.Count){$SlidesToRender}elseif($TemplatePreview){@(1,2,6)}else{@(1..$taskDeck.Slides.Count)}
  foreach($taskIndex in $taskSlideNumbers){
    $taskImage=Join-Path $taskOutput ('slide_{0:D2}.png' -f $taskIndex)
    $taskDeck.Slides.Item($taskIndex).Export($taskImage,'PNG',1600,900)
  }
  if(-not $TemplatePreview){
    $taskDeck.SaveAs((Join-Path $taskOutput 'presentation.pdf'),32)
    $taskOverflow=@()
    foreach($taskSlide in $taskDeck.Slides){
      foreach($taskShape in $taskSlide.Shapes){
        if($taskShape.Name -like 'CASA_*' -and $taskShape.HasTextFrame -eq -1 -and $taskShape.TextFrame.HasText -eq -1){
          $taskHeight=$taskShape.TextFrame2.TextRange.BoundHeight
          $taskWidth=$taskShape.TextFrame2.TextRange.BoundWidth
          if($taskHeight -gt ($taskShape.Height+1) -or $taskWidth -gt ($taskShape.Width+1)){
            $taskOverflow += [ordered]@{slide=$taskSlide.SlideIndex;text=$taskShape.TextFrame.TextRange.Text;height=$taskShape.Height;bound_height=$taskHeight;width=$taskShape.Width;bound_width=$taskWidth}
          }
        }
      }
    }
    ConvertTo-Json -InputObject @($taskOverflow) -Depth 4 | Set-Content -LiteralPath (Join-Path $taskOutput 'text_overflow_check.json') -Encoding utf8
  }
  $taskResult=[ordered]@{input=$taskInput;input_sha256=$taskHash;rendered_slides=$taskSlideNumbers;slides=$taskDeck.Slides.Count;powerpoint_version=$taskApp.Version;opened_read_only=$true;source_unchanged=($taskHash -eq (Get-FileHash -LiteralPath $taskInput -Algorithm SHA256).Hash);exported_at_utc=[DateTime]::UtcNow.ToString('o')}
  $taskResult | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $taskOutput 'export_record.json') -Encoding utf8
  $taskResult | ConvertTo-Json
} finally {
  if($null -ne $taskDeck){$taskDeck.Close();[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($taskDeck)}
  if($null -ne $taskApp){if(-not $taskExisting){$taskApp.Quit()};[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($taskApp)}
}
