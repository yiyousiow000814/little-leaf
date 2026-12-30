# Resize full-frame screenshots for the PR. Do not crop or recolour the pictures.
param(
    [Parameter(Mandatory=$true)][string]$OutputRoot,
    [Parameter(Mandatory=$true)][string]$Evidence,
    [ValidateSet("Both","Nvidia","Intel")][string]$Gpu="Both"
)
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$jpeg = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq "image/jpeg" }
$settings = New-Object System.Drawing.Imaging.EncoderParameters(1)
$settings.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter([System.Drawing.Imaging.Encoder]::Quality,[long]89)
$destination = [System.IO.Path]::GetFullPath($Evidence)
New-Item -ItemType Directory -Force -Path $destination | Out-Null
$intel = @("17655-street","17452-street","17652-across","17449-across","17652-front","17450-goods","17449-counter","17451-up")
foreach ($pass in @("Nvidia/medium/views","Nvidia/medium/audit","Nvidia/medium/frames","Intel/low/views","Intel/low/frames","Intel/low/warm")) {
    $folder=Join-Path $OutputRoot $pass
    $prefix=($pass -split '/')[0]
    $kind=($pass -split '/')[2]
    if ($Gpu -ne "Both" -and $Gpu -ne $prefix) {continue}
    if (!(Test-Path -LiteralPath "$folder/samples.json")) { throw "$folder not finished" }
    Copy-Item -LiteralPath "$folder/samples.json" -Destination "$destination/$prefix-$kind.json"
    if ($kind -in @("frames","warm")) {
        if ($kind -eq "warm") { $prefix += "-warm" }
        foreach ($file in @("summary.csv","frames.csv","meshes.csv")) {
            Copy-Item -LiteralPath "$folder/$file" -Destination "$destination/$prefix-$file"
        }
        continue
    }
    foreach ($source in Get-ChildItem -LiteralPath $folder -Filter "*.jpg" -File) {
        if ($prefix -eq "Intel" -and $source.BaseName -notin $intel) {continue}
        $name=if ($prefix -eq "Intel") { "Intel-"+$source.Name } else { $source.Name }
        $im=[System.Drawing.Image]::FromFile($source.FullName)
        $width=if ($kind -eq "audit" -or $source.BaseName -match "street|across") {1280} else {960}
        $bitmap=New-Object System.Drawing.Bitmap($width,($width*9/16))
        $graphics=[System.Drawing.Graphics]::FromImage($bitmap)
        try {
            $graphics.InterpolationMode=[System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
            $graphics.DrawImage($im,0,0,$bitmap.Width,$bitmap.Height)
            $bitmap.Save("$destination/$name",$jpeg,$settings)
        } finally {
            $graphics.Dispose()
            $bitmap.Dispose()
            $im.Dispose()
        }
    }
}
$settings.Dispose()
