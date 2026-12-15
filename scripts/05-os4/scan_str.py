import mmap, struct
p = r'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img'
targets = [b'my_heytap', b'my_stock', b'my_product', b'my_bigball', b'PERM00', b'my_preload', b'my_manifest']
hits = {t: [] for t in targets}
with open(p, 'rb') as f:
    mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    n = len(mm)
    step = 64 * 1024 * 1024
    pos = 0
    tail = b''
    while pos < n:
        chunk = mm[pos:pos + step]
        buf = tail + chunk
        for t in targets:
            st = 0
            while True:
                i = buf.find(t, st)
                if i < 0: break
                hits[t].append(pos - len(tail) + i)
                st = i + 1
                if len(hits[t]) > 40: break
        tail = buf[-32:]
        pos += step
    mm.close()
for t in targets:
    print(t.decode(), len(hits[t]), '处', hits[t][:6])
