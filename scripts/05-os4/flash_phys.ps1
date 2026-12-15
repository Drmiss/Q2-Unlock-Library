$fb = 'E:\doubao\紫罗兰工具箱V3.7\2026-12-12\new-chat-236\tools\platform-tools\fastboot.exe'
$d  = 'E:\doubao\q2\f11'

$map = @(
  @('boot','boot.img'),
  @('dtbo','dtbo.img'),
  @('vbmeta','vbmeta.img'),
  @('vbmeta_system','vbmeta_system.img'),
  @('vbmeta_vendor','vbmeta_vendor.img'),
  @('logo','logo.bin'),
  @('md1img','md1img.img'),
  @('audio_dsp','audio_dsp.img'),
  @('cam_vpu1','cam_vpu1.img'),
  @('cam_vpu2','cam_vpu2.img'),
  @('cam_vpu3','cam_vpu3.img'),
  @('cdt_engineering','cdt_engineering.img'),
  @('dpm','dpm.img'),
  @('dpm_2','dpm.img'),
  @('gz','gz.img'),
  @('gz2','gz.img'),
  @('mcupm','mcupm.img'),
  @('mcupm_2','mcupm.img'),
  @('pi_img','pi_img.img'),
  @('scp','scp.img'),
  @('scp2','scp.img'),
  @('spmfw','spmfw.img'),
  @('sspm','sspm.img'),
  @('sspm_2','sspm.img'),
  @('tee','tee.img'),
  @('tee2','tee.img'),
  @('lk','lk.img'),
  @('lk2','lk.img')
)

foreach ($m in $map) {
  $part = $m[0]; $file = Join-Path $d $m[1]
  if (-not (Test-Path $file)) { "  !! 缺文件 $file"; continue }
  $out = & $fb flash $part $file 2>&1 | Out-String
  $ok = ($out -match 'Finished\.') -and (-not ($out -match 'FAILED|error:'))
  "  $part".PadRight(20) + $(if($ok){'OK'}else{'FAIL: ' + (($out -replace "\r?\n",' ') -replace '\s+',' ').Trim()})
}
"=== PHYS DONE ==="
