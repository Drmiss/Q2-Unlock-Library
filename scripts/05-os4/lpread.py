import struct
p = r'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img'

with open(p, 'rb') as f:
    magic, major, minor, fhsz, chsz, blk = struct.unpack('<IHHHHI', f.read(16))
    tb, tc, ck = struct.unpack('<III', f.read(12))
    cmap = []
    pos = fhsz
    out = 0
    for i in range(tc):
        f.seek(pos)
        t, r, sz, tot = struct.unpack('<HHII', f.read(chsz))
        if t == 0xCAC1:
            cmap.append((out, sz, 'RAW', pos + chsz)); pos += tot
        elif t == 0xCAC2:
            cmap.append((out, sz, 'FILL', f.read(4))); pos += chsz + 4
        elif t == 0xCAC3:
            cmap.append((out, sz, 'CARE', None)); pos += chsz
        elif t == 0xCAC4:
            pos += chsz + 4
        out += sz
    print('sparse: blk=%d total_blks=%d (%.2f GiB) chunks=%d' % (blk, tb, tb*blk/1024**3, tc))

    def read_range(ob, nb):
        buf = bytearray(nb * blk)
        end = ob + nb
        for o, sz, t, extra in cmap:
            if o >= end: break
            if o + sz <= ob: continue
            lo = max(o, ob); hi = min(o + sz, end)
            dst = (lo-ob)*blk; n = (hi-lo)*blk
            if t == 'RAW':
                f.seek(extra + (lo-o)*blk); buf[dst:dst+n] = f.read(n)
            elif t == 'FILL':
                buf[dst:dst+n] = extra * (n//4)
        return bytes(buf)

    geo = read_range(1, 1)
    g_magic, g_struct, g_sum, g_max, g_slots, g_blk = struct.unpack('<IIIIII', geo[:24])
    print('geometry magic=%08x maxsz=%d slots=%d lblk=%d' % (g_magic, g_max, g_slots, g_blk))
    meta = read_range(3, 16)
    m_magic, m_ssz, m_sum, tables_size = struct.unpack('<IIII', meta[:16])
    print('metadata magic=%08x tables_size=%d' % (m_magic, tables_size))
    tbl = meta[16:16+tables_size]
    pt_off, pt_num, pt_esz = struct.unpack('<III', tbl[0:12])
    et_off, et_num, et_esz = struct.unpack('<III', tbl[12:24])
    gr_off, gr_num, gr_esz = struct.unpack('<III', tbl[24:36])
    print('pt(off=%d num=%d esz=%d) ext(off=%d num=%d esz=%d) grp(off=%d num=%d esz=%d)' % (pt_off, pt_num, pt_esz, et_off, et_num, et_esz, gr_off, gr_num, gr_esz))
    groups = []
    for i in range(gr_num):
        e = tbl[gr_off + i*gr_esz: gr_off + i*gr_esz + gr_esz]
        gname = e[:36].split(b'\x00')[0].decode()
        (gflags,) = struct.unpack('<I', e[36:40])
        (gmax,) = struct.unpack('<Q', e[40:48])
        groups.append(gname)
        print('group %-10s flags=0x%x max_size=%d (%.2f GiB)' % (gname, gflags, gmax, gmax/1024**3))
    total = 0
    print('\n%-16s %14s %10s %s' % ('name', 'size_bytes', 'group', 'extents(linear_sector+MB)'))
    for i in range(pt_num):
        e = tbl[pt_off + i*pt_esz: pt_off + i*pt_esz + pt_esz]
        nm = e[:36].split(b'\x00')[0].decode()
        (attr,) = struct.unpack('<I', e[36:40])
        (fext,) = struct.unpack('<I', e[40:44])
        (next_cnt,) = struct.unpack('<I', e[44:48])
        (gidx,) = struct.unpack('<I', e[48:52])
        parts = []
        sz = 0
        for j in range(next_cnt):
            x = tbl[et_off + (fext+j)*et_esz: et_off + (fext+j)*et_esz + et_esz]
            nsec, ttype, tdata, tsrc = struct.unpack('<QIQI', x[:24])
            parts.append('@%d+%.1fMB' % (tdata, nsec*512/1024/1024))
            sz += nsec*512
        total += sz
        print('%-16s %14d %10s %s' % (nm, sz, groups[gidx] if gidx < len(groups) else '?', ' '.join(parts)))
    print('\nsum_partitions=%.3f GiB (%d bytes)' % (total/1024**3, total))


