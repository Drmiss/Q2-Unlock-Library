from capstone import *
from capstone.arm import *
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
targets={0x4b8b8:"OrangeWarn", 0x4b908:"VerityWarn"}
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail=True; md.skipdata=True
found=[]
for insn in md.disasm(d, 0):
    if insn.id==0: continue
    if insn.mnemonic in ("bl","blx","b","bx"):
        try: ops=insn.operands
        except Exception: continue
        if len(ops)==1 and ops[0].type==ARM_OP_IMM and ops[0].imm in targets:
            found.append((insn.address, insn.mnemonic, targets[ops[0].imm]))
print("调用点:", len(found))
for a,m,n in found: print("%#08x %s -> %s"%(a,m,n))
