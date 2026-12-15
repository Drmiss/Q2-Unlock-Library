param(
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$MtkArgs
)
$ErrorActionPreference = 'Continue'
$root = 'E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1'
$g = 'E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide'
$logOut = 'E:\doubao\q2\_cmd.log'

function Restart-MtkDevice {
    $dev = Get-CimInstance Win32_PnPEntity -ErrorAction SilentlyContinue |
        Where-Object { $_.PNPDeviceID -match 'VID_(0E8D|22D9)' } |
        Select-Object -First 1
    if ($dev) {
        pnputil /restart-device "$($dev.PNPDeviceID)" 2>&1 | Out-Null
        Start-Sleep -Seconds 3
        return $dev.PNPDeviceID
    }
    return 'none'
}

$full = @("$root\mtkclient\mtk.py") + $MtkArgs + @('--loader', 'E:\doubao\q2\da\DA_BR_MT6853.bin')
Set-Location $g

for ($i = 1; $i -le 4; $i++) {
    $dev = Restart-MtkDevice
    Write-Output "[$i] device=$dev"
    $out = & "$root\python\python.exe" $full 2>&1 | Out-String
    $out | Out-File -Encoding utf8 $logOut
    if ($out -match 'Please disconnect') {
        Write-Output "[$i] needs rerun"
        continue
    }
    Write-Output $out
    break
}
