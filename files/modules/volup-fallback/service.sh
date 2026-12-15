#!/system/bin/sh
# 音量+ 键替代：双击电源键 -> KEYCODE_VOLUME_UP
# 适用：realme Q2 (RMX2117) HyperOS 移植包（内核 mtk-kpd 未注册音量+ 的 EINT）
# 日志：/data/adb/volup_fix.log

PATH=/system/bin:/system/xbin:/sbin:/vendor/bin:$PATH
export PATH

LOG=/data/adb/volup_fix.log
THRESHOLD=400          # 双击判定窗口，毫秒
DEV=/dev/input/event1

# 等系统启动完成
i=0
while [ "$(getprop sys.boot_completed)" != "1" ] && [ "$i" -lt 150 ]; do
  sleep 2
  i=$((i + 1))
done

# 找带 KEY_POWER 的设备，优先 event1
for d in /dev/input/event1 /dev/input/event*; do
  [ -e "$d" ] || continue
  if getevent -lp "$d" 2>/dev/null | grep -q "KEY_POWER"; then
    DEV=$d
    break
  fi
done
echo "$(date '+%F %T') START dev=$DEV threshold=${THRESHOLD}ms pid=$$" >> "$LOG"

raise_volume() {
  # 优先用 AudioService 直接调媒体音量（本系统上 input keyevent 24 失效）
  cmd media_session volume --stream 3 --adj raise >/dev/null 2>&1
  if [ $? -ne 0 ]; then
    input keyevent 24 >/dev/null 2>&1
  fi
  echo "$(date '+%F %T') raised, now=$(cmd media_session volume --stream 3 --get 2>/dev/null | tail -1)" >> "$LOG"
}

last=0
while true; do
  # -c 1：取到一条事件就退出，靠进程退出强制刷新，避开管道块缓冲
  line=$(getevent -l -t -c 1 "$DEV" 2>/dev/null)
  case "$line" in
    *KEY_POWER*DOWN*)
      ms=$(printf '%s' "$line" \
           | sed -n 's/^\[ *\([0-9][0-9.]*\)\].*/\1/p' \
           | awk '{ printf "%d", $1 * 1000 }')
      echo "$(date '+%F %T') POWER down ms=[$ms] raw=[$line]" >> "$LOG"
      [ -z "$ms" ] && continue
      if [ "$last" -gt 0 ] && [ $((ms - last)) -le "$THRESHOLD" ] && [ $((ms - last)) -ge 0 ]; then
        echo "$(date '+%F %T') DOUBLE($((ms - last))ms) -> VOLUME_UP" >> "$LOG"
        raise_volume
        last=0
      else
        last=$ms
      fi
      ;;
  esac
done
