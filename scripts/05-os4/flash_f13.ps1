$t = 'E:\doubao\紫罗兰工具箱V3.7\2026-12-12\new-chat-236\tools\platform-tools'
$im = 'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images'
$log = 'E:\doubao\q2\f13\flash_f13.log'
function Log($s) { $s | Tee-Object -FilePath $log -Append }

& "$t\fastboot.exe" reboot bootloader 2>&1 | Out-Null
Start-Sleep -Seconds 12
Log ("devices: " + ((& "$t\fastboot.exe" devices) -join ' '))

$plan = @(
  @('lk', 'lk.img'), @('lk2', 'lk.img'),
  @('boot', 'boot.img'),
  @('dtbo', 'dtbo.img'),
  @('logo', 'logo.img'),
  @('md1img', 'md1img.img'),
  @('spmfw', 'spmfw.img'),
  @('audio_dsp', 'audio_dsp.img'),
  @('pi_img', 'pi_img.img'),
  @('dpm_1', 'dpm.img'), @('dpm_2', 'dpm.img'),
  @('scp1', 'scp.img'), @('scp2', 'scp.img'),
  @('sspm_1', 'sspm.img'), @('sspm_2', 'sspm.img'),
  @('mcupm_1', 'mcupm.img'), @('mcupm_2', 'mcupm.img'),
  @('cam_vpu1', 'cam_vpu1.img'), @('cam_vpu2', 'cam_vpu2.img'), @('cam_vpu3', 'cam_vpu3.img'),
  @('gz1', 'gz.img'), @('gz2', 'gz.img'),
  @('tee1', 'tee.img'), @('tee2', 'tee.img'),
  @('cdt_engineering', 'cdt_engineering.img'),
  @('recovery', 'recovery.img')
)
foreach ($p in $plan) {
  $out = & "$t\fastboot.exe" flash $p[0] (Join-Path $im $p[1]) 2>&1 | Out-String
  $ok = ($out -match 'Writing .*OKAY') -and ($out -notmatch 'FAILED')
  Log ("[" + $p[0] + "] " + $(if ($ok) { 'OK' } else { 'FAIL ' + (($out -replace "\r?\n", ' ') -replace '\s+', ' ').Trim() }))
}

# vbmeta 单独带参数
$v = & "$t\fastboot.exe" --disable-verity --disable-verification flash vbmeta (Join-Path $im 'vbmeta.img') 2>&1 | Out-String
Log ("[vbmeta] " + $(if (($v -match 'Writing .*OKAY') -and ($v -notmatch 'FAILED')) { 'OK' } else { 'FAIL ' + (($v -replace "\r?\n", ' ') -replace '\s+', ' ').Trim() }))
foreach ($n in 'vbmeta_system', 'vbmeta_vendor') {
  $o = & "$t\fastboot.exe" flash $n (Join-Path $im ($n + '.img')) 2>&1 | Out-String
  Log ("[$n] " + $(if (($o -match 'Writing .*OKAY') -and ($o -notmatch 'FAILED')) { 'OK' } else { 'FAIL ' + (($o -replace "\r?\n", ' ') -replace '\s+', ' ').Trim() }))
}

Log '=== super (约 6.01 GiB，需要几分钟) ==='
$sw = [Diagnostics.Stopwatch]::StartNew()
$s = & "$t\fastboot.exe" flash super 'E:\doubao\q2\f13\super_trunc.img' 2>&1 | Out-String
$sw.Stop()
$ok = ($s -match 'Writing .*OKAY') -and ($s -notmatch 'FAILED')
Log ("[super] " + $(if ($ok) { 'OK' } else { 'FAIL ' + (($s -replace "\r?\n", ' ') -replace '\s+', ' ').Trim() }) + '  用时 ' + [int]$sw.Elapsed.TotalSeconds + 's')
Log '=== 完成 ==='
