$adb="E:\doubao\紫罗兰工具箱V3.7\2026-12-12\new-chat-236\tools\platform-tools\adb.exe"
$S="H6495T9LU4YD99JF"
$mtk="E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
$da="E:\doubao\q2\da\DA_BR_MT6853.bin"
$log="E:\doubao\q2\edl_auto.log"
function L($s){ "$(Get-Date -Format HH:mm:ss) $s" | Out-File -Append -Encoding utf8 $log }
L "start"
for($i=1;$i -le 4;$i++){
  L "round $i waiting adb"
  $ok=$false
  for($j=0;$j -lt 100;$j++){
    $d = & $adb devices | Select-String -Pattern "`tdevice$"
    if($d){ $ok=$true; break }
    Start-Sleep -Seconds 2
  }
  if(-not $ok){ L "adb not found, stop"; break }
  L "adb ok, start mtkclient"
  Get-Process -Name python -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue }
  $o="E:\doubao\q2\edl_try_$i.txt"
  Remove-Item $o -ErrorAction SilentlyContinue
  $p=Start-Process -FilePath "$mtk\python\python.exe" -ArgumentList "mtkclient\mtk.py","printgpt","--loader",$da -WorkingDirectory $mtk -RedirectStandardOutput $o -RedirectStandardError "$o.err" -NoNewWindow -PassThru
  Start-Sleep -Seconds 4
  L "trigger reboot edl"
  & $adb -s $S reboot edl 2>&1 | Out-File -Append -Encoding utf8 $log
  Start-Sleep -Seconds 20
  $hit = Select-String -Path $o -Pattern 'Chipset|GPT|UFS|BROM' -Quiet
  L "round $i hit=$hit"
  if($hit){ L "SUCCESS"; break }
  Get-Process -Id $p.Id -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
  L "round $i failed"
}
L "end"
