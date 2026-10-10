$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx'
$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)
$slide10 = $pres.Slides.Item(10)
$slide10.Export('C:\md_salman\INVEST_IQ\scratch\slide10_orig.png', 'PNG', 1920, 1080)
$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Write-Host "Exported slide10_orig.png successfully!"
