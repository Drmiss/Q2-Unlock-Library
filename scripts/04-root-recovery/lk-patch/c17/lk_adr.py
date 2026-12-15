from capstone import *
from capstone.arm import *
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
targets={711880:"OrangeState", 750196:"dmverity", 711896:"unlocked", 750220:"corrupt", 711767:"5sec_a", 750296:"presspwr"}
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail=True
hits=[]
for insn in md.disasm(d, 0):
    if insn.id==0: continue
    try: ops=insn.operands
    except Exception: continue
    has_pc = "pc" in insn.op_str
    if has_pc:
        for op in ops:
            if op.type==ARM_OP_IMM:
                for cand in (insn.address+op.imm, ((insn.address+3)//4)*4+4+op.imm, ((insn.address+3)//4)*4+op.imm):
                    if cand in targets:
                        hits.append((insn.address, insn.mnemonic, insn.op_str, targets[cand], cand))
print("hits", len(hits))
seen=set()
for h in hits:
    if h[0] in seen: continue
    seen.add(h[0])
    print("off %#08x  %-10s %-30s  -> %s" % h[:4])
