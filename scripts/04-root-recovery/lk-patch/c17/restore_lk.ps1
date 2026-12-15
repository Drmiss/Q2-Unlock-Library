$root = 'E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1'
$py = "$root\python\python.exe"
$log = 'E:\doubao\q2\rec\lk_restore_log.txt'
$img = 'E:\doubao\q2\rec\lk_stock_restore.bin'
Set-Location $root

"[$(Get-Date -Format 'HH:mm:ss')] 等待 BROM (VID_0E8D&PID_0003) ..." | Out-File $log -Encoding UTF8
$found = $false
$deadline = (Get-Date).AddSeconds(300)
while ((Get-Date) -lt $deadline) {
    $p = Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue | Where-Object { $_.InstanceId -match 'VID_0E8D&PID_0003' }
    if ($p) { $found = $true; break }
    Start-Sleep -Milliseconds 400
}
if (-not $found) {
    "[$(Get-Date -Format 'HH:mm:ss')] TIMEOUT 未检测到 BROM" | Out-File $log -Append -Encoding UTF8
    exit 1
}
"[$(Get-Date -Format 'HH:mm:ss')] BROM 已就绪，开始写入 lk" | Out-File $log -Append -Encoding UTF8
Start-Sleep -Seconds 1

$out = & $py 'mtkclient\mtk.py' w lk $img --loader 'E:\doubao\q2\da\DA_BR_MT6853.bin' 2>&1 | Out-String
$out | Out-File $log -Append -Encoding UTF8
"[$(Get-Date -Format 'HH:mm:ss')] 结束" | Out-File $log -Append -Encoding UTF8
