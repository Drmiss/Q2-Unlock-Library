$ErrorActionPreference = 'Continue'
$dir = 'E:\doubao\q2\dvr\mtkwu'
$log = 'E:\doubao\q2\sign_build2.log'
$o = @()

try {
    $c = New-SelfSignedCertificate -Type CodeSigningCert -Subject 'CN=MTK Local WinUSB' -CertStoreLocation Cert:\LocalMachine\My -NotAfter (Get-Date).AddYears(5)
    $o += 'cert=' + $c.Thumbprint

    $cat = Join-Path $dir 'mtkwu.cat'
    if (Test-Path $cat) { Remove-Item $cat -Force }
    New-FileCatalog -Path $dir -CatalogFilePath $cat -CatalogVersion 2.0 | Out-Null
    $o += 'cat created ' + (Get-Item $cat).Length

    $sig = Set-AuthenticodeSignature -FilePath $cat -Certificate $c -HashAlgorithm SHA256
    $o += 'sign=' + $sig.Status + ' | ' + $sig.StatusMessage

    $cer = Join-Path $dir 'mtkwu.cer'
    Export-Certificate -Cert $c -FilePath $cer -Force | Out-Null
    Import-Certificate -FilePath $cer -CertStoreLocation Cert:\LocalMachine\Root | Out-Null
    Import-Certificate -FilePath $cer -CertStoreLocation Cert:\LocalMachine\TrustedPublisher | Out-Null
    $o += 'cert imported to Root + TrustedPublisher'

    $o += pnputil /add-driver (Join-Path $dir 'mtkwu.inf') /install 2>&1
}
catch {
    $o += 'ERR ' + $_.Exception.Message
}

$o | Out-File -Encoding utf8 $log
