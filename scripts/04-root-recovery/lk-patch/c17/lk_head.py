import struct, sys
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
print("size", len(d))
print("head16", d[:16].hex(), d[:4])
print("magic", d[:8])
for off in (0, 0x800, 0x1000, 0x2000, 0x8000):
    print(hex(off), d[off:off+16].hex())
