#!/system/bin/sh
# Q2 内存调优：开机后把 zram 收回到 3GB、swappiness 降到 100
LOG=/data/adb/q2_perf.log
echo "=== boot $(date '+%m-%d %H:%M:%S') ===" >> "$LOG" 2>&1

# 等开机完成（最多 180 秒）
i=0
while [ "$(getprop sys.boot_completed)" != "1" ] && [ $i -lt 180 ]; do
  sleep 1
  i=$((i+1))
done

# 1) swappiness：init 的 swap_enable.sh 会写 160，这里压到 100
echo 100 > /proc/sys/vm/swappiness 2>>"$LOG"
echo 60  > /proc/sys/vm/direct_swappiness 2>>"$LOG"
echo 0   > /proc/sys/vm/page-cluster 2>>"$LOG"

# 2) zram 从 6GB 收到 3GB（只在明显大于 3GB 时动手，避免来回切）
CUR=$(cat /sys/block/zram0/disksize 2>/dev/null)
if [ -n "$CUR" ] && [ "$CUR" -gt 3300000000 ] 2>/dev/null; then
  echo "resize zram: $CUR -> 3221225472" >> "$LOG"
  sync
  swapoff /dev/block/zram0 >> "$LOG" 2>&1
  echo 1 > /sys/block/zram0/reset 2>>"$LOG"
  echo 3221225472 > /sys/block/zram0/disksize 2>>"$LOG"
  mkswap /dev/block/zram0 >> "$LOG" 2>&1
  swapon /dev/block/zram0 >> "$LOG" 2>&1
fi

{
  echo "swappiness=$(cat /proc/sys/vm/swappiness)"
  echo "disksize=$(cat /sys/block/zram0/disksize)"
  echo "swaps: $(grep zram /proc/swaps)"
  free -m | head -3
  echo "=== end ==="
} >> "$LOG" 2>&1

exit 0
