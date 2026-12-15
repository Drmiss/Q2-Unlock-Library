#!/system/bin/sh
# Q2 开机守卫 v30
# 1) 桌面进程一出现就 force-stop：动画退场时桌面没画完，不会被合成（多次实测零桌面帧）
# 2) 动画退出瞬间做一次「熄+亮」，把 keyguard 的壁纸层先提上来（约 1 秒黑）
# 3) 之后只加 wakelock 纯等时钟画完，不再反复熄/亮
LOG=/data/adb/q2_bootguard.log
BL=/sys/class/leds/lcd-backlight/brightness
PREV=/data/adb/q2_bootguard_prev
echo "=== boot v30 $(date '+%m-%d %H:%M:%S') ===" >> "$LOG" 2>&1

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

# 动画退出瞬间：一次熄+亮
cmd power sleep >/dev/null 2>&1
sleep 0.4
echo 0 > $BL 2>/dev/null
cmd power wakeup >/dev/null 2>&1
echo "one_cycle uptime=$(cut -d' ' -f1 /proc/uptime)" >> "$LOG"
echo q2bootguard > /sys/power/wake_lock 2>/dev/null

OK=0; SZ=0; n=0; DESK=0
while [ $n -lt 24 ]; do
  sleep 1
  screencap -p /data/local/tmp/chk.png 2>/dev/null
  SZ=$(stat -c %s /data/local/tmp/chk.png 2>/dev/null)
  case "$SZ" in ''|*[!0-9]*) SZ=0 ;; esac
  [ "$SZ" -gt 3200000 ] && DESK=$((DESK+1))
  echo "chk$n size=$SZ desk=$DESK uptime=$(cut -d' ' -f1 /proc/uptime)" >> "$LOG"
  if [ "$SZ" -ge 1900000 ] && [ "$SZ" -le 3200000 ]; then
    OK=1; cp /data/local/tmp/chk.png /data/local/tmp/last_boot.png 2>/dev/null; break
  fi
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
