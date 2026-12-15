$ErrorActionPreference = 'Continue'
$fb = 'E:\doubao\紫罗兰工具箱V3.7\2026-12-12\new-chat-236\tools\platform-tools\fastboot.exe'
$dir = 'E:\doubao\q2\f11'
Start-Transcript -Path 'E:\doubao\q2\f11\flash_log.txt' -Force | Out-Null

function Run($args, $tag) {
    $out = & $fb @args 2>&1 | Out-String
    $ok = -not ($out -match 'FAILED|error:')
    "[$tag] $(if($ok){'OK'}else{'FAIL'}) :: " + ($out -replace "\r?\n", ' | ').Trim()
    return $ok
}

# 1) 删除现有逻辑分区
$existing = @('system','vendor','product','odm','my_heytap','my_stock','my_product','my_region','my_company','my_carrier','my_engineering','my_manifest','my_preload','system_ext','my_bigball')
foreach ($p in $existing) { Run @('delete-logical-partition', $p) "del:$p" | Out-Null }

# 2) 按包内分区表创建
$sizes = [ordered]@{
  system=735674368; vendor=387653632; product=2564096; my_engineering=335872;
  system_ext=938418176; odm=868438016; my_stock=1628377088; my_heytap=928342016;
  my_bigball=602116096; my_product=392208384; my_region=2711552; my_manifest=434176; my_carrier=335872
}
foreach ($p in $sizes.Keys) {
    Run @('create-logical-partition', $p, "$($sizes[$p])") "new:$p" | Out-Null
}
foreach ($p in $sizes.Keys) {
    $o = & $fb getvar "partition-size:$p" 2>&1 | Out-String
    "size:$p -> " + ($o -replace "\r?\n",' ').Trim()
}

# 3) 刷入 ll 个镜像
foreach ($p in $sizes.Keys) {
    $f = Join-Path $dir "$p.img"
    if (-not (Test-Path $f)) { "!!! 缺文件 $f"; continue }
    $out = & $fb flash $p $f 2>&1 | Out-String
    $ok = -not ($out -match 'FAILED|error:')
    "[flash:$p] $(if($ok){'OK'}else{'FAIL'}) " + (($out -replace "\r?\n",' ') -replace '\s+',' ').Trim()
}
"=== DYNAMIC DONE ==="
Stop-Transcript | Out-Null
