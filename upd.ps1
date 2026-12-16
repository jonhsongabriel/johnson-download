$ErrorActionPreference = "Stop"
$user = "jonhsongabriel"
Set-Location "d:\logiciel de telechangement"
[IO.File]::WriteAllText("$env:TEMP\gcred.txt", "protocol=https`nhost=github.com`n")
$cred = cmd /c "git credential fill < %TEMP%\gcred.txt"
$tok = ($cred | Where-Object { $_ -like "password=*" }) -replace "password=", ""
$repo = "$user/johnson-download"
$headers = @{
    "Authorization" = "token $tok"
    "Accept"        = "application/vnd.github.v3+json"
    "User-Agent"    = "release-script"
}

$notes = @"
Johnson Download v2.3.1 - Correction du theme clair/sombre

## Correction

Le bouton soleil/lune fonctionnait mais plusieurs elements restaient dans
l'ancienne couleur (bordures des cartes, journal, badges, zone image).
Tout est maintenant theme correctement, en clair comme en sombre.

## Rappel des fonctions v2.3

- File d'attente de telechargements (bouton "Ajouter a la file")
- Historique avec retelechargement en un clic
- Theme clair/sombre memorise, suit Windows au premier lancement
- Recherche multi-plateformes en grandes cartes + pagination
- Installateur graphique sans fenetre CMD

## Installation

Telechargez le ZIP, extrayez tout, double-cliquez sur Setup_Johnson_Download.exe.
Ou mode portable : Johnson_Download.exe directement.

## Soutenir

MVola : 034 37 371 79 - PayPal : lien sur la page principale.
https://github.com/jonhsongabriel/johnson-download
"@

# Mettre a jour la release v2.3 existante (meme tag, nouveaux fichiers)
$rel = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/tags/v2.3" -Headers $headers

$patch = [PSCustomObject]@{
    name = "Johnson Download v2.3.1 - Theme clair/sombre corrige"
    body = $notes
} | ConvertTo-Json
$json = [Text.Encoding]::UTF8.GetBytes($patch)
$r = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/$($rel.id)" `
    -Method Patch -Headers $headers -Body $json -ContentType "application/json"
Write-Output ("Release mise a jour : " + $r.html_url)

foreach ($a in $rel.assets) {
    Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/assets/$($a.id)" `
        -Method Delete -Headers $headers
    Write-Output ("Ancien asset supprime : " + $a.name)
}

# Nouveau ZIP
Remove-Item "$env:TEMP\jd_rel" -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path "$env:TEMP\jd_rel" -Force | Out-Null
Copy-Item "d:\logiciel de telechangement\dist\Johnson Download.exe" "$env:TEMP\jd_rel\" -Force
Copy-Item "d:\logiciel de telechangement\dist\Setup Johnson Download.exe" "$env:TEMP\jd_rel\" -Force
Copy-Item "d:\logiciel de telechangement\dist\Uninstall.exe" "$env:TEMP\jd_rel\Desinstaller Johnson Download.exe" -Force
Copy-Item "d:\logiciel de telechangement\README.md" "$env:TEMP\jd_rel\" -Force
Compress-Archive -Path "$env:TEMP\jd_rel\*" -DestinationPath "d:\logiciel de telechangement\dist\Johnson-Download-v2.3.1.zip" -Force

$files = @(
    "d:\logiciel de telechangement\dist\Johnson-Download-v2.3.1.zip",
    "d:\logiciel de telechangement\dist\Johnson Download.exe",
    "d:\logiciel de telechangement\dist\Setup Johnson Download.exe"
)
$uploadHeaders = @{
    "Authorization" = "token $tok"
    "Accept"        = "application/vnd.github.v3+json"
    "Content-Type"  = "application/octet-stream"
}
foreach ($f in $files) {
    $name = [IO.Path]::GetFileName($f) -replace " ", "_"
    $url = "https://uploads.github.com/repos/$repo/releases/$($rel.id)/assets?name=$name"
    $bytes = [IO.File]::ReadAllBytes($f)
    $mb = [math]::Round($bytes.Length/1MB, 1)
    Write-Output ("Upload de " + $name + " (" + $mb + " Mo)...")
    $up = Invoke-RestMethod -Uri $url -Method Post -Headers $uploadHeaders -Body $bytes
    Write-Output ("  OK -> " + $up.browser_download_url)
}
Write-Output "TERMINE"
