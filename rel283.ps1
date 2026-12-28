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
    "User-Agent"    = "rel"
}

$notes = @"
Johnson Download v2.8.3 - Protection du code source + attribution verifiee

## Protection anti-copie

- Le code Python des modules (core/, storage/, automation/) est compile en
  bytecode : il n'est pas lisible dans l'exe publie
- Aucun fichier .py source n'est inclus dans l'application (verifie au build)
- Au demarrage, l'application verifie l'attribution de l'auteur
  RATSIMBAHERISON Jonhson : toute copie doit conserver son nom (licence MIT)
- NOTICE.md : procedure de signalement en cas de redistribution sans attribution
- Marquage d'identification dans l'application (menu A propos)

## Inclus de v2.8.2 / v2.8.1

- Bouton "Mise a jour" dans la barre d'outils (verifie GitHub Releases)
- Automation Studio : regles automatiques apres telechargement
- Recherche testee et corrigee : images sur toutes les cartes
- Link Inspector, Download Passport, Collections, historique SQLite
- 34 tests unitaires reels - tous reussis

## Installation / Mise a jour

Telechargez **Johnson-Download-Setup.exe** et lancez-le : il remplace
l'ancienne version sans rien perdre. Mode portable disponible aussi.

## Soutenir

MVola : 034 37 371 79 - PayPal : bouton sur la page du depot.
https://github.com/jonhsongabriel/johnson-download
"@

$bodyObj = [PSCustomObject]@{
    tag_name         = "v2.8.3"
    target_commitish = "main"
    name             = "Johnson Download v2.8.3 - Protection du code + attribution verifiee"
    body             = $notes
    draft            = $false
    prerelease       = $false
}
$json = [Text.Encoding]::UTF8.GetBytes(($bodyObj | ConvertTo-Json))
$release = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases" `
    -Method Post -Headers $headers -Body $json -ContentType "application/json"
Write-Output ("Release v2.8.3 : " + $release.html_url)

# SHA-256
$exe  = "d:\logiciel de telechangement\dist\Johnson Download.exe"
$setup= "d:\logiciel de telechangement\dist\Johnson-Download-Setup.exe"
$h1 = (Get-FileHash $exe -Algorithm SHA256).Hash
$h2 = (Get-FileHash $setup -Algorithm SHA256).Hash
[IO.File]::WriteAllText("d:\logiciel de telechangement\dist\SHA256.txt",
"Johnson Download.exe : $h1`r`nJohnson-Download-Setup.exe : $h2")

Remove-Item "$env:TEMP\jd_rel" -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path "$env:TEMP\jd_rel" -Force | Out-Null
Copy-Item $exe "$env:TEMP\jd_rel\" -Force
Copy-Item $setup "$env:TEMP\jd_rel\" -Force
Copy-Item "d:\logiciel de telechangement\NOTICE.md" "$env:TEMP\jd_rel\" -Force -ErrorAction SilentlyContinue
Copy-Item "d:\logiciel de telechangement\dist\SHA256.txt" "$env:TEMP\jd_rel\" -Force

$files = @(
    "$env:TEMP\jd_rel\Johnson Download.exe",
    "$env:TEMP\jd_rel\Johnson-Download-Setup.exe",
    "$env:TEMP\jd_rel\SHA256.txt",
    "$env:TEMP\jd_rel\NOTICE.md"
)
foreach ($f in $files) {
    if (-not (Test-Path $f)) { continue }
    $name = [IO.Path]::GetFileName($f) -replace " ", "_"
    $url = "https://uploads.github.com/repos/$repo/releases/$($release.id)/assets?name=$name"
    Write-Output ("Upload " + $name + "...")
    & curl.exe --http1.1 --retry 10 --retry-delay 3 --retry-all-errors `
        -H "Authorization: token $tok" `
        -H "Content-Type: application/octet-stream" `
        --data-binary "@$f" "-o" "$env:TEMP\curl_out.json" "$url"
    if ($LASTEXITCODE -eq 0) {
        $up = Get-Content "$env:TEMP\curl_out.json" -Raw | ConvertFrom-Json
        Write-Output ("  OK -> " + $up.browser_download_url)
    } else { Write-Output ("  ECHEC pour " + $name) }
}
Write-Output "TERMINE"
