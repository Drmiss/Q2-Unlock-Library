from capstone import *
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB)
for i in md.disasm(d[0x4b820:0x4b9c0], 0x4b820):
    print("%#08x: %-10s %s"%(i.address,i.mnemonic,i.op_str))
