import struct, hashlib, gzip, io, zlib, sys, os, re

def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest(), os.path.getsize(p)

def boot_parts(path):
    d = open(path, 'rb').read(4096)
    magic = d[:8]
    out = {'magic': magic.hex()}
    if magic == b'ANDROID!':
        (kern_size, kern_addr, ram_size, ram_addr, second_size, second_addr,
         tags_addr, page_size, hdr_version, os_version) = struct.unpack('>10I', d[8:48])
        out.update(page=page_size, hdr=hdr_version, kern_size=kern_size,
                   ram_size=ram_size, second_size=second_size)
    return out

def extract_kernel(path):
    d = open(path, 'rb').read()
    page = 2048
    magic = d[:8]
    if magic != b'ANDROID!':
        return None, 'no ANDROID! magic: %s' % magic.hex()
    kern_size = struct.unpack('>I', d[8:12])[0]
    page = struct.unpack('>I', d[36:40])[0] or 2048
    start = page
    blob = d[start:start + kern_size]
    # try gzip / lz4 / raw
    tags = []
    if blob[:2] == b'\x1f\x8b':
        try:
            data = gzip.decompress(blob)
            tags.append(('gzip', len(data), data))
        except Exception as e:
            tags.append(('gzip-fail', 0, b''))
    if blob[:4] == b'\x04\x22\x4d\x18':
        tags.append(('lz4', 0, blob))
    tags.append(('raw', len(blob), blob))
    return tags, None

KEYS = [b'kpd_volumeup', b'kpd_vol_up', b'mtk-kpd-vol-up', b'vol_up_irq',
        b'kpd_volumedown', b'mtk-kpd-vol-down', b'volumeup', b'VOLUMEUP']

def scan_blob(name, data):
    print('  -- scanning', name, 'len=%d' % len(data))
    for k in KEYS:
        n = data.count(k)
        if n:
            print('     %-20s hits=%d' % (k.decode(), n))

for label, path in [
    ('PORT boot', r'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\boot.img'),
    ('STOCK F11 boot', r'E:\doubao\q2\f11\boot.img'),
    ('PORT dtbo', r'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\dtbo.img'),
    ('STOCK F11 dtbo', r'E:\doubao\q2\f11\dtbo.img'),
    ('STOCK F11 lk', r'E:\doubao\q2\f11\lk.img'),
    ('PORT lk?', r'E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\lk.img'),
]:
    if not os.path.exists(path):
        print(label, '-> missing', path)
        continue
    h, sz = md5(path)
    print(label, 'size=%d md5=%s' % (sz, h))
    if 'boot' in label:
        print('  header:', boot_parts(path))
        tags, err = extract_kernel(path)
        if err:
            print('  ERR', err); continue
        for tname, ln, data in tags:
            if tname in ('lz4',):
                print('  --', tname, 'compressed, skip'); continue
            if tname.endswith('fail'):
                print('  -- gzip decompress failed'); continue
            scan_blob(tname, data)
    else:
        blob = open(path, 'rb').read()
        scan_blob('raw', blob)
