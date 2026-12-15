param([string]$InstallDir)
$ErrorActionPreference = "Stop"

$py = (& python -c "import sys; print(sys.executable)").Trim()
$pyw = Join-Path (Split-Path $py) "pythonw.exe"
if (-not (Test-Path $pyw)) { $pyw = $py }

$script = Join-Path $InstallDir "johnson_download.py"
$icon = Join-Path $InstallDir "assets\johnson.ico"
$ws = New-Object -ComObject WScript.Shell

$targets = @(
    (Join-Path ([Environment]::GetFolderPath("Desktop")) "Johnson Download.lnk"),
    (Join-Path ([Environment]::GetFolderPath("Programs")) "Johnson Download.lnk")
)
foreach ($t in $targets) {
    $lnk = $ws.CreateShortcut($t)
    $lnk.TargetPath = $pyw
    $lnk.Arguments = '"' + $script + '"'
    $lnk.WorkingDirectory = $InstallDir
    $lnk.IconLocation = $icon
    $lnk.Description = "Johnson Download"
    $lnk.Save()
    Write-Host "Raccourci cree : $t"
}
