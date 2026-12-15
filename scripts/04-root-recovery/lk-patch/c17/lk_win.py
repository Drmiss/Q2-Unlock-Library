from capstone import *
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
for mode,name in ((CS_MODE_THUMB,"THUMB"),(CS_MODE_ARM,"ARM")):
    md=Cs(CS_ARCH_ARM, mode)
    print("="*20, name)
    start=0xc4300; end=0xc4490
    for i in md.disasm(d[start:end], start):
        print("%#08x: %-8s %s"%(i.address,i.mnemonic,i.op_str))
