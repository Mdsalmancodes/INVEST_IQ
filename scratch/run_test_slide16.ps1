Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500

python c:\md_salman\INVEST_IQ\scratch\test_slide16.py

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open('c:\md_salman\INVEST_IQ\scratch\test_slide16.pptx', [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
$slide16 = $pres.Slides.Item(16)
$outPath = 'c:\md_salman\INVEST_IQ\slide_previews\test_slide16.png'
$slide16.Export($outPath, 'PNG', 1920, 1080)
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Write-Host "Exported Slide 16 preview to $outPath successfully."
