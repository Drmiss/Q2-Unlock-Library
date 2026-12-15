#!/system/bin/sh
echo "=== EINT 1 / 2 占用情况 ==="
grep -nE "mt-eint +(1|2) " /proc/interrupts

echo
echo "=== phandle = 2 的节点 ==="
find /proc/device-tree -maxdepth 5 -name phandle 2>/dev/null | while read f; do
  v=$(od -An -tx1 "$f" 2>/dev/null | tr -d ' \n')
  if [ "$v" = "00000002" ]; then
    echo "  $f"
  fi
done

echo
echo "=== gpio_usage_mapping ==="
if [ -d /proc/device-tree/gpio_usage_mapping ]; then
  for f in /proc/device-tree/gpio_usage_mapping/*; do
    printf '  %s = ' "$(basename "$f")"
    od -An -tx1 "$f" 2>/dev/null | tr -d '\n'
    echo
  done
else
  echo "  (无)"
fi

echo
echo "=== /odm 节点列表 ==="
ls /proc/device-tree/odm 2>/dev/null | head -30
