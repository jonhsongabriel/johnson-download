# Build Johnson Download avec protection du bytecode
# CDC 9 : les modules sont packages en .pyc (non editables sans expertise),
# et l'attribution de l'auteur est verifiee.
Set-Location "d:\logiciel de telechangement"

# Pre-compile les modules en bytecode optimise
python -m compileall -o 2 core storage automation -q
Write-Output "Bytecode optimise genere"

# PyInstaller : les .py (source lisible) sont EXCLUS des donnees ajoutees,
# seuls les .pyc packes par PyInstaller dans l'archive interne le sont.
python -m PyInstaller --noconfirm --onefile --windowed `
    --name "Johnson Download" `
    --icon "assets\johnson.ico" `
    --add-data "assets;assets" `
    --add-data "docs\page-pro.html;docs" `
    --add-binary "ffmpeg_bin\ffmpeg.exe;." `
    --collect-all tkinterweb --collect-all PIL `
    johnson_download.py

if ($LASTEXITCODE -eq 0) {
    # Verifier qu'aucun .py source lisible n'est dans le bundle
    $pyFiles = Get-ChildItem "dist" -Recurse -Filter "*.py" -ErrorAction SilentlyContinue
    if ($pyFiles) {
        Write-Output "ATTENTION : fichiers .py trouves dans dist :"
        $pyFiles | ForEach-Object { Write-Output $_.FullName }
    } else {
        Write-Output "OK : aucun code source .py lisible dans dist"
    }
} else {
    Write-Output "ECHEC du build"
}
