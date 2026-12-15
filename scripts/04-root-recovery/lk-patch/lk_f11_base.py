import struct
from collections import Counter, defaultdict
P = r"E:\doubao\q2\f11\lk.img"
data = open(P, "rb").read(); n = len(data)

strs = {
 "Orange State": 0xbeebc,
 "unlocked...": 0xbeecc,
 "boot in 5 seconds": 0xbef00,
 "5s@a": 0xbee4b, "5s@b": 0xbef19, "5s@c": 0xbefcf,
 "dm-verity corruption": 0xc9190,
 "Press power button": 0xc91f4,
}

words = [(off, struct.unpack_from("<I", data, off)[0]) for off in range(0, n-4, 4)]
addr_like = [(off, v) for off, v in words if 0x40000000 <= v < 0x70000000]
print("地址型池值个数:", len(addr_like))

# 对每个候选基址，统计能对上多少个字符串
hits = Counter()
detail = defaultdict(list)
for off, v in addr_like:
    for name, s in strs.items():
        base = v - s
        if base % 0x1000 == 0:
            hits[base] += 1
            detail[base].append((off, v, name))

print("\n=== 基址候选（对齐到 4KB，命中数 >=2）===")
for base, c in hits.most_common(12):
    if c >= 2:
        print(f"基址 {base:#010x}: 命中 {c}  -> {[d[2] for d in detail[base]]}")
        for off, v, name in detail[base][:6]:
            print(f"    pool@0x{off:06X} = {v:#010x}  ({name})")

print("\n=== 不加对齐要求时的 Top ===")
hits2 = Counter()
for off, v in addr_like:
    for name, s in strs.items():
        hits2[v - s] += 1
for base, c in hits2.most_common(8):
    print(f"基址 {base:#010x}: {c}")
