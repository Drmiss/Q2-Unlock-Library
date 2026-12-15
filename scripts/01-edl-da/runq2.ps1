param(
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$MtkArgs
)
$root = 'E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1'
$g = 'E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide'
Set-Location $g
$full = @("$root\mtkclient\mtk.py") + $MtkArgs + @('--loader', 'E:\doubao\q2\da\DA_BR_MT6853.bin')

for ($i = 1; $i -le 8; $i++) {
    $dev = (Get-CimInstance Win32_PnPEntity -ErrorAction SilentlyContinue |
        Where-Object { $_.PNPDeviceID -match 'VID_(0E8D|22D9)' } | Select-Object -First 1).PNPDeviceID
    if (-not $dev) { Write-Output "[$i] no device"; Start-Sleep -Seconds 5; continue }

    $ps = "pnputil /restart-device '$dev' | Out-Null"
    $ps | Out-File -Encoding utf8 'E:\doubao\q2\_rd.ps1'
    Start-Process -FilePath 'pwsh' -Verb RunAs -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','E:\doubao\q2\_rd.ps1' -Wait -WindowStyle Hidden
    Start-Sleep -Seconds 12

    $out = & "$root\python\python.exe" $full 2>&1 | Out-String
    $out | Out-File -Encoding utf8 'E:\doubao\q2\_cmd.log'
    if ($out -match 'Please disconnect') {
        Write-Output "[$i] retry needed"
        Start-Sleep -Seconds 6
        continue
    }
    Write-Output "[$i] OK"
    Write-Output $out
    exit 0
}
Write-Output 'ALL ATTEMPTS FAILED'
exit 1
