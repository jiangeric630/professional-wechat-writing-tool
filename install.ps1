[CmdletBinding()]
param(
    [string]$Destination,
    [switch]$Uninstall
)

$ErrorActionPreference = 'Stop'
$skillName = 'produce-professional-wechat-articles'
$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$source = Join-Path $repoRoot "skill\$skillName"

if (-not $Destination) {
    if ($env:CODEX_HOME) {
        $Destination = Join-Path $env:CODEX_HOME 'skills'
    } else {
        $userProfile = [Environment]::GetFolderPath('UserProfile')
        $Destination = Join-Path $userProfile '.codex\skills'
    }
}

$destinationFull = [IO.Path]::GetFullPath($Destination)
$target = [IO.Path]::GetFullPath((Join-Path $destinationFull $skillName))
$targetParent = [IO.Path]::GetFullPath([IO.Path]::GetDirectoryName($target))

if ($targetParent -ne $destinationFull -or [IO.Path]::GetFileName($target) -ne $skillName) {
    throw 'Refusing unsafe target path.'
}

if ($Uninstall) {
    if (-not (Test-Path -LiteralPath $target -PathType Container)) {
        Write-Output "Skill is not installed at $target"
        exit 0
    }
    Remove-Item -LiteralPath $target -Recurse
    Write-Output "Removed $target"
    exit 0
}

if (-not (Test-Path -LiteralPath $source -PathType Container)) {
    throw "Skill source not found: $source"
}
if (Test-Path -LiteralPath $target) {
    throw "Target already exists; nothing was overwritten: $target"
}

New-Item -ItemType Directory -Path $destinationFull -Force | Out-Null
Copy-Item -LiteralPath $source -Destination $target -Recurse
Write-Output "Installed $skillName to $target"
