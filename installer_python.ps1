$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$exe = Join-Path $env:TEMP "python-installer.exe"
try {
    Write-Host "      Telechargement de Python (patientez)..."
    Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe" -OutFile $exe
    Write-Host "      Installation de Python (une fenetre de progression peut apparaitre)..."
    $p = Start-Process -FilePath $exe -ArgumentList "/passive", "InstallAllUsers=0", "PrependPath=1", "Include_launcher=1", "Include_test=0" -Wait -PassThru
    if ($p.ExitCode -ne 0) { Write-Host "      L'installation de Python s'est terminee avec le code $($p.ExitCode)." }
} catch {
    Write-Host "      Impossible d'installer Python automatiquement : $($_.Exception.Message)"
    exit 1
} finally {
    Remove-Item $exe -Force -ErrorAction SilentlyContinue
}
