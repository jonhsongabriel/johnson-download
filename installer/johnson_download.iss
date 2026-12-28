; Johnson Download - installateur Windows (Inno Setup 6)
; Compile automatiquement par GitHub Actions (.github/workflows/release.yml).
; Aucune fenetre noire : assistant graphique avec cases a cocher.

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define AppName "Johnson Download"
#define AppExe "Johnson Download.exe"

[Setup]
AppId={{FEA34431-3B25-4517-B4ED-27F013DCB933}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Jonhson Ratsimbaherison
AppPublisherURL=https://github.com/jonhsongabriel/johnson-download
AppSupportURL=https://github.com/jonhsongabriel/johnson-download/issues
AppUpdatesURL=https://github.com/jonhsongabriel/johnson-download/releases
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
OutputDir=..\dist
OutputBaseFilename=Johnson-Download-Setup
SetupIconFile=..\assets\johnson.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
LicenseFile=..\LICENSE
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le Bureau"; GroupDescription: "Raccourcis :"
Name: "startmenuicon"; Description: "Ajouter Johnson Download au menu Démarrer"; GroupDescription: "Raccourcis :"
Name: "startup"; Description: "Lancer Johnson Download au démarrage de Windows"; GroupDescription: "Options :"; Flags: unchecked

[Files]
Source: "..\dist\{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\docs\page-pro.html"; DestDir: "{app}\docs"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: desktopicon
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; Tasks: startmenuicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "JohnsonDownload"; ValueData: """{app}\{#AppExe}"""; Flags: uninsdeletevalue; Tasks: startup

[Run]
Filename: "{app}\{#AppExe}"; Description: "Lancer Johnson Download"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if (CurUninstallStep = usPostUninstall) and (not UninstallSilent) then
  begin
    if MsgBox('Voulez-vous aussi supprimer votre historique et vos règles d''automatisation ?' + #13#10 +
              '(Vos fichiers téléchargés ne sont jamais supprimés.)',
              mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
      DelTree(ExpandConstant('{userappdata}\JohnsonDownload'), True, True, True);
  end;
end;
