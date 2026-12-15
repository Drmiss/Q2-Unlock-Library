import struct
from collections import defaultdict
P = r"E:\doubao\q2\f11\lk.img"
data = open(P, "rb").read()
n = len(data)

S1 = 0xbeebc   # Orange State
S2 = 0xc9190   # dm-verity corruption
S3 = 0xbeecc   # Your device has been unlocked
S4 = 0xc91f4   # Press power button
DELTA = S2 - S1

# 建立 4 字节对齐字索引
words = {}
for off in range(0, n - 4, 4):
    words[off] = struct.unpack_from("<I", data, off)[0]

by_val = defaultdict(list)
for off, v in words.items():
    by_val[v].append(off)

print("=== 找共享同一基址的池值对（差值 = %#x）===" % DELTA)
cands = []
vals = sorted(by_val)
for v in vals:
    for target in (v + DELTA, v - DELTA):
        if target in by_val:
            cands.append((v, target))
print("候选对数:", len(cands))
bases = []
for v1, v2 in cands[:200]:
    base = v1 - S1
    if base % 0x1000 == 0 and 0x40000000 <= base <= 0x60000000:
        bases.append((base, v1, v2))
for b in sorted(set(bases)):
    print(f"  基址 {b[0]:#010x}  池值 {b[1]:#010x} / {b[2]:#010x}")

if not bases:
    # 放宽：只按页对齐
    for v1, v2 in cands[:200]:
        base = v1 - S1
        if 0x40000000 <= base <= 0x60000000:
            bases.append((base, v1, v2))
    for b in sorted(set(bases))[:10]:
        print(f"  (放宽) 基址 {b[0]:#010x} 池值 {b[1]:#010x}/{b[2]:#010x}")

print("\n=== 用 16 位 ldr literal 反查引用 ===")
targets = {S1: "Orange State", S2: "dm-verity corruption", S3: "unlocked", S4: "Press power button"}
for base, _, _ in sorted(set(bases))[:3]:
    print(f"--- 假设基址 {base:#010x} ---")
    tvals = {base + s: s for s in targets}
    for p in range(0, n - 4, 2):
        w16 = struct.unpack_from("<H", data, p)[0]
        if (w16 & 0xF800) == 0x4800:      # ldr rX, [pc, #imm8*4]
            imm = (w16 & 0xFF) * 4
            pool = ((p + 4) & ~3) + imm
            if pool + 4 > n:
                continue
            v = struct.unpack_from("<I", data, pool)[0]
            if v in tvals:
                print(f"  instr 0x{p:06X}: ldr r{w16 & 7}, [pc,#{imm}] -> pool 0x{pool:06X} = {v:#010x}  [{targets[tvals[v]]}]")
