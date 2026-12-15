#!/system/bin/sh
M=/data/adb/modules/norestore
rm -rf $M
mkdir -p $M/vendor/bin
cat > $M/module.prop <<'PROPEOF'
id=norestore
name=Disable Recovery Restore
version=v1.0
versionCode=1
author=doubao
description=Mask vendor install-recovery.sh and recovery-from-boot.p so custom recovery is not restored by vendor_flash_recovery service.
PROPEOF
: > $M/vendor/bin/install-recovery.sh
: > $M/vendor/recovery-from-boot.p
chmod 755 $M
chmod 755 $M/vendor
chmod 755 $M/vendor/bin
chmod 644 $M/vendor/recovery-from-boot.p
chmod 644 $M/vendor/bin/install-recovery.sh
echo "=== module 内容 ==="
ls -lR $M
echo "=== vendor 原始文件 ==="
ls -l /vendor/bin/install-recovery.sh /vendor/recovery-from-boot.p
