# Runs INSIDE Windows Sandbox, at logon (tools/msix/make_sandbox_test.py
# writes the .wsb that starts it). Everything it touches is the sandbox's
# own and vanishes when the sandbox closes; the only thing that leaves is
# C:\out\result.txt (a folder mapped from the host for it).
#
# The life of the Store package, played end to end, with the two packages
# build_msix.py --update made (the lower version, then the higher):
#   an older exe's notebook in AppData -> install -> first start
#   -> a note written -> update -> start -> uninstall -> reinstall -> start.
#   After each step: what the profile notebook holds, what the package's
#   private copy holds, and whether AppData's is intact.
#
# The first line refuses anywhere but the sandbox: on this computer it would
# trust a test certificate and write over AppData's NoteOrganizer notebook,
# where the built app kept the owner's until 2026-10-27. It asks for both the
# sandbox's own account and the path its .wsb starts it from, since neither
# alone is proof: the path alone was once taken for it, and would have let it
# run here from a C:\pkg; and Windows keeps an
# account of that name, disabled, on this computer. tools/check_guest.py evaluates the line for a user of this
# computer, at C:\pkg and elsewhere, and for the sandbox's own start.

if ($env:USERNAME -ne 'WDAGUtilityAccount' -or $PSCommandPath -ne 'C:\pkg\sandbox_test.ps1') { Write-Output 'sandbox_test.ps1 runs only inside Windows Sandbox: double-click the .wsb that tools/msix/make_sandbox_test.py writes.'; exit 2 }

$ErrorActionPreference = 'Continue'
$log = 'C:\out\result.txt'
$utf8 = New-Object System.Text.UTF8Encoding $false
# The log is read from outside while it is written (the computer watching for
# "== done", an editor, Defender), and a write that met it open failed: inside
# the install's try, as the install's failure (2026-12-25). Each write is tried
# again for up to five seconds; one that still cannot be written stops the run.
function Write-SharedLog($text, [switch]$Append) {
    for ($try = 1; ; $try++) {
        try {
            if ($Append) { [IO.File]::AppendAllText($log, $text, $utf8) }
            else { [IO.File]::WriteAllText($log, $text, $utf8) }
            return
        } catch {
            if ($try -ge 50) { throw }
            Start-Sleep -Milliseconds 100
        }
    }
}
Write-SharedLog ''
function Log($m) { Write-SharedLog ((Get-Date -Format 'HH:mm:ss') + '  ' + $m + "`r`n") -Append }
function WriteJson($path, $text) { [IO.File]::WriteAllText($path, $text, $utf8) }

New-Item -ItemType Directory -Force C:\work | Out-Null
Log "== start: user $env:USERNAME, profile $env:USERPROFILE"

# The packages' own identity, read from the manifest: the test one until
# Partner Center reserves the Store's, then that one (build_msix.py --name and
# --publisher), so the package that ships is the one signed and proved. The
# same lines are in each sandbox script: each runs alone in its sandbox.
Add-Type -AssemblyName System.IO.Compression.FileSystem
function PackageIdentity($path) {
    $zip = [IO.Compression.ZipFile]::OpenRead($path)
    try {
        $reader = New-Object IO.StreamReader($zip.GetEntry('AppxManifest.xml').Open())
        try { $manifest = [xml]$reader.ReadToEnd() } finally { $reader.Dispose() }
    } finally { $zip.Dispose() }
    $element = $manifest.DocumentElement.Item('Identity')
    @{ Name = $element.GetAttribute('Name'); Publisher = $element.GetAttribute('Publisher') }
}
$identity = PackageIdentity (@(Get-ChildItem C:\pkg\NoteOrganizer_*.msix)[0].FullName)
Log "identity: $($identity.Name), $($identity.Publisher)"

# 1. A test certificate, made and trusted only inside this sandbox.
$cert = New-SelfSignedCertificate -Type Custom -Subject $identity.Publisher -KeyUsage DigitalSignature `
    -FriendlyName 'NoteOrganizer test' -CertStoreLocation 'Cert:\CurrentUser\My' `
    -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
Export-Certificate -Cert $cert -FilePath C:\work\test.cer | Out-Null
Import-Certificate -FilePath C:\work\test.cer -CertStoreLocation Cert:\LocalMachine\TrustedPeople | Out-Null
$versions = @(Get-ChildItem C:\pkg\NoteOrganizer_*.msix |
    ForEach-Object { $_.BaseName.Substring('NoteOrganizer_'.Length) } |
    Sort-Object { [version]$_ })
$first = $versions[0]
$later = $versions[-1]
foreach ($v in $versions) {
    Copy-Item "C:\pkg\NoteOrganizer_$v.msix" C:\work\
    $out = & C:\sdk\signtool.exe sign /fd SHA256 /sha1 $cert.Thumbprint "C:\work\NoteOrganizer_$v.msix" 2>&1
    Log "signed $v : exit $LASTEXITCODE $($out | Select-Object -Last 1)"
}

# 2. An older exe's notebook in AppData, where the exe kept it until 2026-10-27.
$old = Join-Path $env:APPDATA 'NoteOrganizer'
New-Item -ItemType Directory -Force $old | Out-Null
WriteJson (Join-Path $old 'notes_data.json') '[{"id":1,"uid":"sb-1","title":"From the old exe","body":"a","category":"General","created":"2026-10-01 09:00:00","updated":"2026-10-01 09:00:00"}]'
WriteJson (Join-Path $old 'settings.json') '{"app_version":"0.97.405","welcome_offered":true}'
$oldHash = (Get-FileHash (Join-Path $old 'notes_data.json')).Hash

$home2 = Join-Path $env:USERPROFILE 'Note Organizer'
$notesPath = Join-Path $home2 'notes_data.json'

function Titles {
    if (-not (Test-Path $notesPath)) { return '(no notebook)' }
    $parsed = Get-Content $notesPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $names = foreach ($x in $parsed) { $x.title }
    $same = if ($writtenHash) { " (file as written: $((Get-FileHash $notesPath).Hash -eq $writtenHash))" } else { '' }
    return ($names -join ' ; ') + $same
}
$writtenHash = $null

function Report($label) {
    Log "$label | profile notebook: $(Titles)"
    $pkg = Get-AppxPackage -Name $identity.Name
    if ($pkg) {
        $priv = Join-Path $env:LOCALAPPDATA ("Packages\" + $pkg.PackageFamilyName + "\LocalCache")
        if (Test-Path $priv) {
            $files = @(Get-ChildItem $priv -Recurse -File | ForEach-Object { $_.FullName.Substring($priv.Length) })
            Log "$label | package's private copy: $($files.Count) file(s) $($files -join ', ')"
        } else { Log "$label | package's private copy: none" }
    } else { Log "$label | package: not installed" }
    $now = if (Test-Path (Join-Path $old 'notes_data.json')) { (Get-FileHash (Join-Path $old 'notes_data.json')).Hash } else { 'GONE' }
    Log "$label | AppData notebook unchanged: $($now -eq $oldHash)"
}

function RunApp($label) {
    $pkg = Get-AppxPackage -Name $identity.Name
    Start-Process ("shell:AppsFolder\" + $pkg.PackageFamilyName + "!NoteOrganizer")
    Start-Sleep -Seconds 25
    $p = Get-Process NoteOrganizer -ErrorAction SilentlyContinue
    Log "$label | the app was running: $([bool]$p)"
    $p | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3
}

function Install($v) {
    # Timed, so a package's install and update can be compared across builds:
    # Windows unpacks every file and Defender scans each one.
    $clock = [Diagnostics.Stopwatch]::StartNew()
    # Only the install inside the try: the line saying so is the log's own write.
    try { Add-AppxPackage -Path "C:\work\NoteOrganizer_$v.msix" -ErrorAction Stop }
    catch { Log "INSTALL FAILED $v : $($_.Exception.Message)"; return }
    Log ("installed $v in {0:N1} s" -f $clock.Elapsed.TotalSeconds)
    # The licenses About opens, where the app looks for them (sys._MEIPASS).
    $pkg = Get-AppxPackage -Name $identity.Name
    $notices = Join-Path $pkg.InstallLocation '_internal\THIRD_PARTY_NOTICES.txt'
    Log "$v | the licenses ship inside the package: $(Test-Path $notices)"
}

Report 'before install'
Install $first
RunApp 'first start'
Report 'after the first start'

# 3. A note written after install, as a person would add one. Windows
# PowerShell hands a JSON array down the pipe as ONE object: wrapping it in
# @() nested the notes one list deeper, so each is enumerated into a list.
$parsed = Get-Content $notesPath -Raw -Encoding UTF8 | ConvertFrom-Json
$list = New-Object System.Collections.ArrayList
foreach ($x in $parsed) { [void]$list.Add($x) }
[void]$list.Add([pscustomobject]@{ id = 2; uid = 'sb-2'; title = 'Written after install'; body = 'b'; category = 'General'; created = '2026-10-27 09:00:00'; updated = '2026-10-27 09:00:00' })
WriteJson $notesPath (ConvertTo-Json -InputObject $list.ToArray() -Depth 8)
$writtenHash = (Get-FileHash $notesPath).Hash
Report 'a note written'

Install $later
RunApp 'start after the update'
Report "after the update to $later"

$pkg = Get-AppxPackage -Name $identity.Name
Remove-AppxPackage -Package $pkg.PackageFullName
Log "uninstalled"
Start-Sleep -Seconds 3
Report 'after uninstall'

Install $later
RunApp 'start after reinstall'
Report 'after reinstall'
Log "== done. The sandbox can be closed."
Add-Type -AssemblyName PresentationFramework
[System.Windows.MessageBox]::Show('The test has finished. You can close Windows Sandbox now.', 'Note Organizer test') | Out-Null
