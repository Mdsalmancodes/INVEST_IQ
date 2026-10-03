$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open('C:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx', [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
Write-Output ("Opened presentation. Slide count: " + $pres.Slides.Count)

# Check AddMediaObject2 on Slide 1
$slide1 = $pres.Slides.Item(1)
$videoPath = "C:\md_salman\INVEST_IQ\apps\web\public\invest_iq.mp4"
if (Test-Path $videoPath) {
    Write-Output "Video exists at: $videoPath"
}
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
