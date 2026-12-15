import struct, sys, os

MAGIC = b'\xd0\x0d\xfe\xed'

def parse(buf, base):
    if buf[base:base+4] != MAGIC:
        return None
    totalsize, off_struct, off_strings = struct.unpack('>3I', buf[base+4:base+16])
    if totalsize == 0 or base + totalsize > len(buf) + 16:
        return None
    p = base + off_struct
    strs = base + off_strings
    nodes, stack = [], []
    guard = 0
    while p + 4 <= len(buf) and p < base + totalsize and guard < 200000:
        guard += 1
        tok = struct.unpack('>I', buf[p:p+4])[0]
        p += 4
        if tok == 1:
            e = buf.index(b'\x00', p)
            nm = buf[p:e].decode('utf-8', 'replace')
            p = (e + 1 + 3) & ~3          # 名字按 4 字节对齐（关键修正）
            path = '/' + '/'.join([n['n'] for n in stack] + ([nm] if nm else []))
            cur = {'n': nm, 'path': path.replace('//', '/'), 'pr': {}, 'ph': None}
            nodes.append(cur); stack.append(cur)
        elif tok == 2:
            if stack: stack.pop()
        elif tok == 3:
            ln, no = struct.unpack('>II', buf[p:p+8]); p += 8
            val = buf[p:p+ln]; p = (p + ln + 3) & ~3
            e = buf.index(b'\x00', strs + no)
            pn = buf[strs+no:e].decode('utf-8', 'replace')
            if stack:
                stack[-1]['pr'][pn] = val
                if pn == 'phandle' and len(val) == 4:
                    stack[-1]['ph'] = struct.unpack('>I', val)[0]
        elif tok == 4:
            continue
        elif tok == 9:
            break
        else:
            break
    return nodes

def u32s(b):
    return [struct.unpack('>I', b[i:i+4])[0] for i in range(0, len(b) - len(b) % 4, 4)]

def show(nodes, tag):
    kw = ('kpd', 'keypad', 'eint', 'mt6358', 'mt6359', 'pwrap')
    hits = [n for n in nodes if any(k in n['path'].lower() for k in kw)]
    if not hits:
        return
    print('  [%s] nodes=%d hits=%d' % (tag, len(nodes), len(hits)))
    for n in hits:
        print('   %s   phandle=%s' % (n['path'], n['ph']))
        for pn, v in n['pr'].items():
            if pn in ('compatible', 'interrupts', 'interrupt-parent', 'status',
                      'mediatek,keys', 'mediatek,keypad-keys', 'keypad,num-keys'):
                try:
                    s = v.rstrip(b'\x00').decode('utf-8')
                    if s and all(32 <= ord(c) < 127 for c in s):
                        print('      %-20s "%s"' % (pn, s)); continue
                except Exception:
                    pass
                print('      %-20s %s' % (pn, u32s(v)))

def scan(path):
    buf = open(path, 'rb').read()
    print('=' * 74)
    print('FILE', path, 'size', len(buf))
    i, n = 0, 0
    while True:
        i = buf.find(MAGIC, i)
        if i < 0: break
        start = i; i += 4
        nodes = parse(buf, start)
        if nodes:
            n += 1
            show(nodes, 'FDT@0x%x' % start)
    print('  parsable FDT count:', n)

for f in sys.argv[1:]:
    if os.path.exists(f): scan(f)
    else: print('missing', f)
