import struct
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
S1=711880   # Orange State
S2=750196   # dm-verity corruption
cands={}
for off in range(0, len(d)-4, 4):
    v=struct.unpack_from("<I", d, off)[0]
    if 0x40000000 <= v <= 0x60000000:
        base=v-S1
        if base % 0x1000 == 0:
            cands.setdefault(base, []).append(off)
print("可能的加载基址候选（以 Orange State 反推）:", {hex(k):len(v) for k,v in cands.items()})
# 对每个候选基址，检查是否同时存在指向 dm-verity 字符串的 dword
for base, offs in cands.items():
    target=base+S2
    hits=[o for o in range(0,len(d)-4,4) if struct.unpack_from("<I",d,o)[0]==target]
    print(hex(base), "orange xref offs:", [hex(o) for o in offs][:8], "| dmverity xref offs:", [hex(o) for o in hits][:8])
