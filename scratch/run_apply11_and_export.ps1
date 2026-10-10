Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 500

Write-Host "Running apply_slide11_final.py..."
python scratch/apply_slide11_final.py
if ($LASTEXITCODE -ne 0) {
    Write-Error "Python script failed with exit code $LASTEXITCODE"
    exit $LASTEXITCODE
}

Write-Host "Exporting Slide 11 preview..."
$pptApp = New-Object -ComObject PowerPoint.Application
$pptFile = 'C:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx'
$pres = $pptApp.Presentations.Open($pptFile, 1, 0, 0)
$slide11 = $pres.Slides.Item(11)
$slide11.Export('C:\md_salman\INVEST_IQ\slide_previews\slide_11.png', 'PNG', 1920, 1080)
$pres.Close()
$pptApp.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pres) | Out-Null
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
Stop-Process -Name 'POWERPNT' -Force -ErrorAction SilentlyContinue

Write-Host "Export completed: slide_previews\slide_11.png"
