$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\scratch\test_slide9.pptx'
$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)
$slide9 = $pres.Slides.Item(9)
$slide9.Export('C:\md_salman\INVEST_IQ\scratch\test_slide9.png', 'PNG', 1920, 1080)
$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Write-Host "Exported test_slide9.png successfully!"
