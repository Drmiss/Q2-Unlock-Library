from capstone import *
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB)
for i in md.disasm(d[0x59260:0x59460], 0x59260):
    print("%#08x: %-10s %s"%(i.address,i.mnemonic,i.op_str))
