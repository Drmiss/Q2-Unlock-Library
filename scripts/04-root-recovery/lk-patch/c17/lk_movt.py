from capstone import *
from capstone.arm import *
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
S1=711880; S2=750196
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail=True
lo={}
pairs=[]
recent=[]
for insn in md.disasm(d, 0):
    if insn.id==0:
        recent=[]; lo={}
        continue
    m=insn.mnemonic
    try: ops=insn.operands
    except Exception: continue
    if m.startswith("movw") and len(ops)==2 and ops[0].type==ARM_OP_REG and ops[1].type==ARM_OP_IMM:
        lo[insn.reg_name(ops[0].reg)]=(ops[1].imm, insn.address)
    elif m.startswith("movt") and len(ops)==2 and ops[0].type==ARM_OP_REG and ops[1].type==ARM_OP_IMM:
        rn=insn.reg_name(ops[0].reg)
        if rn in lo:
            va=(ops[1].imm<<16)|(lo[rn][0]&0xffff)
            pairs.append((lo[rn][1], insn.address, va))
            del lo[rn]
print("movw/movt 拼出的常量条数:", len(pairs))
cand=[]
for a,b,va in pairs:
    for S,name in ((S1,"Orange"),(S2,"dmverity")):
        base=va-S
        if 0x40000000<=base<0x60000000 and base%0x1000==0:
            cand.append((name, hex(base), hex(a), hex(b), hex(va)))
for c in cand: print(c)
