import struct
p = r'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img'
BLK = 4096
fh = open(p, 'rb')
magic, major, minor, fhsz, chsz, blk = struct.unpack('<IHHHHI', fh.read(16))
tb, tc, ck = struct.unpack('<III', fh.read(12))
cmap = []
pos, o = fhsz, 0
for _ in range(tc):
    fh.seek(pos)
    t, r, sz, tot = struct.unpack('<HHII', fh.read(chsz))
    if t == 0xCAC1:
        cmap.append((o, sz, 'RAW', pos + chsz)); pos += tot
    elif t == 0xCAC2:
        cmap.append((o, sz, 'FILL', fh.read(4))); pos += chsz + 4
    elif t == 0xCAC3:
        cmap.append((o, sz, 'CARE', None)); pos += chsz
    elif t == 0xCAC4:
        pos += chsz + 4
    o += sz

def rd(ob, nb):
    buf = bytearray(nb * BLK); end = ob + nb
    for o, sz, t, extra in cmap:
        if o >= end: break
        if o + sz <= ob: continue
        lo, hi = max(o, ob), min(o + sz, end)
        dst, n = (lo - ob) * BLK, (hi - lo) * BLK
        if t == 'RAW':
            fh.seek(extra + (lo - o) * BLK); buf[dst:dst + n] = fh.read(n)
        elif t == 'FILL':
            buf[dst:dst + n] = extra * (n // 4)
    return bytes(buf)

m = rd(3, 16)
tbl = m[128:668]
def desc(off): return struct.unpack('<III', m[off:off + 12])
pt_off, pt_n, pt_e = desc(80)
et_off, et_n, et_e = desc(92)
parts = []
for i in range(pt_n):
    e = tbl[pt_off + i * pt_e: pt_off + (i + 1) * pt_e]
    nm = e[:36].split(b'\0')[0].decode()
    fext, ncnt, gidx = struct.unpack('<III', e[40:52])
    x = tbl[et_off + fext * et_e: et_off + (fext + 1) * et_e]
    nsec, ttype, tdata, tsrc = struct.unpack('<QIQI', x[:24])
    parts.append((nm, tdata, nsec))

for nm, start_sec, nsec in parts:
    # ext4 superblock 在分区内偏移 1024，卷标在 sb+0x78
    start_blk = start_sec // 8  # 512B 扇区 -> 4096B 块
    sb = rd(start_blk, 2)[1024:1024 + 1024]
    m2 = struct.unpack('<H', sb[0x38:0x3a])[0]
    lbl = sb[0x78:0x78 + 16].split(b'\0')[0].decode(errors='replace')
    print('%-12s ext4_magic=%04x volume_label=%-16s start_sec=%d size=%.2fGiB' % (nm, m2, lbl, start_sec, nsec * 512 / 1024**3))

