import struct
from capstone import *
P = r"E:\doubao\q2\f11\lk.img"
data = open(P, "rb").read()

strs = {"Orange State":0xbeebc, "dm-verity corruption":0xc9190,
        "Your device has been unlocked":0xbeecc, "Press power button":0xc91f4}

print("=== 直接搜 4 字节池值 ===")
for k, s in strs.items():
    for cand, tag in ((s, "raw"), (s | 0x0, "raw2")):
        pat = struct.pack("<I", cand)
        offs = []
        i = data.find(pat)
        while i >= 0:
            offs.append(i)
            i = data.find(pat, i+1)
        print(f"{k:32} {hex(s)} -> 池位置 {[hex(o) for o in offs][:8]}")

print("\n=== 反汇编 0xBEE00-0xBEF00 ===")
md = Cs(CS_ARCH_ARM, CS_MODE_THUMB); md.skipdata = True
for insn in md.disasm(data[0xBEE00:0xBF000], 0xBEE00):
    print(f"0x{insn.address:06X}: {insn.mnemonic:10} {insn.op_str}")

print("\n=== 反汇编 0xC9100-0xC9260 ===")
for insn in md.disasm(data[0xC9100:0xC9260], 0xC9100):
    print(f"0x{insn.address:06X}: {insn.mnemonic:10} {insn.op_str}")
