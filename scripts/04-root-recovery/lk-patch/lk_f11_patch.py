import hashlib
src = r"E:\doubao\q2\f11\lk.img"          # F.11 原厂 lk
dst = r"E:\doubao\q2\f11\lk_f11_nowarn.bin"
d = bytearray(open(src, "rb").read())

patch = {0x56A3C: b"\x08\xb5", 0x56C04: b"\x08\xb5", 0x6D08C: b"\x30\xb5"}
for off, expect in patch.items():
    assert bytes(d[off:off+2]) == expect, (hex(off), d[off:off+2].hex())
    d[off:off+4] = b"\x00\x20\x70\x47"   # movs r0,#0 ; bx lr
    print(f"0x{off:06X}: {expect.hex()} -> 00207047")

open(dst, "wb").write(d)
print("输出", dst, len(d))
print("原厂 md5 ", hashlib.md5(open(src,'rb').read()).hexdigest().upper())
print("补丁 md5 ", hashlib.md5(d).hexdigest().upper())
print("差异字节数", sum(1 for i in range(len(d)) if d[i] != open(src,'rb').read()[i]))
for off in patch:
    print(f"  0x{off:06X}: {bytes(d[off:off+8]).hex()}")
