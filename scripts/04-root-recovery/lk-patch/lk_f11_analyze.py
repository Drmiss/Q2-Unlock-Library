import struct, sys
from capstone import *

P = r"E:\doubao\q2\f11\lk.img"
data = open(P, "rb").read()
print("size", len(data), "magic", data[:4].hex())

def find(b, start=0):
    out = []
    i = start
    while True:
        i = data.find(b, i)
        if i < 0:
            break
        out.append(i)
        i += 1
    return out

targets = {}
for s in (b"Orange State", b"dm-verity corruption", b"Your device has been unlocked",
          b"Press power button", b"5 seconds", b"Your device will boot"):
    offs = find(s)
    targets[s.decode()] = offs
    print(f"{s.decode():32} -> {[hex(o) for o in offs]}")

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
md.skipdata = True
md.detail = False

strset = {}
for k, v in targets.items():
    for o in v:
        strset[o] = k

hits = []
for insn in md.disasm(data, 0):
    m = insn.mnemonic
    ops = insn.op_str
    # adr / add rX, pc, #imm
    if m in ("adr", "add") and "pc" in ops:
        try:
            imm = int(ops.split("#")[-1], 0)
        except Exception:
            continue
        tgt = insn.address + 4 + imm
        if m == "adr":
            tgt = (insn.address + 4) & ~3
            try:
                imm = int(ops.split("#")[-1], 0)
            except Exception:
                continue
            tgt = ((insn.address + 4) & ~3) + imm
        if tgt in strset:
            hits.append((insn.address, m, ops, tgt, strset[tgt]))
    elif m == "ldr" and "pc" in ops and "#" in ops:
        try:
            imm = int(ops.split("#")[-1], 0)
        except Exception:
            continue
        pool = ((insn.address + 4) & ~3) + imm
        if pool + 4 <= len(data):
            v = struct.unpack_from("<I", data, pool)[0]
            # PIC: 池里可能是文件偏移，也可能是运行时地址；低 24 位比对
            if v in strset or (v & 0xFFFFFF) in strset or (v & 0xFFFFF) in strset:
                hits.append((insn.address, m, ops, pool, strset.get(v) or strset.get(v & 0xFFFFFF) or strset.get(v & 0xFFFFF)))

print("\n=== 引用命中 ===")
for h in hits:
    print(f"instr @0x{h[0]:06X}  {h[1]} {h[2]:28} -> str/off {hex(h[3]) if isinstance(h[3], int) else h[3]}  [{h[4]}]")

# 找函数入口：从命中点向前找最近的 push {...lr}
print("\n=== 函数入口候选 ===")
funcs = set()
for h in hits:
    a = h[0]
    best = None
    for back in range(0, 400, 2):
        p = a - back
        if p < 0:
            break
        w16 = struct.unpack_from("<H", data, p)[0]
        # 16-bit push {.., lr}: 1011 010x xxxx xxxx  0xB5xx, 且 bit8=1 表示 LR
        if (w16 & 0xFF00) == 0xB500 and (w16 & 0x0100):
            best = p
            break
        # 32-bit push.w: 2D E9 xx xx (little endian: b'\x2d\xe9') 且寄存器列表含 lr (bit14)
        if p + 4 <= len(data):
            w32 = struct.unpack_from("<I", data, p)[0]
            if (w32 & 0xFFFF) == 0xE92D:
                regs = (w32 >> 16) & 0xFFFF
                if regs & (1 << 14):
                    best = p
                    break
    if best is not None:
        funcs.add((best, h[4]))
print("函数入口:", [(hex(f), s) for f, s in sorted(funcs)])

print("\n=== 入口处字节 ===")
for f, s in sorted(funcs):
    print(f"0x{f:06X}  {data[f:f+8].hex()}  ({s})")
