$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx'
$outputDir = 'C:\md_salman\INVEST_IQ\slide_previews'

if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir | Out-Null
}

$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)
# Export each slide
$slideIndex = 1
foreach ($slide in $pres.Slides) {
    $slideName = "slide_{0:D2}.png" -f $slideIndex
    $slidePath = Join-Path $outputDir $slideName
    $slide.Export($slidePath, "PNG", 1920, 1080)
    Write-Host "Exported $slideName"
    $slideIndex++
}

$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Write-Host "All slides exported successfully!"
