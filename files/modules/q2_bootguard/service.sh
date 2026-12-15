#!/system/bin/sh
# Q2 开机守卫 v31
# 1) 桌面进程一出现就 force-stop：动画退场时桌面没画完，不会被合成（4/4 次零桌面帧）
# 2) 动画退出瞬间做一次熄+亮，把锁屏壁纸层提上来
# 3) 之后每 4 秒补一次 wakeup，避免开机后 10 秒无操作自动熄屏造成的亮/黑反复闪
LOG=/data/adb/q2_bootguard.log
BL=/sys/class/leds/lcd-backlight/brightness
PREV=/data/adb/q2_bootguard_prev
echo "=== boot v31 $(date '+%m-%d %H:%M:%S') ===" >> "$LOG" 2>&1

if [ -f $PREV ]; then
  PB=$(sed -n 1p $PREV); PM=$(sed -n 2p $PREV)
  case "$PB" in ''|*[!0-9]*) ;; *) settings put system screen_brightness "$PB" ;; esac
  case "$PM" in 0|1) settings put system screen_brightness_mode "$PM" ;; esac
  rm -f $PREV
fi
B=$(settings get system screen_brightness 2>/dev/null)
M=$(settings get system screen_brightness_mode 2>/dev/null)
case "$B" in ''|*[!0-9]*) B=54 ;; esac
case "$M" in 0|1) ;; *) M=1 ;; esac
echo "$B" > $PREV; echo "$M" >> $PREV

j=0
while [ $j -lt 500 ]; do
  P=$(pidof com.miui.home)
  if [ -n "$P" ]; then echo "home_up uptime=$(cut -d' ' -f1 /proc/uptime) pid=$P" >> "$LOG"; break; fi
  sleep 0.2; j=$((j+1))
done
am force-stop com.miui.home >/dev/null 2>&1
echo "killed_home uptime=$(cut -d' ' -f1 /proc/uptime) pid=$(pidof com.miui.home)" >> "$LOG"

k=0
while [ $k -lt 400 ]; do
  [ "$(getprop init.svc.bootanim)" != "running" ] && { echo "anim_stopped uptime=$(cut -d' ' -f1 /proc/uptime)" >> "$LOG"; break; }
  sleep 0.3; k=$((k+1))
done

cmd power sleep >/dev/null 2>&1
sleep 0.4
echo 0 > $BL 2>/dev/null
cmd power wakeup >/dev/null 2>&1
echo "one_cycle uptime=$(cut -d' ' -f1 /proc/uptime)" >> "$LOG"
echo q2bootguard > /sys/power/wake_lock 2>/dev/null

OK=0; SZ=0; n=0; DESK=0
while [ $n -lt 22 ]; do
  sleep 1
  screencap -p /data/local/tmp/chk.png 2>/dev/null
  SZ=$(stat -c %s /data/local/tmp/chk.png 2>/dev/null)
  case "$SZ" in ''|*[!0-9]*) SZ=0 ;; esac
  [ "$SZ" -gt 3200000 ] && DESK=$((DESK+1))
  echo "chk$n size=$SZ desk=$DESK uptime=$(cut -d' ' -f1 /proc/uptime)" >> "$LOG"
  if [ "$SZ" -ge 1900000 ] && [ "$SZ" -le 3200000 ]; then
    OK=1; cp /data/local/tmp/chk.png /data/local/tmp/last_boot.png 2>/dev/null; break
  fi
  # 每 4 秒补一次唤醒，别让它在开机态自动熄屏
  [ $((n % 4)) -eq 3 ] && cmd power wakeup >/dev/null 2>&1
  n=$((n+1))
done
rm -f /data/local/tmp/chk.png

echo q2bootguard > /sys/power/wake_unlock 2>/dev/null
settings put system screen_brightness "$B" 2>/dev/null
settings put system screen_brightness_mode "$M" 2>/dev/null
rm -f $PREV
echo "done ok=$OK size=$SZ desk=$DESK at $(date '+%H:%M:%S')" >> "$LOG" 2>&1
echo "=== end ===" >> "$LOG" 2>&1
exit 0
