$ErrorActionPreference = "Stop"
$user = [IO.File]::ReadAllText("$env:TEMP\gh_user.txt").Trim()
$tok  = [IO.File]::ReadAllText("$env:TEMP\gh_tok.txt").Trim()
$repo = "$user/johnson-download"
$headers = @{
    "Authorization" = "token $tok"
    "Accept"        = "application/vnd.github.v3+json"
    "User-Agent"    = "release-script"
}

$notes = @"
Johnson Download v2.2 - Recherche visuelle + multi-plateformes

## Nouveautes

**Recherche en grandes cartes visuelles**
- Chaque resultat affiche une GRANDE image (180x102) a gauche
- Titre en gros, chaine/artiste, duree et taille
- Badge de type (Video YouTube, Audio, Video TikTok...)
- Bouton "Telecharger" sur chaque carte

**Pagination 1 > 2 > 3 >...**
- 20 resultats par page, navigation par numero de page + bouton ">"

**Recherche multi-plateformes**
- Nouvelle source "Tout (multi-plateformes)" : interroge YouTube, SoundCloud, Dailymotion et TikTok en meme temps
- Une source en panne n'empeche pas les autres de repondre

## Installation

1. Telechargez le ZIP, extrayez tout
2. Double-cliquez sur Setup_Johnson_Download.exe
3. Cochez vos options, c'est installe !

Ou en mode portable : double-cliquez directement sur Johnson_Download.exe.

## Soutenir

Projet 100% gratuit. Un don MVola (034 37 371 79) ou PayPal fait vraiment plaisir !
https://github.com/jonhsongabriel/johnson-download
"@

# Recuperer la release existante v2.1 et la mettre a jour en v2.2
$rel = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/tags/v2.1" -Headers $headers
$releaseId = $rel.id

# Changer le tag en v2.2 + maj du texte
$patch = [PSCustomObject]@{
    tag_name = "v2.2"
    name     = "Johnson Download v2.2 - Grandes cartes + Pagination + Multi-plateformes"
    body     = $notes
} | ConvertTo-Json
$json = [Text.Encoding]::UTF8.GetBytes($patch)
$r = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/$releaseId" `
    -Method Patch -Headers $headers -Body $json -ContentType "application/json"
Write-Output ("Release mise a jour : " + $r.html_url)

# Supprimer les anciens assets
foreach ($a in $rel.assets) {
    Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/assets/$($a.id)" `
        -Method Delete -Headers $headers
    Write-Output ("Ancien asset supprime : " + $a.name)
}

# Uploader les nouveaux
$files = @(
    "d:\logiciel de telechangement\dist\Johnson-Download-v2.2.zip",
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
    $url = "https://uploads.github.com/repos/$repo/releases/$releaseId/assets?name=$name"
    $bytes = [IO.File]::ReadAllBytes($f)
    $mb = [math]::Round($bytes.Length/1MB, 1)
    Write-Output ("Upload de " + $name + " (" + $mb + " Mo)...")
    $up = Invoke-RestMethod -Uri $url -Method Post -Headers $uploadHeaders -Body $bytes
    Write-Output ("  OK -> " + $up.browser_download_url)
}
Write-Output "TERMINE"
