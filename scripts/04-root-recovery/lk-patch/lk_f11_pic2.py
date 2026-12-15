from capstone import *
from capstone.arm import *
import struct
P = r"E:\doubao\q2\f11\lk.img"
d = open(P, "rb").read()

targets = {
 0xbeebc: "Orange State",
 0xbeecc: "unlocked...",
 0xbef00: "will boot in",
 0xbee4b: "5 seconds(1)",
 0xbef19: "5 seconds(2)",
 0xbefcf: "5 seconds(3)",
 0xc9190: "dm-verity corruption",
 0xc91f4: "Press power button",
}

md = Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail = True; md.skipdata = True
pend = {}
hits = []
cnt = 0
for insn in md.disasm(d, 0):
    cnt += 1
    if insn.id == 0:
        pend.clear(); continue
    try:
        ops = insn.operands
    except Exception:
        continue
    mn = insn.mnemonic
    if mn.startswith("ldr") and len(ops) == 2 and ops[1].type == ARM_OP_MEM and ops[1].mem.base == ARM_REG_PC:
        pool = ((insn.address + 4) & ~3) + ops[1].mem.disp
        if 0 <= pool <= len(d) - 4:
            pend[insn.reg_name(ops[0].reg)] = (struct.unpack_from("<I", d, pool)[0], insn.address, pool)
    elif mn.startswith("add") and len(ops) == 2 and ops[0].type == ARM_OP_REG and ops[1].type == ARM_OP_REG:
        if ops[1].reg != ARM_REG_PC:
            continue
        rn = insn.reg_name(ops[0].reg)
        if rn in pend:
            v, a, pool = pend.pop(rn)
            tgt = ((insn.address + 4) & ~3) + v
            if tgt in targets:
                hits.append((a, insn.address, pool, tgt, targets[tgt]))

print("指令总数", cnt, "命中", len(hits))
for h in hits:
    print("str@%#08x pool@%#08x ldr@%#08x add@%#08x  %s" % (h[3], h[2], h[0], h[1], h[4]))

def find_func(addr):
    for back in range(0, 0x400, 2):
        p = addr - back
        if p < 0: break
        w16 = struct.unpack_from("<H", d, p)[0]
        if (w16 & 0xFF00) == 0xB500 and (w16 & 0x0100):
            return p, "push16"
        if p + 4 <= len(d):
            w32 = struct.unpack_from("<I", d, p)[0]
            if (w32 & 0xFFFF) == 0xE92D and ((w32 >> 16) & 0xFFFF) & (1 << 14):
                return p, "push32"
    return None, None

print("\n=== 函数入口 ===")
seen = set()
for a, b, pool, tgt, name in hits:
    f, kind = find_func(a)
    if f is None:
        print(f"{name:24} 未找到入口 (ldr@0x{a:06X})")
        continue
    key = (f, name.split()[0])
    if f in seen: continue
    seen.add(f)
    print(f"{name:24} 入口 0x{f:06X} [{kind}] 首字节 {d[f:f+8].hex()}   (引用 ldr@0x{a:06X})")
