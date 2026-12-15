param(
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$MtkArgs
)
$root = 'E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1'
$g = 'E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide'
$log = 'E:\doubao\q2\_mtk_last.txt'
$err = 'E:\doubao\q2\_mtk_last_err.txt'

$full = @("$root\mtkclient\mtk.py") + $MtkArgs + @('--loader', 'E:\doubao\q2\da\DA_BR_MT6853.bin')

for ($i = 1; $i -le 6; $i++) {
    Remove-Item $log, $err -ErrorAction SilentlyContinue
    $p = Start-Process -FilePath "$root\python\python.exe" -ArgumentList $full -WorkingDirectory $g -PassThru -RedirectStandardOutput $log -RedirectStandardError $err -WindowStyle Hidden
    $deadline = (Get-Date).AddSeconds(1500)
    while (-not $p.HasExited -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 500 }
    if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force }
    Start-Sleep -Milliseconds 800
    $text = (Get-Content $log -Raw -ErrorAction SilentlyContinue) + (Get-Content $err -Raw -ErrorAction SilentlyContinue)
    if ($text -match 'Please disconnect') {
        Write-Output "[attempt $i] reconnect-needed, retrying"
        Start-Sleep -Seconds 2
        continue
    }
    Write-Output "[attempt $i] done, exit=$($p.ExitCode)"
    break
}
Get-Content $log -ErrorAction SilentlyContinue
Get-Content $err -ErrorAction SilentlyContinue
