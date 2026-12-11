param(
    [string]$Blender = $(if ($env:BLENDER) { $env:BLENDER } else { "blender" }),
    [string]$OutputDir = "dist"
)

$ErrorActionPreference = "Stop"

$root = $PSScriptRoot
$package = Join-Path $root "file_preview_pane"
$output = Join-Path $root $OutputDir

if (-not (Test-Path -LiteralPath $package)) {
    throw "Package folder not found: $package"
}
if (-not (Test-Path -LiteralPath $output)) {
    New-Item -ItemType Directory -Path $output | Out-Null
}

Write-Host "Validating manifest with: $Blender" -ForegroundColor Cyan
& $Blender --command extension validate $package
if ($LASTEXITCODE -ne 0) {
    throw "Extension validation failed."
}

Write-Host "Building package..." -ForegroundColor Cyan
& $Blender --command extension build --source-dir $package --output-dir $output
if ($LASTEXITCODE -ne 0) {
    throw "Extension build failed."
}

Get-ChildItem -LiteralPath $output -Filter "*.zip" |
    Sort-Object LastWriteTime |
    ForEach-Object { Write-Host ("built: " + $_.FullName) -ForegroundColor Green }
