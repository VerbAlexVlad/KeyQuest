# Run on a trusted Windows PC, not in GitHub Actions.
$ErrorActionPreference = 'Stop'
$repo = 'VerbAlexVlad/KeyQuest'
$ghCommand = Get-Command gh -ErrorAction SilentlyContinue
if (!$ghCommand) { throw 'GitHub CLI (gh) not found. Install GitHub CLI, restart PowerShell, and run gh auth login.' }
$gh = $ghCommand.Source
$javaCommand = Get-Command keytool -ErrorAction SilentlyContinue
if ($javaCommand) { $keytool = $javaCommand.Source }
else {
    $candidates = @()
    if ($env:JAVA_HOME) { $candidates += (Join-Path $env:JAVA_HOME 'bin\keytool.exe') }
    $candidates += (Join-Path $env:ProgramFiles 'Android\Android Studio\jbr\bin\keytool.exe')
    $keytool = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
    if (!$keytool) { throw 'Java keytool not found. Install JDK 17 or set JAVA_HOME.' }
}
& $gh auth status
if ($LASTEXITCODE -ne 0) { throw 'Run gh auth login first.' }

$dir = Join-Path $env:LOCALAPPDATA 'KeyQuest-preview-signing'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$key = Join-Path $dir 'keyquest-preview.p12'
$passFile = Join-Path $dir 'password.txt'
$cert = Join-Path $dir 'certificate.der'
$b64File = Join-Path $dir 'temporary-base64.txt'
$varsJson = & $gh variable list --repo $repo --json name,value
if ($LASTEXITCODE -ne 0) { throw 'Cannot read repository variables.' }
$pinned = @(ConvertFrom-Json ($varsJson -join "`n")) | Where-Object { $_.name -eq 'KEYQUEST_PREVIEW_SHA256' } | Select-Object -First 1

if ((Test-Path $key) -ne (Test-Path $passFile)) {
    throw 'Incomplete local key backup. Restore both key and password; do not generate a replacement.'
}
if (!(Test-Path $key)) {
    if ($pinned) { throw 'Repository already has a permanent Preview certificate. Recover its original key instead.' }
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $bytes = New-Object byte[] 32
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    $password = [Convert]::ToBase64String($bytes)
    [IO.File]::WriteAllText($passFile, $password, [Text.Encoding]::ASCII)
    $env:KEYQUEST_PREVIEW_PASSWORD = $password
    & $keytool -genkeypair -alias keyquest -keyalg RSA -keysize 3072 -validity 12000 -storetype PKCS12 -keystore $key '-storepass:env' KEYQUEST_PREVIEW_PASSWORD -dname 'CN=KeyQuest Preview, O=KeyQuest, C=RU'
    if ($LASTEXITCODE -ne 0) { throw 'Key generation failed. Inspect the local files before retrying.' }
}

$env:KEYQUEST_PREVIEW_PASSWORD = [IO.File]::ReadAllText($passFile).Trim()
try {
    & $keytool -exportcert -alias keyquest -keystore $key -storetype PKCS12 '-storepass:env' KEYQUEST_PREVIEW_PASSWORD -file $cert
    if ($LASTEXITCODE -ne 0) { throw 'Certificate export failed.' }
    $fingerprint = (Get-FileHash -Algorithm SHA256 $cert).Hash.ToLowerInvariant()
    if ($pinned -and $pinned.value -ne $fingerprint) { throw 'Local key differs from the permanent Preview certificate. Refusing to replace it.' }

    [IO.File]::WriteAllText($b64File, [Convert]::ToBase64String([IO.File]::ReadAllBytes($key)), [Text.Encoding]::ASCII)
    foreach ($entry in @(@{Name='KEYQUEST_PREVIEW_KEYSTORE_B64'; File=$b64File}, @{Name='KEYQUEST_PREVIEW_PASSWORD'; File=$passFile})) {
        $p = Start-Process -FilePath $gh -ArgumentList @('secret','set',$entry.Name,'--repo',$repo) -RedirectStandardInput $entry.File -NoNewWindow -Wait -PassThru
        if ($p.ExitCode -ne 0) { throw ('Cannot set secret ' + $entry.Name) }
    }
    & $gh variable set KEYQUEST_PREVIEW_SHA256 --body $fingerprint --repo $repo
    if ($LASTEXITCODE -ne 0) { throw 'Cannot pin certificate fingerprint.' }
    Write-Host "Permanent Preview certificate: $fingerprint"
    Write-Host "Keep an encrypted offline backup of both files in $dir. Never commit or share the private key or password."
    & $gh workflow run build-apk.yml --repo $repo --ref main
    if ($LASTEXITCODE -ne 0) { throw 'Signing is configured; start Build KEY QUEST APK manually from GitHub Actions.' }
    Write-Host 'Preview signing configured. Build requested.'
} finally {
    Remove-Item Env:KEYQUEST_PREVIEW_PASSWORD -ErrorAction SilentlyContinue
    Remove-Item $b64File -Force -ErrorAction SilentlyContinue
}
