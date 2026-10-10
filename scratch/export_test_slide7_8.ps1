$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\scratch\test_slide7_8.pptx'
$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)

$slide7 = $pres.Slides.Item(7)
$slide7.Export('C:\md_salman\INVEST_IQ\scratch\test_slide7.png', 'PNG', 1920, 1080)
Write-Host "Exported test_slide7.png"

$slide8 = $pres.Slides.Item(8)
$slide8.Export('C:\md_salman\INVEST_IQ\scratch\test_slide8.png', 'PNG', 1920, 1080)
Write-Host "Exported test_slide8.png"

$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Write-Host "All test slides exported successfully!"
