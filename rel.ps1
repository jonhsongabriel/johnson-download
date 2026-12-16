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
Johnson Download v2.4 - Recherche TOUTES plateformes

## Nouveautes

**Recherche sans limite - 9 plateformes au choix**
- "Tout (toutes plateformes)" : interroge YouTube + SoundCloud + Dailymotion + TikTok + Vimeo EN PARALLELE
- Sources individuelles : YouTube, SoundCloud, Dailymotion, Vimeo, TikTok, Twitch, Bandcamp, Rumble, Bilibili
- Recherche 5x plus rapide (sources interrogées en même temps)
- URL acceptée dans la recherche : collez un lien, il se telecharge directement

**Ce qui n'a pas change** : grandes cartes avec images, pagination 1>2>3,
file d'attente, historique, theme clair/sombre, installateur graphique.

## Installation

Telechargez le ZIP, extrayez, double-cliquez sur Setup_Johnson_Download.exe.
Ou portable : Johnson_Download.exe directement.

## Mise a jour depuis v2.3

Lancez simplement le nouveau Setup : il remplace l'ancienne version sans
perdre vos fichiers telecharges.

## Soutenir

MVola : 034 37 371 79 - PayPal : lien sur la page principale.
https://github.com/jonhsongabriel/johnson-download
"@

# Creer la release v2.4
$bodyObj = [PSCustomObject]@{
    tag_name         = "v2.4"
    target_commitish = "main"
    name             = "Johnson Download v2.4 - Recherche TOUTES plateformes"
    body             = $notes
    draft            = $false
    prerelease       = $false
}
$json = [Text.Encoding]::UTF8.GetBytes(($bodyObj | ConvertTo-Json))
$release = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases" `
    -Method Post -Headers $headers -Body $json -ContentType "application/json"
Write-Output ("Release v2.4 : " + $release.html_url)

# ZIP
Remove-Item "$env:TEMP\jd_rel" -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path "$env:TEMP\jd_rel" -Force | Out-Null
Copy-Item "d:\logiciel de telechangement\dist\Johnson Download.exe" "$env:TEMP\jd_rel\" -Force
Copy-Item "d:\logiciel de telechangement\dist\Setup Johnson Download.exe" "$env:TEMP\jd_rel\" -Force
Copy-Item "d:\logiciel de telechangement\dist\Uninstall.exe" "$env:TEMP\jd_rel\Desinstaller Johnson Download.exe" -Force
Copy-Item "d:\logiciel de telechangement\README.md" "$env:TEMP\jd_rel\" -Force
Compress-Archive -Path "$env:TEMP\jd_rel\*" -DestinationPath "d:\logiciel de telechangement\dist\Johnson-Download-v2.4.zip" -Force

$files = @(
    "d:\logiciel de telechangement\dist\Johnson-Download-v2.4.zip",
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
    Write-Output ("Upload " + $name + " (" + $mb + " Mo)...")
    $up = Invoke-RestMethod -Uri $url -Method Post -Headers $uploadHeaders -Body $bytes
    Write-Output ("  OK -> " + $up.browser_download_url)
}
Write-Output "TERMINE"
