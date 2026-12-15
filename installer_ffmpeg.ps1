param([string]$InstallDir)
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$tmp = Join-Path $env:TEMP "jd_ffmpeg"
try {
    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    $zip = Join-Path $tmp "ffmpeg.zip"
    Write-Host "Telechargement de FFmpeg (patientez, environ 80 Mo)..."
    Invoke-WebRequest -Uri "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" -OutFile $zip
    Write-Host "Extraction..."
    Expand-Archive -Path $zip -DestinationPath $tmp -Force
    $exe = Get-ChildItem -Path $tmp -Recurse -Filter ffmpeg.exe | Select-Object -First 1
    $dest = Join-Path $InstallDir "ffmpeg_bin"
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item $exe.FullName (Join-Path $dest "ffmpeg.exe") -Force
    Write-Host "FFmpeg installe."
} catch {
    Write-Host "Impossible d'installer FFmpeg : $($_.Exception.Message)"
    Write-Host "Vous pourrez le faire plus tard (voir le README). L'application fonctionne sans, sans MP3."
    exit 1
} finally {
    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue }
}
