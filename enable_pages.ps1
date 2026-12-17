$ErrorActionPreference = "Stop"
$user = "jonhsongabriel"
Set-Location "d:\logiciel de telechangement"
[IO.File]::WriteAllText("$env:TEMP\gcred.txt", "protocol=https`nhost=github.com`n")
$cred = cmd /c "git credential fill < %TEMP%\gcred.txt"
$tok = ($cred | Where-Object { $_ -like "password=*" }) -replace "password=", ""
$headers = @{
    "Authorization" = "token $tok"
    "Accept"        = "application/vnd.github.v3+json"
    "User-Agent"    = "pages-script"
}

# Activer GitHub Pages depuis le dossier /site de la branche main
$body = @{
    source = @{
        branch = "main"
        path   = "/site"
    }
} | ConvertTo-Json -Depth 5

try {
    $r = Invoke-RestMethod -Uri "https://api.github.com/repos/$user/johnson-download/pages" `
        -Method Post -Headers $headers -Body $body -ContentType "application/json"
    Write-Output ("Pages active : " + $r.html_url)
} catch {
    $msg = $_.ErrorDetails.Message
    if ($msg -like "*already exists*") {
        Write-Output "Pages deja active - mise a jour de la source..."
        $r = Invoke-RestMethod -Uri "https://api.github.com/repos/$user/johnson-download/pages" -Headers $headers
        Write-Output ("Site en ligne : " + $r.html_url)
    } else {
        Write-Output "Erreur: $msg"
    }
}
