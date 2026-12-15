#!/system/bin/sh
for d in dm-0 dm-1 dm-2 dm-3; do
  echo "--- $d ---"
  echo -n "name: "; cat /sys/block/$d/dm/name 2>/dev/null || echo "n/a"
  echo -n "size(sectors): "; cat /sys/block/$d/size 2>/dev/null || echo "n/a"
  echo -n "ro: "; cat /sys/block/$d/ro 2>/dev/null
  echo -n "table: "; head -c 200 /sys/block/$d/dm/table 2>/dev/null; echo
  echo -n "uuid: "; cat /sys/block/$d/dm/uuid 2>/dev/null; echo
done
echo "=== system 分区应有扇区数 ==="
echo $((1479729152 / 512))
