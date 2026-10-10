Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500

python c:\md_salman\INVEST_IQ\scratch\apply_slide14.py

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open('c:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx', [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
$slide14 = $pres.Slides.Item(14)
$outPath = 'c:\md_salman\INVEST_IQ\slide_previews\slide_14.png'
$slide14.Export($outPath, 'PNG', 1920, 1080)
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Write-Host "Exported Slide 14 preview to $outPath successfully."
