import shutil, hashlib
src=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
dst=r"E:\doubao\q2\rec\lk_patched_nowarn.bin"
d=bytearray(open(src,"rb").read())
# 0x4b8b8: 08 b5 -> movs r0,#0 ; bx lr
assert d[0x4b8b8:0x4b8ba] == b"\x08\xb5", d[0x4b8b8:0x4b8ba].hex()
d[0x4b8b8:0x4b8bc] = b"\x00\x20\x70\x47"
# 0x4b908: f0 b5 -> movs r0,#0 ; bx lr
assert d[0x4b908:0x4b90a] == b"\xf0\xb5", d[0x4b908:0x4b90a].hex()
d[0x4b908:0x4b90c] = b"\x00\x20\x70\x47"
open(dst,"wb").write(d)
print("written", dst, len(d))
print("md5", hashlib.md5(d).hexdigest().upper())
print("0x4b8b8:", bytes(d[0x4b8b8:0x4b8c8]).hex())
print("0x4b908:", bytes(d[0x4b908:0x4b918]).hex())
