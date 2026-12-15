import struct
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
vals=[]
for off in range(0,len(d)-4,4):
    v=struct.unpack_from("<I",d,off)[0]
    if 0x40000000<=v<0x60000000: vals.append(v)
print("dwords in 0x4x range:", len(vals))
best=None
for base in range(0x4c000000,0x4c600000+1,0x1000):
    c=sum(1 for v in vals if 0x700000 <= v-base <= 0xC0000)
    if best is None or c>best[1]: best=(base,c)
print("最佳基址:", hex(best[0]), "命中数:", best[1])
# 用最佳基址打印落在 rodata 的引用位置分布
base=best[0]
hits=[]
for off in range(0,len(d)-4,4):
    v=struct.unpack_from("<I",d,off)[0]
    if 0x700000 <= v-base <= 0xC0000:
        hits.append((off, v-base))
print("引用总条数", len(hits))
print("前20条:", [(hex(o),hex(t)) for o,t in hits[:20]])
