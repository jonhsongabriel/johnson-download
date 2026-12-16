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
Johnson Download v2.3 - File d'attente + Historique + Theme clair/sombre

## Nouveautes

**File d'attente de telechargements**
- Bouton "Ajouter a la file" sur chaque carte de resultat
- Les telechargements s'enchainent automatiquement, un par un

**Historique (nouvel onglet)**
- Tous vos telechargements reussis sont gardes en memoire
- Bouton "Retelecharger la selection" en un clic
- Bouton "Vider" pour nettoyer

**Theme clair / sombre**
- Nouveau bouton soleil/lune dans l'en-tete
- L'app suit automatiquement le theme de Windows au premier lancement
- Votre choix est memorise

## Installation

1. Telechargez le ZIP, extrayez tout
2. Double-cliquez sur Setup_Johnson_Download.exe
3. Cochez vos options, c'est installe !

Ou en mode portable : double-cliquez directement sur Johnson_Download.exe.

## Soutenir

Projet 100% gratuit. Un don MVola (034 37 371 79) ou PayPal fait vraiment plaisir !
https://github.com/jonhsongabriel/johnson-download
"@

# Creer une NOUVELLE release v2.3
$bodyObj = [PSCustomObject]@{
    tag_name         = "v2.3"
    target_commitish = "main"
    name             = "Johnson Download v2.3 - File d'attente + Historique + Theme"
    body             = $notes
    draft            = $false
    prerelease       = $false
}
$json = [Text.Encoding]::UTF8.GetBytes(($bodyObj | ConvertTo-Json))
$release = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases" `
    -Method Post -Headers $headers -Body $json -ContentType "application/json"
Write-Output ("Release v2.3 creee : " + $release.html_url)

$files = @(
    "d:\logiciel de telechangement\dist\Johnson-Download-v2.3.zip",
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
    $url = "https://uploads.github.com/repos/$repo/releases/$($release.id)/assets?name=$name"
    $bytes = [IO.File]::ReadAllBytes($f)
    $mb = [math]::Round($bytes.Length/1MB, 1)
    Write-Output ("Upload de " + $name + " (" + $mb + " Mo)...")
    $up = Invoke-RestMethod -Uri $url -Method Post -Headers $uploadHeaders -Body $bytes
    Write-Output ("  OK -> " + $up.browser_download_url)
}
Write-Output "TERMINE"
