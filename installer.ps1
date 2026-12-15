# Assistant d'installation graphique de Johnson Download (aucune fenêtre noire)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$AppName    = "Johnson Download"
$AppVersion = "2.0.0"
$Src        = $PSScriptRoot
$Dest       = Join-Path $env:LOCALAPPDATA "Johnson Download"
$PythonUrl  = "https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe"
$FfmpegUrl  = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

$script:Installing = $false
$script:Done       = $false
$script:PythonExe  = $null
$script:PywPath    = $null

function Show-Msg([string]$text, [string]$icon = "Information") {
    [void][System.Windows.Forms.MessageBox]::Show($text, $AppName, "OK", $icon)
}

# ---------------------------------------------------------------- Python
function Test-PythonOk([string]$exe) {
    if (-not $exe -or -not (Test-Path $exe)) { return $false }
    try {
        & $exe -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" 2>$null
        return ($LASTEXITCODE -eq 0)
    } catch { return $false }
}

function Find-Python {
    $cands = New-Object System.Collections.ArrayList
    try {
        $r = (& py -3 -c "import sys;print(sys.executable)" 2>$null) | Select-Object -First 1
        if ($r) { [void]$cands.Add([string]$r) }
    } catch {}
    try {
        foreach ($c in @(Get-Command python -All -ErrorAction SilentlyContinue)) {
            if ($c.Source -and ($c.Source -notmatch "WindowsApps")) { [void]$cands.Add($c.Source) }
        }
    } catch {}
    foreach ($pattern in @("$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe", "$env:ProgramFiles\Python3*\python.exe")) {
        foreach ($f in @(Get-ChildItem $pattern -ErrorAction SilentlyContinue | Sort-Object FullName -Descending)) {
            [void]$cands.Add($f.FullName)
        }
    }
    foreach ($c in $cands) { if (Test-PythonOk $c) { return $c } }
    return $null
}

# ---------------------------------------------------------------- Outils UI
function Pump { [System.Windows.Forms.Application]::DoEvents() }

function Set-Status([string]$text, [int]$pct = -1) {
    $lblStatus.Text = $text
    if ($pct -ge 0) { $pb.Style = "Continuous"; $pb.Value = [Math]::Min(100, $pct) }
    Pump
}

function Set-Busy([string]$text) {
    $lblStatus.Text = $text
    $pb.Style = "Marquee"
    Pump
}

function Wait-Proc($p) {
    $null = $p.Handle
    while (-not $p.HasExited) { Pump; Start-Sleep -Milliseconds 80 }
}

function Get-FileUI([string]$url, [string]$out) {
    $wc = New-Object System.Net.WebClient
    try {
        $task = $wc.DownloadFileTaskAsync($url, $out)
        while (-not $task.IsCompleted) { Pump; Start-Sleep -Milliseconds 80 }
        if ($task.IsFaulted) { throw $task.Exception.InnerException }
    } finally { $wc.Dispose() }
}

function New-Shortcut([string]$lnkPath, [string]$target, [string]$arguments, [string]$workDir, [string]$icon) {
    $ws = New-Object -ComObject WScript.Shell
    $s = $ws.CreateShortcut($lnkPath)
    $s.TargetPath = $target
    $s.Arguments = $arguments
    $s.WorkingDirectory = $workDir
    $s.IconLocation = $icon
    $s.Description = $AppName
    $s.Save()
}

# ---------------------------------------------------------------- Installation
function Do-Install {
    $script:Installing = $true
    $btnInstall.Enabled = $false
    $btnCancel.Enabled = $false
    foreach ($c in @($chkDesktop, $chkStart, $chkFfmpeg)) { $c.Enabled = $false }
    $tmp = Join-Path $env:TEMP "jd_setup"
    $warning = $null
    try {
        if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue }
        New-Item -ItemType Directory -Force -Path $tmp | Out-Null

        # 1. Python
        $py = $script:PythonExe
        if (-not $py) {
            Set-Busy "Téléchargement de Python..."
            $pyInst = Join-Path $tmp "python-installer.exe"
            Get-FileUI $PythonUrl $pyInst
            Set-Busy "Installation de Python (quelques minutes)..."
            $p = Start-Process -FilePath $pyInst -ArgumentList @("/quiet", "InstallAllUsers=0", "PrependPath=1", "Include_launcher=1", "Include_test=0") -PassThru
            Wait-Proc $p
            $py = Find-Python
            if (-not $py) { throw "Python n'a pas pu être installé automatiquement.`nInstallez-le depuis python.org (cochez 'Add python.exe to PATH'), puis relancez l'installation." }
        }

        # 2. Copie des fichiers
        Set-Busy "Copie des fichiers..."
        $roboArgs = "`"$Src`" `"$Dest`" /E /XD .git __pycache__ /XF installer.ps1 `"Installer Johnson Download.vbs`" /NFL /NDL /NJH /NJS /NP"
        $p = Start-Process -FilePath "robocopy.exe" -ArgumentList $roboArgs -WindowStyle Hidden -PassThru
        Wait-Proc $p
        if ($p.ExitCode -ge 8) { throw "La copie des fichiers a échoué (code $($p.ExitCode))." }

        # 3. Composants Python (yt-dlp, requests)
        Set-Busy "Installation des composants (internet requis)..."
        $log = Join-Path $tmp "pip.log"
        $pipArgs = @("-m", "pip", "install", "--disable-pip-version-check", "-r", "`"$Dest\requirements.txt`"")
        $p = Start-Process -FilePath $py -ArgumentList $pipArgs -WindowStyle Hidden -PassThru -RedirectStandardOutput $log -RedirectStandardError "$log.err"
        Wait-Proc $p
        if ($p.ExitCode -ne 0) {
            $tail = (Get-Content "$log.err" -Tail 4 -ErrorAction SilentlyContinue) -join "`n"
            throw "L'installation des composants a échoué. Vérifiez votre connexion Internet.`n`n$tail"
        }

        # 4. Raccourcis
        Set-Status "Création des raccourcis..." 80
        $pyw = Join-Path (Split-Path $py) "pythonw.exe"
        if (-not (Test-Path $pyw)) { $pyw = $py }
        $script:PywPath = $pyw
        $appScript = Join-Path $Dest "johnson_download.py"
        $icon = Join-Path $Dest "assets\johnson.ico"
        $scriptArg = "`"$appScript`""
        if ($chkDesktop.Checked) {
            New-Shortcut (Join-Path ([Environment]::GetFolderPath("Desktop")) "Johnson Download.lnk") $pyw $scriptArg $Dest $icon
        }
        if ($chkStart.Checked) {
            New-Shortcut (Join-Path ([Environment]::GetFolderPath("Programs")) "Johnson Download.lnk") $pyw $scriptArg $Dest $icon
        }

        # 5. Entrée « Applications » de Windows (désinstallation)
        $key = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\JohnsonDownload"
        New-Item -Path $key -Force | Out-Null
        Set-ItemProperty -Path $key -Name "DisplayName" -Value $AppName
        Set-ItemProperty -Path $key -Name "DisplayVersion" -Value $AppVersion
        Set-ItemProperty -Path $key -Name "Publisher" -Value "Jonhson"
        Set-ItemProperty -Path $key -Name "InstallLocation" -Value $Dest
        Set-ItemProperty -Path $key -Name "DisplayIcon" -Value $icon
        Set-ItemProperty -Path $key -Name "UninstallString" -Value ("wscript.exe `"" + (Join-Path $Dest "Desinstaller.vbs") + "`"")
        Set-ItemProperty -Path $key -Name "NoModify" -Value 1 -Type DWord
        Set-ItemProperty -Path $key -Name "NoRepair" -Value 1 -Type DWord

        # 6. FFmpeg (facultatif : un échec n'annule pas l'installation)
        if ($chkFfmpeg.Checked) {
            try {
                Set-Busy "Téléchargement de FFmpeg (environ 80 Mo)..."
                $zip = Join-Path $tmp "ffmpeg.zip"
                Get-FileUI $FfmpegUrl $zip
                Set-Busy "Installation de FFmpeg..."
                $ex = Join-Path $tmp "ffmpeg"
                Expand-Archive -Path $zip -DestinationPath $ex -Force
                $exe = Get-ChildItem -Path $ex -Recurse -Filter ffmpeg.exe | Select-Object -First 1
                if (-not $exe) { throw "ffmpeg.exe introuvable dans l'archive." }
                New-Item -ItemType Directory -Force -Path (Join-Path $Dest "ffmpeg_bin") | Out-Null
                Copy-Item $exe.FullName (Join-Path $Dest "ffmpeg_bin\ffmpeg.exe") -Force
            } catch {
                $warning = "FFmpeg n'a pas pu être installé ($($_.Exception.Message)). L'application fonctionne, mais sans conversion MP3."
            }
        }

        Set-Status "✔ Installation terminée !" 100
        $script:Done = $true
        $btnInstall.Text = "Terminer"
        $btnInstall.Enabled = $true
        if ($warning) { Show-Msg $warning "Warning" }
    } catch {
        $pb.Style = "Continuous"; $pb.Value = 0
        $lblStatus.Text = "L'installation a échoué."
        Show-Msg ("L'installation a échoué :`n`n" + $_.Exception.Message) "Error"
        $btnInstall.Enabled = $true
        $btnCancel.Enabled = $true
        foreach ($c in @($chkDesktop, $chkStart, $chkFfmpeg)) { $c.Enabled = $true }
    } finally {
        $script:Installing = $false
        Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
    }
}

# ---------------------------------------------------------------- Fenêtre
try {
    if (-not (Test-Path (Join-Path $Src "johnson_download.py"))) {
        Show-Msg "Les fichiers de l'application sont introuvables.`nExtrayez d'abord TOUT le dossier du ZIP (clic droit > Extraire tout), puis relancez l'installation." "Warning"
        exit 1
    }

    $script:PythonExe = Find-Python

    $form = New-Object System.Windows.Forms.Form
    $form.Text = "Installation de $AppName"
    $form.ClientSize = New-Object System.Drawing.Size(540, 470)
    $form.StartPosition = "CenterScreen"
    $form.FormBorderStyle = "FixedDialog"
    $form.MaximizeBox = $false
    $form.MinimizeBox = $true
    $form.Font = New-Object System.Drawing.Font("Segoe UI", 9.5)

    $iconPng = Join-Path $Src "assets\gj-menu-icon.png"
    if (Test-Path $iconPng) {
        $pic = New-Object System.Windows.Forms.PictureBox
        $pic.Image = [System.Drawing.Image]::FromFile($iconPng)
        $pic.SizeMode = "Zoom"
        $pic.Location = New-Object System.Drawing.Point(22, 18)
        $pic.Size = New-Object System.Drawing.Size(52, 52)
        $form.Controls.Add($pic)
    }

    $lblTitle = New-Object System.Windows.Forms.Label
    $lblTitle.Text = $AppName
    $lblTitle.Font = New-Object System.Drawing.Font("Segoe UI", 18, [System.Drawing.FontStyle]::Bold)
    $lblTitle.ForeColor = [System.Drawing.Color]::FromArgb(79, 124, 255)
    $lblTitle.Location = New-Object System.Drawing.Point(86, 14)
    $lblTitle.AutoSize = $true
    $form.Controls.Add($lblTitle)

    $lblSub = New-Object System.Windows.Forms.Label
    $lblSub.Text = "Assistant d'installation - version $AppVersion"
    $lblSub.ForeColor = [System.Drawing.Color]::Gray
    $lblSub.Location = New-Object System.Drawing.Point(89, 48)
    $lblSub.AutoSize = $true
    $form.Controls.Add($lblSub)

    $lblInfo = New-Object System.Windows.Forms.Label
    $lblInfo.Text = "Cochez les options souhaitées, puis cliquez sur « Installer »."
    $lblInfo.Location = New-Object System.Drawing.Point(22, 92)
    $lblInfo.Size = New-Object System.Drawing.Size(500, 22)
    $form.Controls.Add($lblInfo)

    function New-Check([string]$text, [int]$y, [int]$h = 26) {
        $c = New-Object System.Windows.Forms.CheckBox
        $c.Text = $text
        $c.Checked = $true
        $c.Location = New-Object System.Drawing.Point(26, $y)
        $c.Size = New-Object System.Drawing.Size(490, $h)
        $form.Controls.Add($c)
        return $c
    }

    $chkDesktop = New-Check "Créer un raccourci sur le Bureau" 124
    $chkStart   = New-Check "Ajouter Johnson Download au menu Démarrer" 154
    $chkFfmpeg  = New-Check "Installer FFmpeg (nécessaire pour le MP3 et la meilleure qualité vidéo, environ 80 Mo)" 184 44
    $chkFfmpeg.TextAlign = "TopLeft"

    if ($script:PythonExe) {
        $lblPy = New-Object System.Windows.Forms.Label
        $lblPy.Text = "✔ Python est déjà installé sur cet ordinateur."
        $lblPy.ForeColor = [System.Drawing.Color]::FromArgb(30, 140, 70)
        $lblPy.Location = New-Object System.Drawing.Point(30, 236)
        $lblPy.Size = New-Object System.Drawing.Size(490, 24)
        $form.Controls.Add($lblPy)
    } else {
        $chkPy = New-Check "Installer Python (obligatoire, environ 25 Mo)" 232
        $chkPy.Enabled = $false
    }

    $chkLaunch = New-Check "Lancer Johnson Download à la fin de l'installation" 266

    $lblDest = New-Object System.Windows.Forms.Label
    $lblDest.Text = "Dossier d'installation : $Dest"
    $lblDest.ForeColor = [System.Drawing.Color]::Gray
    $lblDest.Font = New-Object System.Drawing.Font("Segoe UI", 8.5)
    $lblDest.Location = New-Object System.Drawing.Point(26, 308)
    $lblDest.Size = New-Object System.Drawing.Size(490, 20)
    $form.Controls.Add($lblDest)

    $pb = New-Object System.Windows.Forms.ProgressBar
    $pb.Location = New-Object System.Drawing.Point(26, 344)
    $pb.Size = New-Object System.Drawing.Size(488, 20)
    $form.Controls.Add($pb)

    $lblStatus = New-Object System.Windows.Forms.Label
    $lblStatus.Text = "Prêt à installer."
    $lblStatus.Location = New-Object System.Drawing.Point(26, 372)
    $lblStatus.Size = New-Object System.Drawing.Size(488, 24)
    $form.Controls.Add($lblStatus)

    $btnInstall = New-Object System.Windows.Forms.Button
    $btnInstall.Text = "Installer"
    $btnInstall.Font = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
    $btnInstall.Location = New-Object System.Drawing.Point(300, 418)
    $btnInstall.Size = New-Object System.Drawing.Size(120, 36)
    $form.Controls.Add($btnInstall)

    $btnCancel = New-Object System.Windows.Forms.Button
    $btnCancel.Text = "Annuler"
    $btnCancel.Location = New-Object System.Drawing.Point(430, 418)
    $btnCancel.Size = New-Object System.Drawing.Size(84, 36)
    $form.Controls.Add($btnCancel)
    $form.CancelButton = $btnCancel
    $form.AcceptButton = $btnInstall

    $btnCancel.Add_Click({ $form.Close() })
    $btnInstall.Add_Click({
        if ($script:Done) {
            if ($chkLaunch.Checked -and $script:PywPath) {
                Start-Process -FilePath $script:PywPath -ArgumentList ("`"" + (Join-Path $Dest "johnson_download.py") + "`"") -WorkingDirectory $Dest
            }
            $form.Close()
        } else {
            Do-Install
        }
    })
    $form.Add_FormClosing({ param($s, $e) if ($script:Installing) { $e.Cancel = $true } })

    [void]$form.ShowDialog()
} catch {
    Show-Msg ("Erreur inattendue :`n`n" + $_.Exception.Message) "Error"
}
