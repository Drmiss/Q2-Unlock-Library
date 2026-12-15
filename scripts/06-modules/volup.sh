#!/system/bin/sh
# 音量+ 键修复守护：监视 PMIC homekey 中断计数，递增则补发 VOLUME_UP
export PATH=/system/bin:/system/xbin:/sbin:$PATH
LOG=/data/local/tmp/volup.log

get_cnt() {
  awk '/homekey/ && !/homekey_r/ {s=0; for(i=2;i<=9;i++) s+=$i; print s}' /proc/interrupts
}

prev=$(get_cnt)
[ -z "$prev" ] && prev=0
echo "$(date '+%H:%M:%S') START prev=$prev" >> "$LOG"

while true; do
  cur=$(get_cnt)
  if [ -n "$cur" ] && [ "$cur" != "$prev" ]; then
    if [ "$cur" -gt "$prev" ] 2>/dev/null; then
      echo "$(date '+%H:%M:%S') FIRE $prev -> $cur" >> "$LOG"
      input keyevent 24
      echo "$(date '+%H:%M:%S') DONE" >> "$LOG"
    fi
    prev=$cur
  fi
  sleep 0.15
done
