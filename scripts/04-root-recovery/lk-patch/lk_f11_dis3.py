from capstone import *
import struct
P = r"E:\doubao\q2\f11\lk.img"
d = open(P, "rb").read()
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.skipdata = True

for name, start, end in (("OrangeState", 0x056A3C, 0x056B20),
                         ("bootIn5s", 0x056C04, 0x056CE0),
                         ("dmVerity", 0x06D08C, 0x06D1B0)):
    print("="*20, name, hex(start))
    for insn in md.disasm(d[start:end], start):
        print(f"0x{insn.address:06X}: {insn.bytes.hex():12} {insn.mnemonic:8} {insn.op_str}")
