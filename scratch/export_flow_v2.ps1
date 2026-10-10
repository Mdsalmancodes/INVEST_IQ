$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\scratch\test_slide10_flow_v2.pptx'
$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)
$slide10 = $pres.Slides.Item(10)
$slide10.Export('C:\md_salman\INVEST_IQ\scratch\test_slide10_flow_v2.png', 'PNG', 1920, 1080)
$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Write-Host "Exported test_slide10_flow_v2.png successfully!"
