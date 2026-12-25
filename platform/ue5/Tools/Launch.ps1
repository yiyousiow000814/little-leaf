[CmdletBinding()]
param([string]$EngineRoot, [switch]$Capture, [switch]$Checkout, [switch]$Service, [switch]$Details, [switch]$Cast, [switch]$Kitchen, [switch]$Proof, [int]$Angle=102, [switch]$Editor, [switch]$CheckOnly)
$ErrorActionPreference='Stop'
$Root=Split-Path -Parent $PSScriptRoot
$Project=Join-Path $Root 'LittleLeaf.uproject'
if (!$EngineRoot) {
    $Registered=Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
    $Paths=@("$HOME\Epic\UE_5.9","$env:ProgramFiles\Epic Games\UE_5.9")
    if (Test-Path $Registered) {
        $Paths+=((Get-Content -Raw -LiteralPath $Registered | ConvertFrom-Json).InstallationList |
            Where-Object AppName -eq 'UE_5.9' | Select-Object -ExpandProperty InstallLocation)
    }
    $EngineRoot=$Paths | Where-Object { $_ -and (Test-Path "$_\Engine\Binaries\Win64\UnrealEditor.exe") } | Select-Object -First 1
}
if (!$EngineRoot -or !(Test-Path "$EngineRoot\Engine\Binaries\Win64\UnrealEditor.exe")) {
    throw 'UE 5.9 editor unavailable. Complete the Epic Games Launcher installation, then retry.'
}
$Win=Join-Path $EngineRoot 'Engine\Binaries\Win64'
$Build=Join-Path $EngineRoot 'Engine\Build\BatchFiles\Build.bat'
if (!(Test-Path $Build)) {throw 'UnrealBuildTool is missing.'}
if($CheckOnly){Write-Output "Using $EngineRoot";return}
Push-Location $Root
try {
    & $Build LittleLeafEditor Win64 Development "-Project=$Project" -WaitMutex -NoHotReloadFromIDE
    if ($LASTEXITCODE) {throw "Editor module build failed ($LASTEXITCODE)"}
    function Test-LeafArt {
        foreach ($Asset in 'M_Cafe','M_Daybook','rail','wallet','sign','M_LeafFX','FxEntry0','FxEntry1','FxEntry2','FxEntry3','FxSteam','FxCup','FxExchange','FxStoveB','FxPour','FxWater') {
            if (!(Test-Path -LiteralPath "Content\Leaf\$Asset.uasset")) {return $false}
        }
        return $true
    }
    if (!(Test-LeafArt)) {
        & "$Win\UnrealEditor-Cmd.exe" $Project -run=pythonscript "-script=$Root\Tools\Palette.py" -unattended -nop4 -nosound -nullrhi -stdout
        if ($LASTEXITCODE -or !(Test-LeafArt)) {throw 'Art import failed. See Saved\Logs.'}
    }
    if($Service -or $Details -or $Cast -or $Kitchen -or $Proof) {
        $Mode=if($Proof){"-LeafProof"}elseif($Kitchen){"-LeafKitchen"}elseif($Cast){"-LeafCast"}elseif($Details){"-LeafDetails"}else{"-LeafService"}
        & "$Win\UnrealEditor-Cmd.exe" $Project -game $Mode "-ExecCmds=r.ScreenPercentage 150" -RenderOffscreen -unattended -nosound -nop4 -nosplash -ResX=1280 -ResY=800 -stdout
        if($LASTEXITCODE){throw "Service review failed ($LASTEXITCODE)"}
    } elseif($Checkout) {
        & "$Win\UnrealEditor-Cmd.exe" $Project -game -LeafCheckout "-LeafAngle=$Angle" "-ExecCmds=r.ScreenPercentage 150" -RenderOffscreen -unattended -nosound -nop4 -nosplash -ResX=1440 -ResY=900 -stdout
        if($LASTEXITCODE){throw "Checkout review failed ($LASTEXITCODE)"}
    } elseif($Capture) {
        & "$Win\UnrealEditor-Cmd.exe" $Project -game -LeafCapture -RenderOffscreen -unattended -nosound -nop4 -nosplash -ResX=1600 -ResY=1000 -stdout
        if($LASTEXITCODE){throw "Capture failed ($LASTEXITCODE)"}
    } elseif($Editor) {
        & "$Win\UnrealEditor.exe" $Project
    } else {
        & "$Win\UnrealEditor.exe" $Project -game -windowed -ResX=1440 -ResY=900 -nosplash
    }
} finally {
    Pop-Location
}
