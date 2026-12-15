from capstone import *
p=r"E:\doubao\q2\rec\lk_patched_nowarn.bin"
d=open(p,"rb").read()
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB)
for base in (0x4b8b8, 0x4b908):
    print("---", hex(base))
    for i in md.disasm(d[base:base+8], base):
        print("  %#08x: %-8s %s"%(i.address,i.mnemonic,i.op_str))
