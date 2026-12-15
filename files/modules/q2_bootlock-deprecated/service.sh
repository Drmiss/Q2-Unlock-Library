#!/system/bin/sh
# Q2 开机锁屏守卫：开机动画结束后立刻熄屏，避免露出"只有壁纸、没有锁屏时钟"的中间态
LOG=/data/adb/q2_bootlock.log
echo "=== boot $(date '+%m-%d %H:%M:%S') ===" >> "$LOG" 2>&1

# 等开机完成
i=0
while [ "$(getprop sys.boot_completed)" != "1" ] && [ $i -lt 180 ]; do
  sleep 1
  i=$((i+1))
done
echo "boot_completed after ${i}s" >> "$LOG" 2>&1

# 再给开机动画/锁屏视图留 2 秒收尾，然后主动熄屏
sleep 2

STATE=$(dumpsys power 2>/dev/null | grep -m1 'mWakefulness=')
echo "power: $STATE" >> "$LOG" 2>&1
case "$STATE" in
  *Awake*)
    cmd power sleep >/dev/null 2>&1
    echo "-> sent sleep" >> "$LOG" 2>&1
    ;;
  *)
    echo "-> already off, skip" >> "$LOG" 2>&1
    ;;
esac

sleep 2
echo "after: $(dumpsys power 2>/dev/null | grep -m1 'mWakefulness=')" >> "$LOG" 2>&1
echo "=== end ===" >> "$LOG" 2>&1
exit 0
