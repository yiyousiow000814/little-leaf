[CmdletBinding()]
param([ValidateSet('Checkout','Service','Details','Cast','Kitchen')][string]$Take='Checkout', [string]$FFmpeg,[string]$OutputName,[int[]]$SegmentStarts=@(),[datetime]$Since=[datetime]::MinValue)
$ErrorActionPreference='Stop'
$Root=Split-Path -Parent $PSScriptRoot
if(!$FFmpeg) {
    $Tool=Get-Command ffmpeg -ErrorAction SilentlyContinue
    if ($Tool) { $FFmpeg=$Tool.Source }
    else { $FFmpeg=(Get-ChildItem "$Root\Saved\VideoTools\imageio_ffmpeg\binaries\ff*.exe" | Select-Object -First 1).FullName }
}
if(!$FFmpeg){ throw 'Supply -FFmpeg with an installed ffmpeg path.' }
$Folder=Join-Path $Root 'Saved\Screenshots\WindowsEditor'
$Count=if($Take -eq 'Checkout'){312}elseif($Take -eq 'Details'){1250}elseif($Take -eq 'Cast'){840}elseif($Take -eq 'Kitchen'){1320}else{4117}
$LastTime=$null
for($Index=0;$Index -lt $Count;$Index++){
    $Frame=Get-Item -LiteralPath (Join-Path $Folder ('{0}-{1:d4}.png' -f $Take,$Index))
    if($Index -in $SegmentStarts){$LastTime=$null}
    if($Frame.LastWriteTimeUtc -lt $Since.ToUniversalTime() -or $Frame.Length -lt 1000 -or ($LastTime -and $Frame.LastWriteTimeUtc -lt $LastTime)){
        throw "Check missing, incomplete or stale frame $Index"
    }
    $LastTime=$Frame.LastWriteTimeUtc
}
$Output=Join-Path $Root "Saved\Review\LittleLeaf-UE5-$Take.mp4"
if($Take -eq 'Service'){$Output=Join-Path $Root 'Saved\Review\UE5-Walk-Service.mp4'}
if($OutputName){
    if($OutputName -notmatch '^[a-zA-Z0-9_-]+$'){throw 'Invalid review name'}
    $Output=Join-Path $Root "Saved\Review\$OutputName.mp4"
}
& $FFmpeg -hide_banner -loglevel error -y -framerate 30 -start_number 0 -i "$Folder\$Take-%04d.png" -frames:v $Count -c:v libx264 -threads 8 -preset fast -crf 16 -pix_fmt yuv420p -movflags +faststart -an $Output
if($LASTEXITCODE){throw "Cannot encode $Take"}
$Result=& $FFmpeg -hide_banner -loglevel error -xerror -progress pipe:1 -i $Output -f null -
if($LASTEXITCODE -or !($Result -contains "frame=$Count")){throw "Cannot decode all $Count frames"}
Get-Item -LiteralPath $Output | Select-Object FullName,Length
