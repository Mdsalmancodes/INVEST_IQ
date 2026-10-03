$src = "C:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx"
$dst = "C:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation_With_Video.pptx"
Copy-Item $src $dst -Force

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open($dst, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)

$videoPath = "C:\md_salman\INVEST_IQ\apps\web\public\invest_iq.mp4"
$card1Video = "C:\md_salman\INVEST_IQ\apps\web\public\card1.mp4"

if (Test-Path $videoPath) {
    # Slide 1 (Cover Page): Embed ambient motion video in background
    $slide1 = $pres.Slides.Item(1)
    # AddMediaObject2(FileName, LinkToFile, SaveWithDocument, Left, Top, Width, Height)
    # Left=0, Top=0, Width=960 (13.33 inches = 960 pt), Height=540 (7.5 inches = 540 pt)
    $media1 = $slide1.Shapes.AddMediaObject2($videoPath, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoTrue, 0, 0, 960, 540)
    # Send to back so it sits behind cards and logos
    $media1.ZOrder([Microsoft.Office.Core.MsoZOrderCmd]::msoSendToBack)
    # Configure media player settings: Loop and play automatically
    try {
        $media1.AnimationSettings.PlaySettings.PlayOnEntry = [Microsoft.Office.Core.MsoTriState]::msoTrue
        $media1.AnimationSettings.PlaySettings.LoopUntilStopped = [Microsoft.Office.Core.MsoTriState]::msoTrue
        $media1.AnimationSettings.PlaySettings.HideWhileNotPlaying = [Microsoft.Office.Core.MsoTriState]::msoFalse
    } catch {
        Write-Output "Animation settings adjusted via default."
    }
    Write-Output "Added ambient video to Slide 1."
}

if (Test-Path $card1Video) {
    # Slide 3 (Project Abstract): Add card1 video preview in right column
    $slide3 = $pres.Slides.Item(3)
    # 7.7 inches = 554.4 pt, 1.6 inches = 115.2 pt, 4.833 inches = 348 pt, 5.08 inches = 365.76 pt
    $media3 = $slide3.Shapes.AddMediaObject2($card1Video, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoTrue, 565, 125, 330, 250)
    try {
        $media3.AnimationSettings.PlaySettings.PlayOnEntry = [Microsoft.Office.Core.MsoTriState]::msoTrue
        $media3.AnimationSettings.PlaySettings.LoopUntilStopped = [Microsoft.Office.Core.MsoTriState]::msoTrue
    } catch {
        Write-Output "Animation settings adjusted via default."
    }
    Write-Output "Added motion card video to Slide 3."
}

$pres.Save()
$pres.Close()
$ppt.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($ppt) | Out-Null
Write-Output "Video edition presentation successfully created!"
