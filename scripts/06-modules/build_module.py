# -*- coding: utf-8 -*-
import zipfile, os, re, shutil, io
try:
    from loguru import logger
    logger.remove()
except Exception:
    pass
from androguard.core.axml import AXMLPrinter

base = r"E:\doubao\q2\carwith"
apk_src = os.path.join(base, "com.miui.carlink_4.0.25.apk")
mod = os.path.join(base, "module")
if os.path.isdir(mod):
    shutil.rmtree(mod)

# 读取清单权限
z = zipfile.ZipFile(apk_src)
ax = AXMLPrinter(z.read("AndroidManifest.xml")).get_xml().decode("utf-8", "ignore")
tags = re.findall(r'<uses-permission[^>]*>', ax)
perms = set()
for t in tags:
    m = re.search(r'android:name="([^"]+)"', t)
    if m:
        perms.add(m.group(1))
perms = sorted(perms)
z.close()
print("权限数:", len(perms))

os.makedirs(os.path.join(mod, "system/system_ext/priv-app/CarWith"), exist_ok=True)
os.makedirs(os.path.join(mod, "system/system_ext/etc/permissions"), exist_ok=True)
os.makedirs(os.path.join(mod, "META-INF/com/google/android"), exist_ok=True)

shutil.copyfile(apk_src, os.path.join(mod, "system/system_ext/priv-app/CarWith/CarWith.apk"))

xml = ['<?xml version="1.0" encoding="utf-8"?>',
       '<permissions>',
       '    <privapp-permissions package="com.miui.carlink">']
for p in perms:
    xml.append('        <permission name="%s"/>' % p)
xml += ['    </privapp-permissions>', '</permissions>', '']
with open(os.path.join(mod, "system/system_ext/etc/permissions/privapp-permissions-com.miui.carlink.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(xml))

module_prop = """id=carwith_systemize
name=CarWith 系统化 (小米车机互联)
version=v1.0
versionCode=1
author=Doubao
description=把小米 CarWith(com.miui.carlink 4.0.25) 安装为系统 priv-app，并补齐 privileged 权限白名单，使车机互联功能可用。
"""
with open(os.path.join(mod, "module.prop"), "w", encoding="utf-8", newline="\n") as f:
    f.write(module_prop)

update_binary = """#!/sbin/sh

umask 022

ui_print() { echo "$1"; }

require_new_magisk() {
  ui_print "*******************************"
  ui_print " Please install Magisk v20.4+! "
  ui_print "*******************************"
  exit 1
}

OUTFD=$2
ZIPFILE=$3

mount /data 2>/dev/null

[ -f /data/adb/magisk/util_functions.sh ] || require_new_magisk
. /data/adb/magisk/util_functions.sh
[ $MAGISK_VER_CODE -lt 20400 ] && require_new_magisk

install_module
exit 0
"""
with open(os.path.join(mod, "META-INF/com/google/android/update-binary"), "w", encoding="utf-8", newline="\n") as f:
    f.write(update_binary)
with open(os.path.join(mod, "META-INF/com/google/android/updater-script"), "w", encoding="utf-8", newline="\n") as f:
    f.write("#MAGISK\n")

customize = """SKIPUNZIP=0

ui_print "- CarWith 系统化模块"
ui_print "- 目标: /system_ext/priv-app/CarWith"

set_perm_recursive $MODPATH/system/system_ext/priv-app/CarWith 0 0 0755 0644
set_perm $MODPATH/system/system_ext/etc/permissions/privapp-permissions-com.miui.carlink.xml 0 0 0644

ui_print "- 完成，重启后生效"
"""
with open(os.path.join(mod, "customize.sh"), "w", encoding="utf-8", newline="\n") as f:
    f.write(customize)

readme = """CarWith 系统化模块 v1.0

作用: 把小米 CarWith(com.miui.carlink 4.0.25, 与系统同平台签名) 放到
     /system_ext/priv-app/CarWith/CarWith.apk，并附带 privapp 权限白名单。

使用:
 1. 手机已 root(Magisk)
 2. Magisk -> 模块 -> 从本地安装 -> 选本 zip
 3. 重启
 4. 若之前用 adb 装过普通应用版本，先执行: adb uninstall com.miui.carlink
    (或在 设置-应用 里卸载)，避免 /data 旧版本覆盖系统版本

卸载: Magisk 里移除模块后重启
"""
with open(os.path.join(mod, "说明.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write(readme)

# 打包
out_zip = os.path.join(base, "CarWith系统化_Magisk模块.zip")
if os.path.exists(out_zip):
    os.remove(out_zip)
with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for root, dirs, files in os.walk(mod):
        for fn in files:
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, mod).replace("\\", "/")
            zf.write(full, rel)
print("zip:", out_zip, round(os.path.getsize(out_zip)/1024/1024, 1), "MB")
