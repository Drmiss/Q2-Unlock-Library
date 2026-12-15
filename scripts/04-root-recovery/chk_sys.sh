#!/system/bin/sh
echo "=== dm 只读标志 ==="
for d in dm-0 dm-1 dm-2 dm-3; do
  printf "%s ro=" "$d"
  cat /sys/block/$d/ro 2>/dev/null || echo "n/a"
done
echo "=== mapper 节点 ==="
ls -l /dev/block/mapper/system /dev/block/mapper/vendor 2>&1
echo "=== fstab 里的 system 条目 ==="
grep -iE "system|vendor" /etc/twrp.fstab /etc/recovery.fstab 2>/dev/null | head -20
echo "=== 当前所有挂载 ==="
mount | grep -iE "mapper|system|vendor"
echo "=== 尝试只读挂载 ==="
mkdir -p /mnt/t1
mount -o ro /dev/block/mapper/system /mnt/t1 2>&1
echo "exit=$?"
ls -A /mnt/t1 2>/dev/null | head -10
umount /mnt/t1 2>/dev/null
