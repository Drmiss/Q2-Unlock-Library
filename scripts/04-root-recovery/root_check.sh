#!/system/bin/sh
echo "=== 还原相关文件 ==="
ls -l /system/recovery-from-boot.p /system/bin/install-recovery.sh 2>&1
ls -l /system_root/system/recovery-from-boot.p 2>&1
echo "=== 挂载情况 ==="
mount | grep -E ' / | /system | /system_root '
echo "=== 尝试 remount ==="
mount -o rw,remount / 2>&1
mount -o rw,remount /system 2>&1
mount -o rw,remount /system_root 2>&1
echo "=== remount 后 ==="
mount | grep -E ' / | /system | /system_root '
echo "=== 可用空间 ==="
df -h /system 2>&1
