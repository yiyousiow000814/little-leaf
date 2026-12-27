[CmdletBinding()]
param(
    [string]$Godot = $env:GODOT4,
    [ValidateSet('Preview','Original','Record','Tour','Benchmark','Baseline')]
    [string]$Mode = 'Preview',
    [switch]$Showroom,
    [switch]$Cooking,
    [switch]$InspectStove,
    [switch]$RecordOriginal,
    [switch]$ServiceDetails,
    [string]$Output
)
$ErrorActionPreference='Stop'
$root = (Resolve-Path "$PSScriptRoot/../..").Path
if (!$Godot) { $Godot = (Get-Command godot -ErrorAction Stop).Source }
if ($RecordOriginal -and $Mode -ne 'Record') { throw 'Use -RecordOriginal with -Mode Record' }
if ($InspectStove -and ($RecordOriginal -or $Mode -in 'Original','Baseline')) { throw 'Stove orbit requires the 3D camera' }
if (($Cooking -or $InspectStove) -and $Mode -eq 'Tour') { throw 'The short Tour has its own camera and frame range' }
if ($ServiceDetails -and ($Mode -ne 'Record' -or $RecordOriginal -or $Cooking -or $InspectStove)) { throw 'Use -ServiceDetails with 3D Record only' }
if (!$Output) {
    $label = $Mode
    if ($ServiceDetails) { $label += '-Details' }
    if ($RecordOriginal) { $label += '-Original' }
    if ($InspectStove) { $label += '-Orbit' } elseif ($Cooking) { $label += '-Cook' }
    $Output = Join-Path $root "QA3D/$label"
}
New-Item -ItemType Directory -Force -Path $Output | Out-Null
$Output = (Resolve-Path $Output).Path
$profileRoot=Join-Path $Output 'sandbox'
$old=@($env:APPDATA,$env:LOCALAPPDATA,$env:CAFE_OUT)
try {
    $env:APPDATA=Join-Path $profileRoot 'profile'
    $env:LOCALAPPDATA=Join-Path $profileRoot 'local'
    $env:CAFE_OUT=$Output
    New-Item -ItemType Directory -Force -Path $env:APPDATA,$env:LOCALAPPDATA | Out-Null
    $opts=@('--audio-driver','Dummy','--resolution','1280x800','--disable-vsync','--script','res://prototype3d/preview.gd')
    if ($Mode -notin 'Preview','Original') { $opts += @('--fixed-fps','30') }
    $opts+=@('--','--skip-intro','--visual-qa')
    if ($RecordOriginal -or $Mode -in 'Original','Baseline') { $opts+='--original' }
    if ($Mode -in 'Benchmark','Baseline') { $opts+='--bench' }
    if ($Mode -in 'Record','Tour') { $opts+='--record' }
    if ($Mode -eq 'Tour') { $opts+='--tour' }
    if ($ServiceDetails) { $opts+='--service-details' }
    if ($Showroom) { $opts+='--showroom' }
    if ($Cooking -or $InspectStove) { $opts+='--cooking' }
    if ($InspectStove) { $opts+='--inspect-stove' }
    & python "$PSScriptRoot/run_preview.py" $Godot @opts
    if ($LASTEXITCODE) { throw "Godot exited with $LASTEXITCODE" }
} finally {
    $env:APPDATA,$env:LOCALAPPDATA,$env:CAFE_OUT=$old
}
