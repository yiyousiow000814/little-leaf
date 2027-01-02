# Run at the repo root, with a new output directory for each campaign.
# Pass -Gpu Nvidia or -Gpu Intel to reserve the adapters separately.
param(
    [Parameter(Mandatory=$true)][string]$Godot,
    [Parameter(Mandatory=$true)][string]$OutputRoot,
    [ValidateSet("Both","Nvidia","Intel")][string]$Gpu="Both",
    [ValidateSet("Both","views","frames","audit")][string]$Mode="Both",
    [string]$Views="",
    [string]$Only="",
    [switch]$Representative
)
$ErrorActionPreference = "Stop"
$repo = (Resolve-Path "$PSScriptRoot/../..").Path
$engine = (Resolve-Path -LiteralPath $Godot).Path
$target = [System.IO.Path]::GetFullPath($OutputRoot)
$oldProfile = $env:APPDATA
$oldLocal = $env:LOCALAPPDATA
$oldOut = $env:CAFE_OUT
try {
    foreach ($spec in @(@("Nvidia","3090","medium","0"),@("Intel","770","low","1"))) {
        $card,$model,$quality,$index = $spec
        if ($Gpu -ne "Both" -and $Gpu -ne $card) { continue }
        # Keep the full Intel route ahead of the screenshot pass and its warm repeat.
        $phases = if ($card -eq "Intel" -and $Mode -eq "Both") { @("frames","views") } else { @("views","frames","audit") }
        foreach ($phase in $phases) {
            if ($Mode -ne "Both" -and $Mode -ne $phase) { continue }
            $env:CAFE_OUT = "$target/$card"
            $env:APPDATA = "$target/profiles/$card-$phase/Roaming"
            $env:LOCALAPPDATA = "$target/profiles/$card-$phase/Local"
            New-Item -ItemType Directory -Force $env:CAFE_OUT,$env:APPDATA,$env:LOCALAPPDATA | Out-Null
            $log = "$env:CAFE_OUT/$phase.log"
            if (Test-Path -LiteralPath $log) { throw "Use a new output directory. Already exists: $log" }
            $arguments = @("--gpu-index",$index,"--path","$repo/game","--resolution","1920x1080",
                "--rendering-method","forward_plus","--disable-vsync","--script","$PSScriptRoot/station_view.gd",
                "--","--quality=$quality","--mode=$phase","--adapter=$model")
            if ($phase -eq "views" -and $card -eq "Intel" -and !$Only -and !$Views) { $arguments += "--warm=17652" }
            if ($Representative -and $phase -eq "views" -and $card -eq "Intel") { $arguments += "--representative=yes" }
            if ($Only) { $arguments += "--only=$Only" }
            if ($Views) { $arguments += "--views=$Views" }
            & $engine @arguments *> $log
            $result = $LASTEXITCODE
            Get-Content -LiteralPath $log -Tail 3
            if ($result -ne 0 -or !(Test-Path "$env:CAFE_OUT/$quality/$phase/samples.json")) {
                throw "Incomplete $card $phase pass. See $log"
            }
        }
    }
} finally {
    $env:APPDATA = $oldProfile
    $env:LOCALAPPDATA = $oldLocal
    $env:CAFE_OUT = $oldOut
}
