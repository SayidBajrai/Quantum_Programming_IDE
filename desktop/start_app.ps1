$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$script:exitCode = 0
$script:cancelled = $false
$script:allowClose = $false
$script:mutexHeld = $false
$script:ownsServer = $false
$script:launchedBrowser = $false
$script:serverDied = $false
$script:pyProc = $null
$script:job = [IntPtr]::Zero
$script:splash = $null
$script:statusLabel = $null
$script:quantaTray = $null
$script:quantaTrayIcon = $null
$script:logFile = $null
$script:mutex = $null

$Port = 5010
$Url = "http://127.0.0.1:$Port/home"
$ProfileMarker = 'QuantaStudio\browser-profile'

function Write-Log([string]$Message) {
    if (-not $script:logFile) { return }
    $line = '{0:yyyy-MM-dd HH:mm:ss}  {1}' -f (Get-Date), $Message
    Add-Content -LiteralPath $script:logFile -Value $line -Encoding UTF8
}

function Show-QuantaMessage([string]$Message, [string]$IconName) {
    $icon = [System.Windows.Forms.MessageBoxIcon]::Information
    if ($IconName -eq 'Error') { $icon = [System.Windows.Forms.MessageBoxIcon]::Error }
    [System.Windows.Forms.MessageBox]::Show(
        $Message,
        'Quanta Studio',
        [System.Windows.Forms.MessageBoxButtons]::OK,
        $icon
    ) | Out-Null
}

function Close-Splash {
    if ($script:splash -and -not $script:splash.IsDisposed) {
        $script:allowClose = $true
        try { $script:splash.Close() } catch {}
        try { $script:splash.Dispose() } catch {}
    }
    $script:splash = $null
}

function Set-Status([string]$Text) {
    if ($script:statusLabel -and $script:statusLabel.Text -ne $Text) {
        $script:statusLabel.Text = $Text
    }
    [System.Windows.Forms.Application]::DoEvents()
}

function New-QuantaMark([int]$Size) {
    $bmp = New-Object System.Drawing.Bitmap $Size, $Size
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.Clear([System.Drawing.Color]::FromArgb(21, 21, 21))
    $color = [System.Drawing.Color]::FromArgb(52, 211, 153)
    $pen = New-Object System.Drawing.Pen $color, ([Math]::Max(2.0, $Size / 16.0))
    $pen.StartCap = [System.Drawing.Drawing2D.LineCap]::Round
    $pen.EndCap = [System.Drawing.Drawing2D.LineCap]::Round
    $pad = $Size * 0.16
    $g.DrawEllipse($pen, $pad, ($Size * 0.30), ($Size - (2 * $pad)), ($Size * 0.40))
    $g.DrawEllipse($pen, ($Size * 0.30), $pad, ($Size * 0.40), ($Size - (2 * $pad)))
    $brush = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(48, 48, 48))
    $radius = [Math]::Max(2.0, $Size * 0.07)
    $g.FillEllipse($brush, (($Size - $radius) / 2), (($Size - $radius) / 2), $radius, $radius)
    $pen.Dispose()
    $brush.Dispose()
    $g.Dispose()
    return $bmp
}

function Show-Splash([string]$IconPath = '') {
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing
    [System.Windows.Forms.Application]::EnableVisualStyles()

    $form = New-Object System.Windows.Forms.Form
    $form.Text = 'Quanta Studio'
    $form.FormBorderStyle = [System.Windows.Forms.FormBorderStyle]::None
    $form.StartPosition = [System.Windows.Forms.FormStartPosition]::CenterScreen
    $form.ClientSize = New-Object System.Drawing.Size 480, 196
    $form.BackColor = [System.Drawing.Color]::FromArgb(21, 21, 21)
    $form.ForeColor = [System.Drawing.Color]::White
    $form.ShowInTaskbar = $true
    $form.TopMost = $true
    $form.KeyPreview = $true
    $form.Font = New-Object System.Drawing.Font('Segoe UI', 9)

    $formIcon = $null
    if ($IconPath -and (Test-Path -LiteralPath $IconPath)) {
        try { $formIcon = New-Object System.Drawing.Icon ($IconPath) } catch { $formIcon = $null }
    }
    if ($formIcon) {
        $form.Icon = $formIcon
    } else {
        $mark = New-QuantaMark 64
        $iconHandle = $mark.GetHicon()
        $form.Icon = [System.Drawing.Icon]::FromHandle($iconHandle)
    }

    $form.Add_Paint({
        param($sender, $e)
        $bounds = New-Object System.Drawing.Rectangle 0, 0, ($sender.Width - 1), ($sender.Height - 1)
        $border = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(48, 48, 48))
        $accent = New-Object System.Drawing.SolidBrush ([System.Drawing.Color]::FromArgb(52, 211, 153))
        $e.Graphics.DrawRectangle($border, $bounds)
        $e.Graphics.FillRectangle($accent, 0, 0, $sender.Width, 3)
        $border.Dispose()
        $accent.Dispose()
    })

    $picture = New-Object System.Windows.Forms.PictureBox
    $picture.SizeMode = 'CenterImage'
    $picture.BackColor = $form.BackColor
    $picture.Bounds = New-Object System.Drawing.Rectangle 28, 36, 48, 48
    $markImage = $null
    if ($IconPath -and (Test-Path -LiteralPath $IconPath)) {
        try {
            $splashIcon = New-Object System.Drawing.Icon ($IconPath, 48, 48)
            $markImage = $splashIcon.ToBitmap()
        } catch {
            $markImage = $null
        }
    }
    if (-not $markImage) { $markImage = New-QuantaMark 48 }
    $picture.Image = $markImage
    $form.Controls.Add($picture)

    $title = New-Object System.Windows.Forms.Label
    $title.Text = 'Quanta Studio'
    $title.Font = New-Object System.Drawing.Font('Segoe UI', 20, [System.Drawing.FontStyle]::Regular)
    $title.ForeColor = [System.Drawing.Color]::White
    $title.BackColor = $form.BackColor
    $title.Bounds = New-Object System.Drawing.Rectangle 88, 32, 360, 38
    $form.Controls.Add($title)

    $subtitle = New-Object System.Windows.Forms.Label
    $subtitle.Text = 'Professional Quantum IDE'
    $subtitle.Font = New-Object System.Drawing.Font('Segoe UI', 9)
    $subtitle.ForeColor = [System.Drawing.Color]::FromArgb(148, 163, 184)
    $subtitle.BackColor = $form.BackColor
    $subtitle.Bounds = New-Object System.Drawing.Rectangle 90, 74, 360, 20
    $form.Controls.Add($subtitle)

    $status = New-Object System.Windows.Forms.Label
    $status.Text = 'Preparing workspace'
    $status.Font = New-Object System.Drawing.Font('Segoe UI', 9)
    $status.ForeColor = [System.Drawing.Color]::FromArgb(110, 231, 183)
    $status.BackColor = $form.BackColor
    $status.Bounds = New-Object System.Drawing.Rectangle 28, 122, 360, 22
    $form.Controls.Add($status)
    $script:statusLabel = $status

    $hint = New-Object System.Windows.Forms.Label
    $hint.Text = 'Esc to cancel'
    $hint.Font = New-Object System.Drawing.Font('Segoe UI', 8)
    $hint.ForeColor = [System.Drawing.Color]::FromArgb(100, 116, 139)
    $hint.BackColor = $form.BackColor
    $hint.AutoSize = $true
    $hint.Location = New-Object System.Drawing.Point 392, 126
    $form.Controls.Add($hint)

    $bar = New-Object System.Windows.Forms.ProgressBar
    $bar.Style = [System.Windows.Forms.ProgressBarStyle]::Marquee
    $bar.MarqueeAnimationSpeed = 18
    $bar.Bounds = New-Object System.Drawing.Rectangle 28, 160, 424, 8
    $form.Controls.Add($bar)

    $form.Add_KeyDown({
        if ($_.KeyCode -eq [System.Windows.Forms.Keys]::Escape) {
            $script:splash.Close()
        }
    })
    $form.Add_FormClosing({
        if (-not $script:allowClose) { $script:cancelled = $true }
    })

    $script:splash = $form
    $form.Show()
    [System.Windows.Forms.Application]::DoEvents()
}

function Get-PortPids([int]$ListenPort) {
    $found = New-Object System.Collections.Generic.List[int]
    $pattern = ':{0}\s' -f $ListenPort
    $rows = netstat -ano -p tcp
    foreach ($row in $rows) {
        if ($row -notmatch 'LISTENING') { continue }
        if ($row -notmatch $pattern) { continue }
        $parts = @($row -split '\s+' | Where-Object { $_ -ne '' })
        $procId = 0
        if ([int]::TryParse([string]$parts[-1], [ref]$procId)) {
            if (-not $found.Contains($procId)) { [void]$found.Add($procId) }
        }
    }
    return @($found)
}

function Test-QuantaReady {
    try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri $Url -TimeoutSec 3
        return ($response.StatusCode -eq 200 -and [string]$response.Content -match 'Quanta Studio')
    } catch {
        return $false
    }
}

function Get-ProfileProcesses {
    param([switch]$MainOnly)
    $rows = Get-CimInstance Win32_Process | Where-Object {
        $_.Name -match '^(msedge|chrome)\.exe$' -and
        $_.CommandLine -and
        $_.CommandLine.Contains($ProfileMarker)
    }
    if ($MainOnly) {
        $rows = $rows | Where-Object { $_.CommandLine -notlike '*--type=*' }
    }
    return @($rows)
}

function Get-QuantaWindow {
    return Get-Process msedge, chrome -ErrorAction SilentlyContinue |
        Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like 'Quanta Studio*' } |
        Select-Object -First 1
}

function Focus-QuantaWindow {
    $target = Get-QuantaWindow
    if (-not $target) {
        $target = Get-Process powershell, pwsh, QuantaStudio -ErrorAction SilentlyContinue |
            Where-Object { $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -like 'Quanta Studio*' } |
            Select-Object -First 1
    }
    if (-not $target) { return $false }
    [QuantaNative]::ForceForeground($target.MainWindowHandle)
    return $true
}

function Install-QuantaShortcut([string]$Root, [string]$IconPath) {
    if ($env:QUANTA_NO_SHORTCUT -eq '1') { return }
    try {
        $programs = [Environment]::GetFolderPath('Programs')
        if (-not $programs) { return }
        $exe = Join-Path $Root 'QuantaStudio.exe'
        $bat = Join-Path $Root 'start_app.bat'
        $target = $null
        if (Test-Path -LiteralPath $exe) { $target = $exe }
        elseif (Test-Path -LiteralPath $bat) { $target = $bat }
        if (-not $target) { return }
        $linkPath = Join-Path $programs 'Quanta Studio.lnk'
        $shell = New-Object -ComObject WScript.Shell
        $shortcut = $shell.CreateShortcut($linkPath)
        $shortcut.TargetPath = $target
        $shortcut.WorkingDirectory = $Root
        $shortcut.Description = 'Quanta Studio - quantum programming IDE'
        $shortcut.WindowStyle = 7
        if ($IconPath -and (Test-Path -LiteralPath $IconPath)) {
            $shortcut.IconLocation = "$IconPath,0"
        }
        $shortcut.Save()
        Write-Log ("Start menu shortcut: " + $linkPath)
    } catch {
        Write-Log ("Start menu shortcut failed: " + $_.Exception.Message)
    }
}

function Initialize-BrowserProfile([string]$ProfileDir) {
    $defaultDir = Join-Path $ProfileDir 'Default'
    New-Item -ItemType Directory -Force -Path $defaultDir | Out-Null
    $firstRun = Join-Path $ProfileDir 'First Run'
    if (-not (Test-Path -LiteralPath $firstRun)) {
        New-Item -ItemType File -Path $firstRun | Out-Null
    }
    $prefsPath = Join-Path $defaultDir 'Preferences'
    if (-not (Test-Path -LiteralPath $prefsPath)) {
        $prefs = @{
            browser = @{ has_seen_welcome_page = $true }
            distribution = @{
                skip_first_run_ui = $true
                suppress_first_run_bubble = $true
                do_not_create_desktop_shortcut = $true
                do_not_create_quick_launch_shortcut = $true
                do_not_launch_chrome = $true
                do_not_register_for_update_launch = $true
            }
            sync_promo = @{ show_on_first_run_allowed = $false; user_skipped = $true }
            profile = @{ exit_type = 'Normal'; exited_cleanly = $true }
        } | ConvertTo-Json -Depth 6
        Set-Content -LiteralPath $prefsPath -Value $prefs -Encoding UTF8
    }
}

function Ensure-WebView2Sdk([string]$AppDataRoot) {
    $sdk = Join-Path $AppDataRoot 'webview2-sdk'
    $core = Join-Path $sdk 'Microsoft.Web.WebView2.Core.dll'
    $winforms = Join-Path $sdk 'Microsoft.Web.WebView2.WinForms.dll'
    $loader = Join-Path $sdk 'WebView2Loader.dll'
    if ((Test-Path -LiteralPath $core) -and (Test-Path -LiteralPath $winforms) -and (Test-Path -LiteralPath $loader)) {
        return $sdk
    }
    New-Item -ItemType Directory -Force -Path $sdk | Out-Null
    $pkg = Join-Path $sdk 'pkg'
    $zip = Join-Path $sdk 'sdk.zip'
    Set-Status 'Downloading window runtime'
    Write-Log 'Downloading the WebView2 SDK.'
    Invoke-WebRequest -UseBasicParsing -Uri 'https://www.nuget.org/api/v2/package/Microsoft.Web.WebView2/1.0.2903.40' -OutFile $zip
    if (Test-Path -LiteralPath $pkg) { Remove-Item -LiteralPath $pkg -Recurse -Force }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $pkg)
    Copy-Item -LiteralPath (Join-Path $pkg 'lib\net462\Microsoft.Web.WebView2.Core.dll') -Destination $core -Force
    Copy-Item -LiteralPath (Join-Path $pkg 'lib\net462\Microsoft.Web.WebView2.WinForms.dll') -Destination $winforms -Force
    Copy-Item -LiteralPath (Join-Path $pkg 'runtimes\win-x64\native\WebView2Loader.dll') -Destination $loader -Force
    Remove-Item -LiteralPath $pkg -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $zip -Force -ErrorAction SilentlyContinue
    return $sdk
}

function Open-QuantaWindow([string]$StartUrl, [string]$UserData, [string]$SdkDir, [string]$IconPath = '') {
    if (-not ('Microsoft.Web.WebView2.WinForms.WebView2' -as [type])) {
        Add-Type -Path (Join-Path $SdkDir 'Microsoft.Web.WebView2.Core.dll')
        Add-Type -Path (Join-Path $SdkDir 'Microsoft.Web.WebView2.WinForms.dll')
    }
    [Microsoft.Web.WebView2.Core.CoreWebView2Environment]::SetLoaderDllFolderPath($SdkDir)

    $area = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea
    $width = [int]($area.Width * 0.88)
    $height = [int]($area.Height * 0.88)
    if ($width -lt 960) { $width = [int]$area.Width }
    if ($height -lt 640) { $height = [int]$area.Height }
    $posX = [int]($area.X + (($area.Width - $width) / 2))
    $posY = [int]($area.Y + (($area.Height - $height) / 2))

    $form = New-Object System.Windows.Forms.Form
    $form.FormBorderStyle = [System.Windows.Forms.FormBorderStyle]::None
    $form.StartPosition = [System.Windows.Forms.FormStartPosition]::Manual
    $form.Bounds = New-Object System.Drawing.Rectangle $posX, $posY, $width, $height
    $form.BackColor = [System.Drawing.Color]::FromArgb(21, 21, 21)
    $form.Text = 'Quanta Studio'
    $form.ShowInTaskbar = $true
    $form.ShowIcon = $true
    $form.MinimumSize = New-Object System.Drawing.Size 960, 640

    if ($IconPath -and (Test-Path -LiteralPath $IconPath)) {
        try {
            $form.Icon = New-Object System.Drawing.Icon ($IconPath)
        } catch {
            Write-Log ("Window icon failed: " + $_.Exception.Message)
        }
    }

    if ($IconPath -and (Test-Path -LiteralPath $IconPath)) {
        try {
            $tray = New-Object System.Windows.Forms.NotifyIcon
            $trayIcon = New-Object System.Drawing.Icon ($IconPath, 16, 16)
            $tray.Icon = $trayIcon
            $tray.Text = 'Quanta Studio'
            $tray.Visible = $true

            $trayMenu = New-Object System.Windows.Forms.ContextMenuStrip
            $openItem = $trayMenu.Items.Add('Open Quanta Studio')
            $openItem.Add_Click({
                $window = $script:quantaForm
                if ($window -and -not $window.IsDisposed) {
                    if ($window.WindowState -eq [System.Windows.Forms.FormWindowState]::Minimized) {
                        $window.WindowState = [System.Windows.Forms.FormWindowState]::Normal
                    }
                    [QuantaNative]::ForceForeground($window.Handle)
                }
            })
            $exitItem = $trayMenu.Items.Add('Exit Quanta Studio')
            $exitItem.Add_Click({
                if ($script:quantaForm -and -not $script:quantaForm.IsDisposed) { $script:quantaForm.Close() }
            })
            $tray.ContextMenuStrip = $trayMenu
            $tray.Add_MouseDoubleClick({
                $window = $script:quantaForm
                if ($window -and -not $window.IsDisposed) {
                    if ($window.WindowState -eq [System.Windows.Forms.FormWindowState]::Minimized) {
                        $window.WindowState = [System.Windows.Forms.FormWindowState]::Normal
                    }
                    [QuantaNative]::ForceForeground($window.Handle)
                }
            })

            $script:quantaTray = $tray
            $script:quantaTrayIcon = $trayIcon
            $form.Add_FormClosed({
                try { $script:quantaTray.Visible = $false } catch {}
                try { $script:quantaTray.Dispose() } catch {}
                try { $script:quantaTrayIcon.Dispose() } catch {}
            })
        } catch {
            Write-Log ("Tray icon failed: " + $_.Exception.Message)
            if ($tray) { try { $tray.Dispose() } catch {} }
        }
    }

    $view = New-Object Microsoft.Web.WebView2.WinForms.WebView2
    $view.Dock = [System.Windows.Forms.DockStyle]::Fill
    $view.DefaultBackgroundColor = $form.BackColor
    $props = New-Object Microsoft.Web.WebView2.WinForms.CoreWebView2CreationProperties
    $props.UserDataFolder = $UserData
    $view.CreationProperties = $props
    $form.Controls.Add($view)
    $script:quantaForm = $form
    $script:quantaView = $view
    $script:quantaUrl = $StartUrl

    $view.add_CoreWebView2InitializationCompleted({
        if (-not $_.IsSuccess) {
            $detail = $_.InitializationException.Message
            Write-Log ("WebView2 failed: " + $detail)
            $script:quantaForm.BeginInvoke([Action]{ $script:quantaForm.Close() }) | Out-Null
            return
        }
        $core = $script:quantaView.CoreWebView2
        $core.Settings.IsStatusBarEnabled = $false
        $core.Settings.AreBrowserAcceleratorKeysEnabled = $true
        $core.add_DocumentTitleChanged({
            $title = $script:quantaView.CoreWebView2.DocumentTitle
            if ($title) { $script:quantaForm.Text = $title }
        })
        $core.Navigate($script:quantaUrl)
        try { [QuantaNative]::AttachResize($script:quantaView.Handle) } catch {}
    })

    $form.Add_Shown({
        $script:quantaView.EnsureCoreWebView2Async($null) | Out-Null
    })

    $timer = New-Object System.Windows.Forms.Timer
    $timer.Interval = 1500
    $timer.Add_Tick({
        if ($script:ownsServer -and $script:pyProc) {
            $gone = $false
            try { $gone = $script:pyProc.HasExited } catch { $gone = $true }
            if ($gone) {
                $script:serverDied = $true
                $timer.Stop()
                $script:quantaForm.Close()
            }
        }
    })
    $timer.Start()
    $form.Add_FormClosed({ $timer.Stop(); $timer.Dispose() })

    Write-Log 'Opening a borderless app window.'
    Close-Splash
    $script:launchedBrowser = $true
    [System.Windows.Forms.Application]::Run($form)
}

function Get-BrowserPath {
    $candidates = @(
        "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
        "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
        "$env:LocalAppData\Microsoft\Edge\Application\msedge.exe",
        "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
        "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
        "$env:LocalAppData\Google\Chrome\Application\chrome.exe"
    )
    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate)) { return $candidate }
    }
    return $null
}

function Quote-CmdArg([string]$Value) {
    if ($Value -match '[\s"]') {
        return '"' + ($Value -replace '"', '\"') + '"'
    }
    return $Value
}

function Stop-ProcessTree([int]$ProcessId) {
    $prev = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        & taskkill.exe /F /T /PID $ProcessId 1>$null 2>$null
    } catch {
    } finally {
        $ErrorActionPreference = $prev
    }
}

function Stop-ProfileBrowsers {
    $rows = @(Get-ProfileProcesses)
    foreach ($row in $rows) {
        Stop-ProcessTree ([int]$row.ProcessId)
    }
}

function Test-OwnedServerCommand([string]$CommandLine) {
    if (-not $CommandLine) { return $false }
    $needle = "port=$Port"
    if ($CommandLine.Contains('app.app.run') -and $CommandLine.Contains($needle)) { return $true }
    if ($CommandLine -match '(?i)QuantaStudio(\.exe)?.*--server') { return $true }
    if ($CommandLine -match '(?i)QuantumIDE\.exe') { return $true }
    return $false
}

function Stop-OwnedServer {
    if (-not $script:ownsServer) { return }
    try {
        $ids = New-Object System.Collections.Generic.List[int]
        $running = $false
        if ($script:pyProc) {
            try { $running = -not $script:pyProc.HasExited } catch { $running = $true }
            if ($running) { [void]$ids.Add([int]$script:pyProc.Id) }
        }
        Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
            Test-OwnedServerCommand ([string]$_.CommandLine)
        } | ForEach-Object {
            if (-not $ids.Contains([int]$_.ProcessId)) { [void]$ids.Add([int]$_.ProcessId) }
        }
        foreach ($procId in $ids) {
            Stop-ProcessTree $procId
        }
        if ($script:pyProc) {
            try { $script:pyProc.WaitForExit(5000) | Out-Null } catch {}
        }
    } catch {
        Write-Log ("Server shutdown warning: " + $_.Exception.Message)
    } finally {
        $script:ownsServer = $false
        if ($script:job -ne [IntPtr]::Zero) {
            try { [QuantaJob]::CloseHandle($script:job) | Out-Null } catch {}
            $script:job = [IntPtr]::Zero
        }
    }
}

function Protect-ServerProcess($Process) {
    if ($script:job -eq [IntPtr]::Zero) {
        $script:job = [QuantaJob]::CreateKillOnCloseJob()
    }
    if ($script:job -eq [IntPtr]::Zero) {
        Write-Log 'Job object was not created. Shutdown still uses taskkill.'
        return
    }
    try {
        $ok = [QuantaJob]::AssignProcessToJobObject($script:job, $Process.Handle)
        if (-not $ok) { Write-Log 'Could not assign the server to the job object.' }
    } catch {
        Write-Log ("Job assign failed: " + $_.Exception.Message)
    }
}

function Get-LogTail([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return '' }
    $lines = @(Get-Content -LiteralPath $Path -Tail 25 -ErrorAction SilentlyContinue)
    return (($lines | Where-Object { $_ -and $_.Trim() -ne '' }) -join "`n")
}

function Start-QuantaServer([string]$Python, [string]$Backend, [string]$LogDir) {
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $outLog = Join-Path $LogDir "server-$stamp.out.log"
    $errLog = Join-Path $LogDir "server-$stamp.err.log"
    New-Item -ItemType File -Path $outLog -Force | Out-Null
    New-Item -ItemType File -Path $errLog -Force | Out-Null
    $pyOut = $outLog.Replace("'", "''")
    $pyErr = $errLog.Replace("'", "''")
    $code = "import sys; sys.stdout=open(r'$pyOut','w',encoding='utf-8',buffering=1); sys.stderr=open(r'$pyErr','w',encoding='utf-8',buffering=1); import app; app.app.run(host='127.0.0.1', port=$Port, debug=False, use_reloader=False, threaded=True)"
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $Python
    $psi.Arguments = "-u -c `"$code`""
    $psi.WorkingDirectory = $Backend
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.EnvironmentVariables['FLASK_DEBUG'] = '0'
    $psi.EnvironmentVariables['FLASK_ENV'] = 'production'
    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi
    [void]$proc.Start()
    Write-Log "Starting server PID $($proc.Id)"
    $script:pyProc = $proc
    $script:ownsServer = $true
    Protect-ServerProcess $script:pyProc
    return @{ Out = $outLog; Err = $errLog }
}

function Start-QuantaFrozenServer([string]$Root, [string]$LogDir) {
    $serverExe = [string]$env:QUANTA_SERVER_EXE
    if (-not $serverExe) {
        $candidate = Join-Path $Root 'QuantaStudio.exe'
        if (Test-Path -LiteralPath $candidate) { $serverExe = $candidate }
    }
    if (-not $serverExe -or -not (Test-Path -LiteralPath $serverExe)) {
        return $null
    }
    $serverArgs = [string]$env:QUANTA_SERVER_ARGS
    if (-not $serverArgs) { $serverArgs = '--server' }

    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $outLog = Join-Path $LogDir "server-$stamp.out.log"
    $errLog = Join-Path $LogDir "server-$stamp.err.log"
    New-Item -ItemType File -Path $outLog -Force | Out-Null
    New-Item -ItemType File -Path $errLog -Force | Out-Null

    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $serverExe
    $psi.Arguments = $serverArgs
    $psi.WorkingDirectory = $Root
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.EnvironmentVariables['FLASK_DEBUG'] = '0'
    $psi.EnvironmentVariables['FLASK_ENV'] = 'production'
    $psi.EnvironmentVariables['QUANTA_SERVER_OUT'] = $outLog
    $psi.EnvironmentVariables['QUANTA_SERVER_ERR'] = $errLog
    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi
    [void]$proc.Start()
    Write-Log "Starting frozen server PID $($proc.Id) ($serverExe $serverArgs)"
    $script:pyProc = $proc
    $script:ownsServer = $true
    Protect-ServerProcess $script:pyProc
    return @{ Out = $outLog; Err = $errLog }
}

function Wait-QuantaServer($Logs, [datetime]$ShownAt) {
    $deadline = (Get-Date).AddSeconds(120)
    while ((Get-Date) -lt $deadline) {
        if ($script:cancelled) { return $false }
        $elapsed = ((Get-Date) - $ShownAt).TotalSeconds
        if ($script:pyProc -and $script:pyProc.HasExited) {
            $detail = Get-LogTail $Logs.Err
            if (-not $detail) { $detail = Get-LogTail $Logs.Out }
            if (-not $detail) { $detail = 'The server exited before it was ready.' }
            throw $detail
        }
        if ($elapsed -ge 12) {
            Set-Status 'Still loading the quantum runtime'
        } elseif ($elapsed -ge 3) {
            Set-Status 'Loading simulator libraries'
        } else {
            Set-Status 'Starting quantum runtime'
        }
        if (Test-QuantaReady) {
            $listen = @(Get-PortPids $Port)
            Write-Log ("Server is ready. Listener PID(s): " + ($listen -join ', '))
            return $true
        }
        Start-Sleep -Milliseconds 150
        [System.Windows.Forms.Application]::DoEvents()
    }
    throw 'The local server did not become ready in time.'
}

try {
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

public class QuantaNative {
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, IntPtr pid);
    [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
    [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint idAttach, uint idAttachTo, bool fAttach);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
    [DllImport("user32.dll")] static extern IntPtr GetAncestor(IntPtr hWnd, uint gaFlags);
    [DllImport("user32.dll")] static extern bool IsZoomed(IntPtr hWnd);
    [DllImport("comctl32.dll", SetLastError = true)] static extern bool SetWindowSubclass(IntPtr hWnd, SubclassProc pfnSubclass, IntPtr uIdSubclass, IntPtr dwRefData);
    [DllImport("comctl32.dll")] static extern IntPtr DefSubclassProc(IntPtr hWnd, uint uMsg, IntPtr wParam, IntPtr lParam);

    delegate IntPtr SubclassProc(IntPtr hWnd, uint uMsg, IntPtr wParam, IntPtr lParam, IntPtr uIdSubclass, IntPtr dwRefData);

    [StructLayout(LayoutKind.Sequential)]
    struct RECT { public int Left, Top, Right, Bottom; }

    static SubclassProc resizeProc;

    static IntPtr ResizeSubclass(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam, IntPtr id, IntPtr data) {
        const int WM_NCHITTEST = 0x0084;
        const int grip = 6;
        if (msg == WM_NCHITTEST) {
            IntPtr root = GetAncestor(hWnd, 2);
            if (root == IntPtr.Zero) root = hWnd;
            if (!IsZoomed(root)) {
                RECT rect;
                if (GetWindowRect(root, out rect)) {
                    long packed = lParam.ToInt64();
                    int x = unchecked((short)(packed & 0xFFFF));
                    int y = unchecked((short)((packed >> 16) & 0xFFFF));
                    bool left = x < rect.Left + grip;
                    bool right = x >= rect.Right - grip;
                    bool top = y < rect.Top + grip;
                    bool bottom = y >= rect.Bottom - grip;
                    int hit = 0;
                    if (top && left) hit = 13;
                    else if (top && right) hit = 14;
                    else if (bottom && left) hit = 16;
                    else if (bottom && right) hit = 17;
                    else if (left) hit = 10;
                    else if (right) hit = 11;
                    else if (top) hit = 12;
                    else if (bottom) hit = 15;
                    if (hit != 0) return new IntPtr(hit);
                }
            }
        }
        return DefSubclassProc(hWnd, msg, wParam, lParam);
    }

    public static void AttachResize(IntPtr hWnd) {
        if (hWnd == IntPtr.Zero) return;
        if (resizeProc == null) resizeProc = ResizeSubclass;
        SetWindowSubclass(hWnd, resizeProc, new IntPtr(0x515354), IntPtr.Zero);
    }

    public static void ForceForeground(IntPtr hWnd) {
        IntPtr foreground = GetForegroundWindow();
        uint foregroundThread = GetWindowThreadProcessId(foreground, IntPtr.Zero);
        uint appThread = GetCurrentThreadId();
        if (foregroundThread != appThread) {
            AttachThreadInput(foregroundThread, appThread, true);
            BringWindowToTop(hWnd);
            ShowWindow(hWnd, 9);
            SetForegroundWindow(hWnd);
            AttachThreadInput(foregroundThread, appThread, false);
        } else {
            ShowWindow(hWnd, 9);
            SetForegroundWindow(hWnd);
        }
    }
}

[StructLayout(LayoutKind.Sequential)]
public struct JOBOBJECT_BASIC_LIMIT_INFORMATION {
    public long PerProcessUserTimeLimit;
    public long PerJobUserTimeLimit;
    public uint LimitFlags;
    public UIntPtr MinimumWorkingSetSize;
    public UIntPtr MaximumWorkingSetSize;
    public uint ActiveProcessLimit;
    public long Affinity;
    public uint PriorityClass;
    public uint SchedulingClass;
}

[StructLayout(LayoutKind.Sequential)]
public struct IO_COUNTERS {
    public ulong ReadOperationCount;
    public ulong WriteOperationCount;
    public ulong OtherOperationCount;
    public ulong ReadTransferCount;
    public ulong WriteTransferCount;
    public ulong OtherTransferCount;
}

[StructLayout(LayoutKind.Sequential)]
public struct JOBOBJECT_EXTENDED_LIMIT_INFORMATION {
    public JOBOBJECT_BASIC_LIMIT_INFORMATION BasicLimitInformation;
    public IO_COUNTERS IoInfo;
    public UIntPtr ProcessMemoryLimit;
    public UIntPtr JobMemoryLimit;
    public UIntPtr PeakProcessMemoryUsed;
    public UIntPtr PeakJobMemoryUsed;
}

public class QuantaJob {
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
    public static extern IntPtr CreateJobObject(IntPtr lpJobAttributes, string lpName);
    [DllImport("kernel32.dll")]
    public static extern bool SetInformationJobObject(IntPtr hJob, int JobObjectInfoClass, IntPtr lpJobObjectInfo, uint cbJobObjectInfoLength);
    [DllImport("kernel32.dll")]
    public static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
    [DllImport("kernel32.dll")]
    public static extern bool CloseHandle(IntPtr hObject);

    public static IntPtr CreateKillOnCloseJob() {
        IntPtr handle = CreateJobObject(IntPtr.Zero, null);
        if (handle == IntPtr.Zero) return IntPtr.Zero;
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION info = new JOBOBJECT_EXTENDED_LIMIT_INFORMATION();
        info.BasicLimitInformation.LimitFlags = 0x2000;
        int length = Marshal.SizeOf(typeof(JOBOBJECT_EXTENDED_LIMIT_INFORMATION));
        IntPtr ptr = Marshal.AllocHGlobal(length);
        try {
            Marshal.StructureToPtr(info, ptr, false);
            if (!SetInformationJobObject(handle, 9, ptr, (uint)length)) {
                CloseHandle(handle);
                return IntPtr.Zero;
            }
        } finally {
            Marshal.FreeHGlobal(ptr);
        }
        return handle;
    }
}
'@

    [QuantaNative]::SetProcessDPIAware() | Out-Null

    $root = [string]$env:QUANTA_ROOT
    if (-not $root) { $root = (Get-Location).Path }
    $root = $root.TrimEnd('\')
    $iconCandidates = @(
        (Join-Path $root 'resources\quanta.ico'),
        (Join-Path $root 'dist\resources\quanta.ico'),
        (Join-Path $root 'frontend\static\favicon.ico')
    )
    $iconPath = $iconCandidates | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
    if (-not $iconPath) { $iconPath = $iconCandidates[0] }
    $appData = Join-Path $env:LOCALAPPDATA 'QuantaStudio'
    $logDir = Join-Path $appData 'logs'
    $profileDir = Join-Path $appData 'browser-profile'
    New-Item -ItemType Directory -Force -Path $logDir | Out-Null
    $script:logFile = Join-Path $logDir 'launcher.log'
    if ((Test-Path -LiteralPath $script:logFile) -and ((Get-Item -LiteralPath $script:logFile).Length -gt 300KB)) {
        Move-Item -LiteralPath $script:logFile -Destination ($script:logFile + '.old') -Force
    }
    Get-ChildItem -LiteralPath $logDir -Filter 'server-*.log' -ErrorAction SilentlyContinue |
        Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-7) } |
        Remove-Item -Force -ErrorAction SilentlyContinue

    Write-Log 'Launcher started.'

    Install-QuantaShortcut $root $iconPath

    $script:mutex = New-Object System.Threading.Mutex($false, 'Local\QuantaStudio.Launcher')
    try {
        $script:mutexHeld = $script:mutex.WaitOne(0)
    } catch [System.Threading.AbandonedMutexException] {
        $script:mutexHeld = $true
    }
    if (-not $script:mutexHeld) {
        Write-Log 'Another launcher is active. Focusing the existing window.'
        if (-not (Focus-QuantaWindow)) {
            Show-QuantaMessage 'Quanta Studio is already starting.' 'Info'
        }
        return
    }

    if (@(Get-ProfileProcesses -MainOnly).Count -gt 0) {
        Write-Log 'App window is already open.'
        Focus-QuantaWindow | Out-Null
        return
    }

    $shownAt = Get-Date
    Show-Splash $iconPath
    Set-Status 'Preparing workspace'

    $runtimeRoots = @(
        "${env:ProgramFiles(x86)}\Microsoft\EdgeWebView\Application",
        "$env:ProgramFiles\Microsoft\EdgeWebView\Application"
    )
    $hasRuntime = $false
    foreach ($runtimeRoot in $runtimeRoots) {
        if ($runtimeRoot -and (Test-Path -LiteralPath $runtimeRoot)) { $hasRuntime = $true; break }
    }
    if (-not $hasRuntime) {
        throw "The Microsoft Edge WebView2 runtime is required.`n`nInstall it from https://developer.microsoft.com/microsoft-edge/webview2/ and start Quanta Studio again."
    }

    $listeners = @(Get-PortPids $Port)
    $logs = $null
    if ($listeners.Count -eq 0) {
        $logs = Start-QuantaFrozenServer $root $logDir
        if (-not $logs) {
            $python = Join-Path $root '.venv\Scripts\pythonw.exe'
            if (-not (Test-Path -LiteralPath $python)) {
                $python = Join-Path $root '.venv\Scripts\python.exe'
            }
            $backend = Join-Path $root 'backend'
            if (-not (Test-Path -LiteralPath $python) -or -not (Test-Path -LiteralPath (Join-Path $backend 'app.py'))) {
                throw "The Python environment was not found.`n`nRun setup.bat in the Quanta Studio folder, then start the app again."
            }
            Set-Status 'Building frontend'
            $ensureFrontend = Join-Path $root 'scripts\ensure_frontend.py'
            if (Test-Path -LiteralPath $ensureFrontend) {
                & $python $ensureFrontend --quiet-ok
                if ($LASTEXITCODE -ne 0) {
                    throw "The TypeScript frontend could not be built.`n`nInstall Node.js 18+ from https://nodejs.org/ and run setup.bat again."
                }
            }
            $logs = Start-QuantaServer $python $backend $logDir
        }
        if (-not (Wait-QuantaServer $logs $shownAt)) { return }
    } else {
        Set-Status 'Connecting to workspace'
        $owner = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $listeners[0])
        $ownerCmd = [string]$owner.CommandLine
        if (Test-OwnedServerCommand $ownerCmd) {
            Write-Log "Adopting server process $($listeners[0])."
            $script:pyProc = Get-Process -Id $listeners[0] -ErrorAction SilentlyContinue
            $script:ownsServer = $true
            if ($script:pyProc) { Protect-ServerProcess $script:pyProc }
        } else {
            Write-Log "Port $Port is already served by PID $($listeners[0]). Attaching without taking ownership."
        }
        $readyDeadline = (Get-Date).AddSeconds(20)
        $ready = $false
        while ((Get-Date) -lt $readyDeadline) {
            if ($script:cancelled) { return }
            if (Test-QuantaReady) { $ready = $true; break }
            Start-Sleep -Milliseconds 150
            [System.Windows.Forms.Application]::DoEvents()
        }
        if (-not $ready) {
            throw "Port $Port is in use, but it is not responding as Quanta Studio."
        }
    }

    if ($script:cancelled) { return }

    $minimum = $shownAt.AddMilliseconds(700)
    while ((Get-Date) -lt $minimum) {
        if ($script:cancelled) { return }
        Set-Status 'Opening Quanta Studio'
        Start-Sleep -Milliseconds 40
    }
    if ($script:cancelled) { return }

    Set-Status 'Opening Quanta Studio'
    $sdk = Ensure-WebView2Sdk $appData
    $viewData = Join-Path $appData 'webview-data'
    New-Item -ItemType Directory -Force -Path $viewData | Out-Null
    Open-QuantaWindow $Url $viewData $sdk $iconPath
    Write-Log 'App window closed.'
    if ($script:serverDied) {
        throw 'The local server stopped while Quanta Studio was open.'
    }
} catch {
    $script:exitCode = 1
    Write-Log ("ERROR: " + $_.Exception.Message)
    if ($_.ScriptStackTrace) { Write-Log $_.ScriptStackTrace }
    Close-Splash
    if (-not $script:cancelled) {
        $text = [string]$_.Exception.Message
        if ($text.Length -gt 900) { $text = $text.Substring(0, 900) }
        Show-QuantaMessage "Quanta Studio could not start.`n`n$text" 'Error'
    }
} finally {
    try { Close-Splash } catch {}
    try {
        if ($script:cancelled) { Write-Log 'Startup cancelled.' }
        if ($script:launchedBrowser -or $script:cancelled -or $script:exitCode -ne 0) {
            Stop-ProfileBrowsers
        }
        Stop-OwnedServer
        if ($script:mutexHeld -and $script:mutex) {
            try { $script:mutex.ReleaseMutex() | Out-Null } catch {}
        }
        if ($script:mutex) {
            try { $script:mutex.Dispose() } catch {}
        }
    } catch {
        Write-Log ("Shutdown warning: " + $_.Exception.Message)
    }
    Write-Log "Launcher exited with code $script:exitCode."
}

exit $script:exitCode

