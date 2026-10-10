$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx'
$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)
$slide = $pres.Slides.Item(6)
$outPath = 'C:\md_salman\INVEST_IQ\slide_previews\slide_06.png'
$slide.Export($outPath, 'PNG', 1920, 1080)
$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Write-Host "Exported final slide_06.png successfully!"
