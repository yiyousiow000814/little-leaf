[CmdletBinding()]
param([Parameter(Mandatory)][string]$Godot,[switch]$Record,[switch]$Details,[switch]$Rebuild)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$ref=Join-Path $root 'Saved\FxReference'
$game=Join-Path $ref 'game'
$take=if($Details){'detail'}else{'one'}
$movie=if($Details){'Godot-FX'}else{'Godot-Service'}
$extra=@()
if($Details){$extra+='--details'}
$frames=Join-Path $ref $take
$art=Join-Path $root 'Art\Original\FX'
$dest=Join-Path $root 'Content\Leaf\LeafFX.bin'
if(!(Test-Path -LiteralPath "$game\assets\furniture\stove_b.frames")){throw 'Extract the documented Godot revision into Saved\FxReference\game first.'}
$app=$env:APPDATA
$local=$env:LOCALAPPDATA
try{
    $env:APPDATA="$ref\profile"
    $env:LOCALAPPDATA="$ref\local"
    New-Item -ItemType Directory -Force -Path $env:APPDATA,$env:LOCALAPPDATA,$frames,$art,"$root\Saved\Review"|Out-Null
    if(!(Test-Path -LiteralPath "$game\.godot\global_script_class_cache.cfg")){
        & $Godot --headless --path $game --import
        if($LASTEXITCODE){throw 'Reference import failed'}
    }
    if($Rebuild){
        & $Godot --headless --path $game --script "$root\Tools\ExportLeafFX.gd" --quit-after 2 -- $art
        if($LASTEXITCODE -or (Get-Item "$art\LeafFX.bin").Length -ne 796828){throw 'FX export rejected'}
        $hashes=(Get-Content "$root\Art\FxSources.json" -Raw | ConvertFrom-Json).exported
        foreach($entry in $hashes.PSObject.Properties){
            if((Get-FileHash (Join-Path $art $entry.Name)).Hash -ne $entry.Value){throw "Unexpected export $($entry.Name)"}
        }
        Copy-Item -LiteralPath "$art\LeafFX.bin" -Destination $dest
    }
    if($Record){
        & $Godot --path $game --script "$root\Tools\GodotService.gd" --audio-driver Dummy --fixed-fps 30 --disable-vsync --resolution 1280x800 -- --skip-intro --visual-qa @extra $frames *> "$ref\$take.log"
        if($LASTEXITCODE -or !(Select-String -Quiet -Path "$ref\$take.log" -Pattern 'WASHED 1')){throw 'No completed wash'}
        if($Details){
            if((Select-String -Path "$ref\$take.log" -Pattern '^DETAIL .* res://scripts/rendering/asset_stove.gd').Count -ne 8){throw 'Original stove or shot cameras missing'}
            if((Test-Path "$ref\one\service.csv") -and ((Get-FileHash "$ref\one\service.csv").Hash -ne (Get-FileHash "$frames\service.csv").Hash)){throw 'Godot camera replay diverged'}
        }
        $count=(Get-Content "$frames\service.csv").Count
        if($count -ne 4117){throw "Capture has $count frames. Check event cuts before comparing."}
        $ff=Get-Command ffmpeg -ErrorAction SilentlyContinue
        if($ff){$ff=$ff.Source}else{$ff=(Get-ChildItem "$root\Saved\VideoTools\imageio_ffmpeg\binaries\ff*.exe"|Select-Object -First 1).FullName}
        & $ff -v error -y -framerate 30 -i "$frames\Godot-%05d.jpg" -frames:v $count -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -movflags +faststart -an "$root\Saved\Review\$movie.mp4"
        if($LASTEXITCODE){throw 'Reference encoding failed'}
    }
}finally{
    $env:APPDATA=$app
    $env:LOCALAPPDATA=$local
}
