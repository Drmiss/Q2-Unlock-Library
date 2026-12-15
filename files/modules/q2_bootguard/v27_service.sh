#!/system/bin/sh
# Q2 开机守卫 v27
# 根因（实测）：桌面进程 38.7s 起来、41.9s 抢到焦点，动画 47s 退出时就把桌面合成出来。
# 对策：桌面一出现就 force-stop，动画退场时它还没画完 -> 直接落到锁屏；
#       动画退出后保持常亮观察，避免无操作灭屏造成的壁纸/黑帧抖动。
LOG=/data/adb/q2_bootguard.log
BL=/sys/class/leds/lcd-backlight/brightness
PREV=/data/adb/q2_bootguard_prev
echo "=== boot v27 $(date '+%m-%d %H:%M:%S') ===" >> "$LOG" 2>&1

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

svc power stayon true >/dev/null 2>&1

k=0
while [ $k -lt 300 ]; do
  [ "$(getprop init.svc.bootanim)" != "running" ] && { echo "anim_stopped uptime=$(cut -d' ' -f1 /proc/uptime)" >> "$LOG"; break; }
  sleep 0.3; k=$((k+1))
done
sleep 1
screencap -p /data/local/tmp/chk.png 2>/dev/null
S1=$(stat -c %s /data/local/tmp/chk.png 2>/dev/null)
echo "after_anim size=$S1 uptime=$(cut -d' ' -f1 /proc/uptime)" >> "$LOG"
if [ -n "$S1" ] && [ "$S1" -ge 1900000 ]; then cp /data/local/tmp/chk.png /data/local/tmp/last_boot.png 2>/dev/null; fi
rm -f /data/local/tmp/chk.png

i=0; DESK=0
while [ $i -lt 80 ]; do
  screencap -p /data/local/tmp/sp.png 2>/dev/null
  SZ=$(stat -c %s /data/local/tmp/sp.png 2>/dev/null)
  case "$SZ" in ''|*[!0-9]*) SZ=0 ;; esac
  [ "$SZ" -gt 3200000 ] && DESK=$((DESK+1))
  F=$(dumpsys window 2>/dev/null | grep -m1 mCurrentFocus | sed 's/.*mCurrentFocus=//')
  echo "o$i sz=$SZ desk=$DESK uptime=$(cut -d' ' -f1 /proc/uptime) f=$F" >> "$LOG"
  i=$((i+1))
done
rm -f /data/local/tmp/sp.png

svc power stayon false >/dev/null 2>&1
settings put system screen_brightness "$B" 2>/dev/null
settings put system screen_brightness_mode "$M" 2>/dev/null
rm -f $PREV
echo "done desk_frames=$DESK at $(date '+%H:%M:%S')" >> "$LOG" 2>&1
echo "=== end ===" >> "$LOG" 2>&1
exit 0
