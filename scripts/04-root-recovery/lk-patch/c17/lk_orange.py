from capstone import *
from capstone.arm import *
import struct
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
targets={0x4b8b8,0x4b8b9,0x4b908,0x4b909}
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail=True; md.skipdata=True
pend={}
hits=[]
for insn in md.disasm(d,0):
    if insn.id==0: pend.clear(); continue
    try: ops=insn.operands
    except Exception: continue
    mn=insn.mnemonic
    if mn.startswith("ldr") and len(ops)==2 and ops[1].type==ARM_OP_MEM and ops[1].mem.base==ARM_REG_PC:
        pool=((insn.address+4)&~3)+ops[1].mem.disp
        if 0<=pool<=len(d)-4:
            pend[insn.reg_name(ops[0].reg)]=(struct.unpack_from("<I",d,pool)[0], insn.address)
    elif "pc" in insn.op_str and len(ops)==2 and ops[0].type==ARM_OP_REG and ops[1].type==ARM_OP_REG:
        rn=insn.reg_name(ops[0].reg)
        if rn in pend:
            v,a=pend.pop(rn)
            tgt=((insn.address+4)&~3)+v
            if tgt in targets:
                hits.append((a, insn.address, tgt))
print("间接引用命中:", [(hex(a),hex(b),hex(t)) for a,b,t in hits])
# 另外看看 0x4b8b8 前面那段代码是什么函数
md2=Cs(CS_ARCH_ARM, CS_MODE_THUMB)
print("--- 0x4b700..0x4b8c0 概览 ---")
for i in md2.disasm(d[0x4b740:0x4b8c0],0x4b740):
    print("%#08x: %-9s %s"%(i.address,i.mnemonic,i.op_str))
