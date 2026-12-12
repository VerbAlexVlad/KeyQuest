# Run on a trusted Windows PC, not in GitHub Actions.
param([string]$Branch = 'method001-0294')
$ErrorActionPreference = 'Stop'
$repo = 'VerbAlexVlad/KeyQuest'
$gh = (Get-Command gh -ErrorAction Stop).Source
$keytool = (Get-Command keytool -ErrorAction Stop).Source
& $gh auth status
if ($LASTEXITCODE -ne 0) { throw 'Run gh auth login first.' }

$dir = Join-Path $env:LOCALAPPDATA 'KeyQuest-signing'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$key = Join-Path $dir 'keyquest-signing.p12'
$passFile = Join-Path $dir 'password.txt'
$cert = Join-Path $dir 'certificate.der'
$b64File = Join-Path $dir 'temporary-base64.txt'
$varsJson = & $gh variable list --repo $repo --json name,value
if ($LASTEXITCODE -ne 0) { throw 'Cannot read repository variables.' }
$pinned = @(ConvertFrom-Json ($varsJson -join "`n")) | Where-Object { $_.name -eq 'KEYQUEST_SIGNING_SHA256' } | Select-Object -First 1

if ((Test-Path $key) -ne (Test-Path $passFile)) {
    throw 'Incomplete local key backup. Restore both key and password; do not generate a replacement.'
}
if (!(Test-Path $key)) {
    if ($pinned) { throw 'Repository already has a permanent certificate. Recover its original key instead.' }
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $bytes = New-Object byte[] 32
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    $password = [Convert]::ToBase64String($bytes)
    [IO.File]::WriteAllText($passFile, $password, [Text.Encoding]::ASCII)
    $env:KEYQUEST_SIGNING_PASSWORD = $password
    & $keytool -genkeypair -alias keyquest -keyalg RSA -keysize 3072 -validity 12000 -storetype PKCS12 -keystore $key '-storepass:env' KEYQUEST_SIGNING_PASSWORD -dname 'CN=KeyQuest, O=KeyQuest, C=RU'
    if ($LASTEXITCODE -ne 0) { throw 'Key generation failed. Inspect the local files before retrying.' }
}

$env:KEYQUEST_SIGNING_PASSWORD = [IO.File]::ReadAllText($passFile).Trim()
try {
    & $keytool -exportcert -alias keyquest -keystore $key -storetype PKCS12 '-storepass:env' KEYQUEST_SIGNING_PASSWORD -file $cert
    if ($LASTEXITCODE -ne 0) { throw 'Certificate export failed.' }
    $fingerprint = (Get-FileHash -Algorithm SHA256 $cert).Hash.ToLowerInvariant()
    if ($pinned -and $pinned.value -ne $fingerprint) { throw 'Local key differs from the permanent repository certificate. Refusing to replace it.' }

    [IO.File]::WriteAllText($b64File, [Convert]::ToBase64String([IO.File]::ReadAllBytes($key)), [Text.Encoding]::ASCII)
    foreach ($entry in @(@{Name='KEYQUEST_SIGNING_KEYSTORE_B64'; File=$b64File}, @{Name='KEYQUEST_SIGNING_PASSWORD'; File=$passFile})) {
        $p = Start-Process -FilePath $gh -ArgumentList @('secret','set',$entry.Name,'--repo',$repo) -RedirectStandardInput $entry.File -NoNewWindow -Wait -PassThru
        if ($p.ExitCode -ne 0) { throw ('Cannot set secret ' + $entry.Name) }
    }
    & $gh variable set KEYQUEST_SIGNING_SHA256 --body $fingerprint --repo $repo
    if ($LASTEXITCODE -ne 0) { throw 'Cannot pin certificate fingerprint.' }
    Write-Host "Permanent certificate: $fingerprint"
    Write-Host "Keep an encrypted offline backup of both files in $dir. Never commit or share the private key or password."
    & $gh workflow run build-apk.yml --repo $repo --ref $Branch
    if ($LASTEXITCODE -ne 0) { throw 'Signing is configured; start Build KEY QUEST APK manually from GitHub Actions.' }
    Write-Host 'Signing configured. Build requested.'
} finally {
    Remove-Item Env:KEYQUEST_SIGNING_PASSWORD -ErrorAction SilentlyContinue
    Remove-Item $b64File -Force -ErrorAction SilentlyContinue
}
