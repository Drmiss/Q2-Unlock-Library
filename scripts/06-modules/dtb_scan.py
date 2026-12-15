import struct, sys, re

def parse_fdt(data, base=0):
    if data[base:base+4] != b'\xd0\x0d\xfe\xed':
        return None
    (magic, totalsize, off_struct, off_strings, off_rsv, version,
     lastcomp, bootcpu, size_strings, size_struct) = struct.unpack('>10I', data[base:base+40])
    struct_blk = data[base+off_struct: base+off_struct+size_struct]
    strings = data[base+off_strings: base+off_strings+size_strings]
    nodes = []
    stack = []
    i = 0
    cur = None
    while i < len(struct_blk):
        tok, = struct.unpack('>I', struct_blk[i:i+4]); i += 4
        if tok == 1:  # BEGIN_NODE
            end = struct_blk.index(b'\x00', i)
            name = struct_blk[i:end].decode('ascii', 'replace')
            i = end + 1
            if not name:
                name = '/'
            stack.append(name)
            cur = {'path': '/' + '/'.join([s for s in stack if s and s != '/']), 'props': {}}
            nodes.append(cur)
        elif tok == 2:  # END_NODE
            if stack: stack.pop()
        elif tok == 3:  # PROP
            ln, noff = struct.unpack('>II', struct_blk[i:i+8]); i += 8
            pname = strings[noff:strings.index(b'\x00', noff)].decode('ascii', 'replace')
            val = struct_blk[i:i+ln]; i += ln
            if cur is not None:
                cur['props'][pname] = val
        elif tok == 4:
            pass
        elif tok == 9:
            break
        else:
            break
    return nodes

def fmt(v):
    if len(v) >= 4 and len(v) % 4 == 0:
        ints = struct.unpack('>%dI' % (len(v)//4), v)
        if all(32 <= (x & 0xff) < 127 for x in ints) and all(x < 0x100 for x in ints):
            s = v.rstrip(b'\x00').decode('ascii', 'replace')
            if s and all(32 <= ord(c) < 127 for c in s):
                return '"%s" %s' % (s, list(ints))
        return '%s (n=%d)' % (list(ints), len(ints))
    s = v.rstrip(b'\x00')
    try:
        t = s.decode('ascii')
        if t and all(32 <= ord(c) < 127 or c in '\n\t' for c in t):
            return '"%s"' % t
    except Exception:
        pass
    return v.hex()

def scan(path, keywords):
    data = open(path, 'rb').read()
    print('=' * 78)
    print('FILE:', path, 'size=%d' % len(data))
    dts = []
    if data[:4] == b'\xd7\xb7\xab\x1e':
        (magic, hsize, esize, ecount, eoff, psize, pid) = struct.unpack('>7I', data[:28])
        print('DTBO header: entries=%d entry_size=%d total_size=%d page=%d id=%d' % (ecount, esize, hsize, psize, pid))
        for k in range(ecount):
            off, sz, idx = struct.unpack('>3I', data[eoff + k*esize: eoff + k*esize + 12])
            print('  entry %d: offset=%d size=%d id=%d' % (k, off, sz, idx))
            dts.append((off, sz))
    else:
        dts.append((0, len(data)))
    for idx, (off, sz) in enumerate(dts):
        nodes = parse_fdt(data[off:off+sz])
        if nodes is None:
            print('  [dtb %d] not a valid FDT at %d' % (idx, off))
            continue
        print('  [dtb %d] nodes=%d  @%d size=%d' % (idx, len(nodes), off, sz))
        for n in nodes:
            blob = n['path'] + ' ' + ' '.join(n['props'].keys())
            if any(kw.lower() in blob.lower() for kw in keywords):
                print('    NODE', n['path'])
                for pn, pv in n['props'].items():
                    print('       %-34s = %s' % (pn, fmt(pv)[:200]))

if __name__ == '__main__':
    kw = sys.argv[2].split(',') if len(sys.argv) > 2 else ['kpd', 'keypad', 'vol']
    scan(sys.argv[1], kw)
