$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx'
$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)

$slide7 = $pres.Slides.Item(7)
$slide7.Export('C:\md_salman\INVEST_IQ\slide_previews\slide_07.png', 'PNG', 1920, 1080)
Write-Host "Exported final slide_07.png successfully!"

$slide8 = $pres.Slides.Item(8)
$slide8.Export('C:\md_salman\INVEST_IQ\slide_previews\slide_08.png', 'PNG', 1920, 1080)
Write-Host "Exported final slide_08.png successfully!"

$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Write-Host "All slides exported successfully!"
