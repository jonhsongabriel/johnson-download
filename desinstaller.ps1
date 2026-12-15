# Désinstallation de Johnson Download (fenêtre simple, aucune fenêtre noire)
Add-Type -AssemblyName System.Windows.Forms
$AppName = "Johnson Download"
$Dest = $PSScriptRoot

$r = [System.Windows.Forms.MessageBox]::Show(
    "Voulez-vous désinstaller $AppName ?`n`nVos fichiers téléchargés ne seront pas supprimés.",
    $AppName, "YesNo", "Question")
if ($r -ne "Yes") { exit 0 }

foreach ($folder in @("Desktop", "Programs")) {
    $lnk = Join-Path ([Environment]::GetFolderPath($folder)) "Johnson Download.lnk"
    Remove-Item $lnk -Force -ErrorAction SilentlyContinue
}
Remove-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\JohnsonDownload" -Recurse -Force -ErrorAction SilentlyContinue

# Le dossier est supprimé quelques secondes après la fermeture de ce programme
Start-Process -FilePath "cmd.exe" -ArgumentList "/c timeout /t 3 /nobreak >nul & rmdir /s /q `"$Dest`"" -WindowStyle Hidden

[void][System.Windows.Forms.MessageBox]::Show("$AppName a été désinstallé.", $AppName, "OK", "Information")
