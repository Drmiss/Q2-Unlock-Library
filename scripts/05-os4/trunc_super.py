import struct, mmap, os
src = r'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img'
dst = r'E:\doubao\q2\f13\super_trunc.img'
BLK = 4096

with open(src, 'rb') as f:
    magic, major, minor, fhsz, chsz, blk = struct.unpack('<IHHHHI', f.read(16))
    tb, tc, ck = struct.unpack('<III', f.read(12))
    f.seek(0)
    hdr = f.read(fhsz)
    chunks = []
    pos = fhsz
    out = 0
    last_end = 0
    f.seek(pos)
    for i in range(tc):
        t, r, sz, tot = struct.unpack('<HHII', f.read(chsz))
        if t == 0xCAC1:
            chunks.append((out, sz, 'RAW', pos + chsz)); pos += tot; last_end = (out + sz) * BLK
        elif t == 0xCAC2:
            fv = f.read(4); chunks.append((out, sz, 'FILL', fv)); pos += chsz + 4; last_end = (out + sz) * BLK
        elif t == 0xCAC3:
            chunks.append((out, sz, 'CARE', None)); pos += chsz
        elif t == 0xCAC4:
            pos += chsz + 4
        out += sz
        f.seek(pos)
    total_blocks = out

target_blocks = last_end // BLK
print('原 total_blks=%d (%.2f GiB), 数据末块=%d (%.2f GiB)' % (total_blocks, total_blocks*BLK/1024**3, target_blocks, target_blocks*BLK/1024**3))

# 只保留 target_blocks 以内的 chunk，其余丢弃
new = []
acc = 0
for o, sz, t, extra in chunks:
    if o >= target_blocks:
        break
    if o + sz > target_blocks:
        sz = target_blocks - o
        if t == 'FILL':
            extra = extra
        else:
            pass
    new.append((o, sz, t, extra))
    acc += sz
print('新 chunk 数=%d, 覆盖块=%d' % (len(new), acc))

# 写新稀疏头
with open(dst, 'wb') as d, open(src, 'rb') as f:
    d.write(struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, fhsz, chsz, BLK, target_blocks, len(new), 0))
    for o, sz, t, extra in new:
        if t == 'RAW':
            d.write(struct.pack('<HHII', 0xCAC1, 0, sz, chsz + sz * BLK))
            f.seek(extra); left = sz * BLK
            while left:
                b = f.read(min(left, 8 << 20)); d.write(b); left -= len(b)
        elif t == 'FILL':
            d.write(struct.pack('<HHII', 0xCAC2, 0, sz, chsz + 4)); d.write(extra)
        elif t == 'CARE':
            d.write(struct.pack('<HHII', 0xCAC3, 0, sz, chsz))
st = os.path.getsize(dst)
print('输出 %s  %.2f GiB' % (dst, st / 1024**3))
