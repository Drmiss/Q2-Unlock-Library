#!/system/bin/sh
echo "=== recovery 分区前 128MB 的 sha256 ==="
dd if=/dev/block/by-name/recovery bs=1M count=128 2>/dev/null | sha256sum
echo "=== recovery 头部 ==="
dd if=/dev/block/by-name/recovery bs=1M count=1 2>/dev/null | head -c 16 | od -c | head -2
echo "=== 查找还原相关文件 ==="
find / -maxdepth 4 -name 'recovery-from-boot*' 2>/dev/null
ls -l /vendor/bin/install-recovery.sh 2>/dev/null
echo "=== flash_recovery 服务 ==="
grep -r "flash_recovery" /vendor/etc/init 2>/dev/null | head -5
grep -r "install-recovery" /vendor/etc/init 2>/dev/null | head -5
echo "=== 分区表 recovery 信息 ==="
cat /proc/partitions | grep -i recov
