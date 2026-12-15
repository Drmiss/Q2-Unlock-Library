import struct, sys, os

MAGIC = b'\xd0\x0d\xfe\xed'

def parse_fdt(buf, base):
    if buf[base:base+4] != MAGIC:
        return None
    totalsize, off_struct, off_strings, off_rsvmap, version, lastcomp = struct.unpack('>6I', buf[base+4:base+28])
    if totalsize <= 0 or base + totalsize > len(buf) + 8:
        return None
    p = base + off_struct
    strings = base + off_strings
    nodes = []
    stack = []
    cur = None
    while p < base + totalsize:
        tok = struct.unpack('>I', buf[p:p+4])[0]
        p += 4
        if tok == 1:  # BEGIN_NODE
            end = buf.index(b'\x00', p)
            name = buf[p:end].decode('utf-8', 'replace')
            p = end + 1
            cur = {'name': name, 'path': '/' + '/'.join([n['name'] for n in stack] + [name]) if name else '/'.join([n['name'] for n in stack]), 'props': {}}
            nodes.append(cur)
            stack.append(cur)
        elif tok == 2:  # END_NODE
            if stack:
                stack.pop()
            cur = stack[-1] if stack else None
        elif tok == 3:  # PROP
            ln, nameoff = struct.unpack('>II', buf[p:p+8])
            p += 8
            val = buf[p:p+ln]
            p += ln
            p = (p + 3) & ~3
            nend = buf.index(b'\x00', strings + nameoff)
            pname = buf[strings+nameoff:nend].decode('utf-8', 'replace')
            if stack:
                stack[-1]['props'][pname] = val
        elif tok == 4:  # NOP
            continue
        elif tok == 9:  # END
            break
        else:
            break
    return nodes

def hexs(b):
    return ' '.join('%02x' % x for x in b[:32])

def scan(path, want=('kpd_volume', 'keypad', 'VOLUME_')):
    buf = open(path, 'rb').read()
    print('=' * 70)
    print('FILE', path, 'size', len(buf))
    # find all FDT headers
    idx = 0
    found = 0
    while True:
        i = buf.find(MAGIC, idx)
        if i < 0:
            break
        idx = i + 4
        nodes = parse_fdt(buf, i)
        if not nodes:
            continue
        hit = [n for n in nodes if any(w in n['name'] or w in n['path'] for w in want)]
        if hit:
            found += 1
            print('  FDT@0x%x nodes=%d  hits=%d' % (i, len(nodes), len(hit)))
            for n in hit:
                print('   NODE', n['path'])
                inter = n['props'].get('interrupts')
                comp = n['props'].get('compatible', b'')
                print('     compatible=%s' % comp.replace(b'\x00', b'|').decode('utf-8', 'replace'))
                if inter:
                    vals = [struct.unpack('>I', inter[k:k+4])[0] for k in range(0, len(inter) - len(inter) % 4, 4)]
                    print('     interrupts=%s  (eint-candidate: %s)' % (vals, [v for v in vals if v > 8]))
                st = n['props'].get('status', b'')
                if st:
                    print('     status=%s' % st.replace(b'\x00', b'').decode('utf-8', 'replace'))
    if not found:
        print('  no FDT node hits')

for f in sys.argv[1:]:
    if os.path.exists(f):
        scan(f)
    else:
        print('missing', f)
