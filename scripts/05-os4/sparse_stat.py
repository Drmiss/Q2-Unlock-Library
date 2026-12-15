import struct, sys, os
p = r'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img'
size = os.path.getsize(p)
f = open(p, 'rb')
magic, major, minor, fhsz, chsz, blk = struct.unpack('<IHHHHI', f.read(16))
tb, tc, ck = struct.unpack('<III', f.read(12))
print('magic=%08x ver=%d.%d fh=%d ch=%d blk=%d' % (magic, major, minor, fhsz, chsz, blk))
print('total_blks=%d (%.2f GiB) total_chunks=%d checksum=%08x' % (tb, tb*blk/1024**3, tc, ck))
print('file_size=%.2f GiB' % (size/1024**3))
f.seek(fhsz)
out_blk = 0
types = {0xCAC1:'RAW', 0xCAC2:'FILL', 0xCAC3:'DONT_CARE', 0xCAC4:'CRC32'}
stat = {}
last_data_end = 0
for i in range(tc):
    t, r, sz, tot = struct.unpack('<HHII', f.read(chsz))
    name = types.get(t, hex(t))
    stat[name] = stat.get(name, 0) + 1
    if t == 0xCAC1:
        f.seek(tot - chsz, 1); last_data_end = (out_blk + sz) * blk
    elif t == 0xCAC2:
        f.seek(4, 1); last_data_end = (out_blk + sz) * blk
    elif t == 0xCAC3:
        pass
    elif t == 0xCAC4:
        f.seek(4, 1)
    else:
        print('unknown chunk', hex(t)); break
    out_blk += sz
print('chunk types:', stat)
print('out_blk=%d (%.2f GiB) last_data_end=%.2f GiB' % (out_blk, out_blk*blk/1024**3, last_data_end/1024**3))
print('pos_after=%d file_size=%d' % (f.tell(), size))
f.close()
