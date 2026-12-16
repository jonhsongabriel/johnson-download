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
Johnson Download v2.3.2 - Theme clair/sombre ENTIEREMENT corrige

## Correction definitive

Teste automatiquement widget par widget (33 widgets verifies a chaque bascule) :
deux bugs trouves et corriges :
1. La bascule ne mettait pas a jour les couleurs globales
2. Les boutons gardaient les couleurs du premier theme (valeurs par defaut figees)

Resultat : EN mode sombre comme en mode clair, TOUT change - fond, cartes,
texte, badges, boutons, journal, bordures, barres de defilement.

## Installation

Telechargez le ZIP, extrayez, double-cliquez sur Setup_Johnson_Download.exe.
Ou portable : Johnson_Download.exe directement.

## Soutenir

MVola : 034 37 371 79 - PayPal : lien sur la page principale.
"@

$rel = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/tags/v2.3" -Headers $headers
$patch = [PSCustomObject]@{
    name = "Johnson Download v2.3.2 - Theme corrige et teste automatiquement"
    body = $notes
} | ConvertTo-Json
$json = [Text.Encoding]::UTF8.GetBytes($patch)
$r = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/$($rel.id)" `
    -Method Patch -Headers $headers -Body $json -ContentType "application/json"
Write-Output ("Release maj : " + $r.html_url)

foreach ($a in $rel.assets) {
    Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/assets/$($a.id)" `
        -Method Delete -Headers $headers
    Write-Output ("Ancien supprime : " + $a.name)
}

Remove-Item "$env:TEMP\jd_rel" -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path "$env:TEMP\jd_rel" -Force | Out-Null
Copy-Item "d:\logiciel de telechangement\dist\Johnson Download.exe" "$env:TEMP\jd_rel\" -Force
Copy-Item "d:\logiciel de telechangement\dist\Setup Johnson Download.exe" "$env:TEMP\jd_rel\" -Force
Copy-Item "d:\logiciel de telechangement\dist\Uninstall.exe" "$env:TEMP\jd_rel\Desinstaller Johnson Download.exe" -Force
Copy-Item "d:\logiciel de telechangement\README.md" "$env:TEMP\jd_rel\" -Force
Compress-Archive -Path "$env:TEMP\jd_rel\*" -DestinationPath "d:\logiciel de telechangement\dist\Johnson-Download-v2.3.2.zip" -Force

$files = @(
    "d:\logiciel de telechangement\dist\Johnson-Download-v2.3.2.zip",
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
    Write-Output ("Upload " + $name + " (" + $mb + " Mo)...")
    $up = Invoke-RestMethod -Uri $url -Method Post -Headers $uploadHeaders -Body $bytes
    Write-Output ("  OK -> " + $up.browser_download_url)
}
Write-Output "TERMINE"
