from capstone import *
from capstone.arm import *
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
targets_off=[711880, 750196, 711896, 750220, 711767, 750296]
for base in (0x4c3d2000, 0x4c45c000, 0x4c400000):
    md=Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail=True; md.skipdata=True
    targets={base+t for t in targets_off}
    hits=[]
    for insn in md.disasm(d, base):
        if insn.id==0: continue
        try: ops=insn.operands
        except Exception: continue
        for op in ops:
            if op.type==ARM_OP_IMM and op.imm in targets:
                hits.append((insn.address-base, insn.mnemonic, insn.op_str, op.imm-base))
            elif op.type==ARM_OP_MEM and op.mem.base==ARM_REG_PC:
                pc=(insn.address+4)&0xffffffff
                tgt=pc+op.mem.disp
                if tgt in targets:
                    hits.append((insn.address-base, insn.mnemonic, insn.op_str, tgt-base))
    print("base", hex(base), "hits", len(hits))
    for h in hits[:40]:
        print("   off %#08x  %-8s %-28s -> str@%#x" % h)
