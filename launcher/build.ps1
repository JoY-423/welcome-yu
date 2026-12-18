$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$framework = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319'
$compiler = Join-Path $framework 'csc.exe'
$wpf = Join-Path $framework 'WPF'
$video = Join-Path $root 'media\Welcome Yu.mp4'
$output = Join-Path $root 'build'
$launcher = Join-Path $output 'WelcomeYu.exe'

if (-not (Test-Path -LiteralPath $compiler)) {
    throw 'The 64-bit .NET Framework 4.x compiler is required.'
}
if (-not (Test-Path -LiteralPath $video)) {
    throw 'Missing media\Welcome Yu.mp4. Download the full repository first.'
}

New-Item -ItemType Directory -Force -Path $output | Out-Null
$compilerArgs = @(
    '/nologo', '/target:winexe', '/platform:x64', '/optimize+', '/codepage:65001',
    "/out:$launcher", "/win32manifest:$PSScriptRoot\launch.manifest",
    "/reference:$wpf\WindowsBase.dll", "/reference:$wpf\PresentationCore.dll",
    "/reference:$wpf\PresentationFramework.dll", "/reference:$framework\System.Xaml.dll",
    "$PSScriptRoot\Launch.cs"
)
& $compiler @compilerArgs
if ($LASTEXITCODE -ne 0) { throw 'Welcome Yu compilation failed.' }

Copy-Item -LiteralPath $video -Destination $output -Force
Write-Output "Built $launcher"
