import struct
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
print("magic %08x  size %d  type %s" % (struct.unpack("<I",d[:4])[0], struct.unpack("<I",d[4:8])[0], d[8:12]))
# 找前面的 ASCII 名字/文件信息表
seg=d[:0x800]
import re
for m in re.finditer(rb"[ -~]{4,}", seg):
    print(hex(m.start()), m.group()[:40])
