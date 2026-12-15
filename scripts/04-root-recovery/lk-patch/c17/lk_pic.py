from capstone import *
from capstone.arm import *
import struct
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
S1=711880; S2=750196; S1b=711896; S2b=750220; S1c=711767; S2c=750296
T={S1:"Orange State", S1b:"unlocked...", S1c:"5 seconds(1)", S2:"dm-verity corruption", S2b:"corrupt...", S2c:"Press power button"}
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail=True; md.skipdata=True
pend={}  # reg -> (pool_value, addr)
hits=[]
insns=list(md.disasm(d, 0))
print("指令总数", len(insns))
for insn in insns:
    if insn.id==0:
        pend.clear(); continue
    try: ops=insn.operands
    except Exception: continue
    mn=insn.mnemonic
    if mn.startswith("ldr") and len(ops)==2 and ops[1].type==ARM_OP_MEM and ops[1].mem.base==ARM_REG_PC:
        pool=((insn.address+4)&~3)+ops[1].mem.disp
        if 0 <= pool <= len(d)-4:
            pend[insn.reg_name(ops[0].reg)]=(struct.unpack_from("<I",d,pool)[0], insn.address, pool)
    elif mn.startswith("add") and "pc" in insn.op_str and len(ops)==2 and ops[0].type==ARM_OP_REG and ops[1].type==ARM_OP_REG:
        rn=insn.reg_name(ops[0].reg)
        if rn in pend:
            v,a,pool=pend.pop(rn)
            tgt=((insn.address+4)&~3)+v
            if tgt in T:
                hits.append((a, insn.address, pool, tgt, T[tgt]))
for h in hits:
    print("str@%#08x  pool@%#08x  ldr@%#08x  add@%#08x  %s" % (h[3],h[2],h[0],h[1],h[4]))
print("命中数", len(hits))
