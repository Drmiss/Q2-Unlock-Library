$t = 'E:\doubao\紫罗兰工具箱V3.7\2026-12-12\new-chat-236\tools\platform-tools'
$d = 'E:\doubao\q2\f11'
$rec = 'E:\doubao\q2\rec\twrp12\TWRP-安卓12-realme-Q2-Color597-V1.1.img'

& "$t\adb.exe" reboot bootloader 2>&1 | Out-Null
Start-Sleep -Seconds 14
"devices: " + (& "$t\fastboot.exe" devices)

$jobs = @(
  @('boot', "$d\new-boot-f11-magisk.img"),
  @('lk',   "$d\lk_f11_nowarn.bin"),
  @('lk2',  "$d\lk_f11_nowarn.bin"),
  @('recovery', $rec)
)
foreach ($j in $jobs) {
  $out = & "$t\fastboot.exe" flash $j[0] $j[1] 2>&1 | Out-String
  $ok = $out -match 'Writing .*OKAY'
  "[$($j[0])] " + $(if ($ok) { "OK" } else { "FAIL: " + (($out -replace "\r?\n", ' ') -replace '\s+', ' ').Trim() })
}
"=== 回读校验（写死的期待值见下一行）==="
& "$t\fastboot.exe" reboot 2>&1 | Out-Null
