<#  Game-character kit: download, verify and (only after you confirm) install the add-ons into Blender 5.3.
    Run from this folder in PowerShell:
        powershell -ExecutionPolicy Bypass -File .\install_addons.ps1 -Blender "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
    -CheckOnly : download and verify checksums, change nothing.
    Close Blender before installing. Your Blender settings are backed up first. #>
param([string]$Blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe", [switch]$CheckOnly)
$ErrorActionPreference = "Stop"
$kit = Split-Path -Parent $MyInvocation.MyCommand.Path
$cfg = Get-Content "$kit\addons.json" -Raw | ConvertFrom-Json
$dl = Join-Path $kit "downloads"; New-Item -ItemType Directory -Force $dl | Out-Null
if (-not (Test-Path $Blender)) { Write-Host "Blender not found at $Blender - pass -Blender <path to blender.exe>" -ForegroundColor Red; exit 1 }
$ver = (& $Blender --version | Select-Object -First 1); Write-Host "Found: $ver"
if ($ver -notmatch "Blender 5\.3") { Write-Host "Warning: the kit was verified on Blender 5.3; you have '$ver'." -ForegroundColor Yellow }

function Get-Verified($url, $sha, $file) {
  $path = Join-Path $dl $file
  if (-not (Test-Path $path)) { Write-Host "Downloading $file ..."; Invoke-WebRequest -Uri $url -OutFile $path -UseBasicParsing }
  $h = (Get-FileHash $path -Algorithm SHA256).Hash.ToLower()
  if ($h -ne $sha) { Remove-Item $path; throw "Checksum mismatch for $file (got $h). Not installing." }
  Write-Host "  OK  $file  sha256 verified" -ForegroundColor Green; return $path
}
$files = @()
foreach ($e in $cfg.extensions) { $files += @{ id = $e.id; path = (Get-Verified $e.url $e.sha256 ("$($e.id).zip")) } }
$mcp = Get-Verified $cfg.blender_mcp.url $cfg.blender_mcp.sha256 "blender_mcp_addon.py"
if ($CheckOnly) { Write-Host "Check only: all downloads verified, nothing installed."; exit 0 }

if (Get-Process blender -ErrorAction SilentlyContinue) { Write-Host "Close Blender first, then run again." -ForegroundColor Red; exit 1 }
$ans = Read-Host "Install MPFB, Ucupaint, ACT, EasyWeight and Blender MCP into Blender 5.3 and enable Rigify/Node Wrangler? (yes/no)"
if ($ans -ne "yes") { Write-Host "Cancelled, nothing changed."; exit 0 }

$cfgDir = Join-Path $env:APPDATA "Blender Foundation\Blender\5.3"
if (Test-Path $cfgDir) { $bk = "$cfgDir-backup-$(Get-Date -Format yyyyMMdd-HHmmss)"; Copy-Item $cfgDir $bk -Recurse; Write-Host "Settings backed up to $bk" }

foreach ($f in $files) { Write-Host "Installing $($f.id) ..."; & $Blender -c extension install-file -r user_default -e $f.path; if ($LASTEXITCODE) { throw "Install failed: $($f.id)" } }
$py = "import bpy, addon_utils; bpy.ops.preferences.addon_install(filepath=r'$mcp', overwrite=True); [addon_utils.enable(m, default_set=True) for m in ('blender_mcp_addon','rigify','node_wrangler')]; bpy.ops.wm.save_userpref(); print('KIT: MCP, Rigify, Node Wrangler enabled')"
& $Blender --background --python-expr $py
Write-Host "Done. Now run: & '$Blender' --background --python '$kit\verify_setup.py'" -ForegroundColor Green
