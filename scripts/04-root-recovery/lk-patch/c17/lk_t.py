from capstone import *
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
md=Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.detail=True
print("--- 0x2000 窗口 ---")
n=0
for i in md.disasm(d[0x2000:0x2040], 0x2000):
    print("%#06x %-10s %s"%(i.address,i.mnemonic,i.op_str)); n+=1
print("count", n)
md2=Cs(CS_ARCH_ARM, CS_MODE_THUMB)
tot=0
for i in md2.disasm(d, 0):
    tot+=1
print("全文件线性指令数:", tot)
