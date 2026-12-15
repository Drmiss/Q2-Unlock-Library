# CarWith 一键刷入 + 验证（需要设备已 root）
# 用法: powershell -File install_carwith.ps1
$ErrorActionPreference = "Continue"
$adb = "E:\doubao\紫罗兰工具箱V3.7\2026-12-12\new-chat-236\tools\platform-tools\adb.exe"
$zip = "E:\doubao\q2\carwith\CarWith系统化_Magisk模块.zip"
$remote = "/data/local/tmp/CarWith_module.zip"

Write-Host "== 1. 检查 root =="
$id = & $adb shell "su -c id" 2>&1
Write-Host "  su: $id"
if ($id -notmatch "uid=0") {
    Write-Host "  [停止] 还没有 root，先把 Magisk 补丁 boot 刷好再来。"
    exit 1
}

Write-Host "== 2. 推送模块 =="
& $adb push $zip $remote

Write-Host "== 3. 用 magisk 安装模块 =="
& $adb shell "su -c 'magisk --install-module $remote'" 2>&1

Write-Host "== 4. 卸载 /data 里的旧版 CarWith（让系统版生效）=="
& $adb shell "pm uninstall com.miui.carlink" 2>&1
& $adb shell "pm uninstall --user 0 com.miui.carlink" 2>&1

Write-Host "== 5. 重启 =="
& $adb reboot
Start-Sleep -Seconds 20
& $adb wait-for-device
for ($i = 0; $i -lt 60; $i++) {
    $b = (& $adb shell "getprop sys.boot_completed" 2>&1).Trim()
    if ($b -eq "1") { break }
    Start-Sleep -Seconds 3
}

Write-Host "== 6. 验证 =="
Write-Host "-- CarWith 安装位置:"
& $adb shell "pm path com.miui.carlink"
Write-Host "-- 是否系统应用:"
& $adb shell "dumpsys package com.miui.carlink | grep -E 'codePath|pkgFlags|PRIVILEGED' | head -5"
Write-Host "-- 关键权限:"
& $adb shell "dumpsys package com.miui.carlink | grep -E 'READ_FRAME_BUFFER|FORCE_STOP_PACKAGES|WRITE_SECURE_SETTINGS' | head -8"
Write-Host "-- 车机服务是否认出 CarWith (mCarWithAppUid 非 0 即成功):"
& $adb shell "dumpsys MiuiCarService | head -4"
Write-Host "-- 入口解析:"
& $adb shell "cmd package resolve-activity -a miui.intent.action.UCAR_APP_SETTINGS | grep -E 'name=|packageName=' | head -4"
