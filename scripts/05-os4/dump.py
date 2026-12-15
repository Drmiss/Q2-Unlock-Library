import struct
p = r"E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img"
def out(i):
    with open(p,"rb") as fh:
        magic, major, minor, fhsz, chsz, blk = struct.unpack("<IHHHHI", fh.read(16))
        tb, tc, ck = struct.unpack("<III", fh.read(12))
        cmap=[]; pos=fhsz; o=0
        for _ in range(tc):
            fh.seek(pos); t,r,sz,tot=struct.unpack("<HHII", fh.read(chsz))
            if t==0xCAC1: cmap.append((o,sz,"RAW",pos+chsz)); pos+=tot
            elif t==0xCAC2: cmap.append((o,sz,"FILL",fh.read(4))); pos+=chsz+4
            elif t==0xCAC3: cmap.append((o,sz,"CARE",None)); pos+=chsz
            elif t==0xCAC4: pos+=chsz+4
            o+=sz
        buf=bytearray(blk); end=i+1
        for o,sz,t,extra in cmap:
            if o>i: break
            if o+sz<=i: continue
            if t=="RAW":
                fh.seek(extra); fh.read(blk)
                return fh.read(0) or None
        return None
# 直接逐块读
with open(p,"rb") as fh:
    magic, major, minor, fhsz, chsz, blk = struct.unpack("<IHHHHI", fh.read(16))
    tb, tc, ck = struct.unpack("<III", fh.read(12))
    cmap=[]; pos=fhsz; o=0
    for _ in range(tc):
        fh.seek(pos); t,r,sz,tot=struct.unpack("<HHII", fh.read(chsz))
        if t==0xCAC1: cmap.append((o,sz,"RAW",pos+chsz)); pos+=tot
        elif t==0xCAC2: cmap.append((o,sz,"FILL",fh.read(4))); pos+=chsz+4
        elif t==0xCAC3: cmap.append((o,sz,"CARE",None)); pos+=chsz
        elif t==0xCAC4: pos+=chsz+4
        o+=sz
    def blkread(i):
        for o,sz,t,extra in cmap:
            if o<=i<o+sz:
                if t=="RAW":
                    fh.seek(extra+(i-o)*blk); return fh.read(blk)
                if t=="FILL": return extra*(blk//4)
                return bytes(blk)
        return bytes(blk)
    for i in range(0,5):
        b=blkread(i)
        print("blk%d:"%i, b[:48].hex(" "))
    g=blkread(1)
    print("geo ints:", struct.unpack("<6I", g[:24]))
    m=blkread(3)
    print("meta hdr ints:", struct.unpack("<6I", m[:24]))
    print("meta first 96:", m[:96].hex(" "))
