' Lance l'assistant d'installation graphique (sans fenetre noire)
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
ps1 = dir & "\installer.ps1"
If Not fso.FileExists(ps1) Then
    MsgBox "Veuillez d'abord extraire (dezipper) TOUT le dossier," & vbCrLf & "puis relancez l'installation.", 48, "Johnson Download"
    WScript.Quit
End If
sh.Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & ps1 & """", 0, False
