Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500

python c:\md_salman\INVEST_IQ\scratch\apply_slide15_final.py

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open('c:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx', [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
$slide15 = $pres.Slides.Item(15)
$outPath = 'c:\md_salman\INVEST_IQ\slide_previews\slide_15_final.png'
$slide15.Export($outPath, 'PNG', 1920, 1080)
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Write-Host "Exported Slide 15 final preview to $outPath successfully."
