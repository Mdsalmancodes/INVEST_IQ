$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\scratch\test_slide12.pptx'
$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)
$slide12 = $pres.Slides.Item(12)
$slide12.Export('C:\md_salman\INVEST_IQ\scratch\test_slide12.png', 'PNG', 1920, 1080)
$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Write-Host "Exported test_slide12.png successfully!"
