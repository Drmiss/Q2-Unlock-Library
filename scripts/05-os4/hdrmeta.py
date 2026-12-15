import struct
p = r"E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img"
BLK=4096
fh=open(p,"rb")
magic,major,minor,fhsz,chsz,blk=struct.unpack("<IHHHHI",fh.read(16))
tb,tc,ck=struct.unpack("<III",fh.read(12))
cmap=[];pos,o=fhsz,0
for _ in range(tc):
    fh.seek(pos);t,r,sz,tot=struct.unpack("<HHII",fh.read(chsz))
    if t==0xCAC1: cmap.append((o,sz,"RAW",pos+chsz));pos+=tot
    elif t==0xCAC2: cmap.append((o,sz,"FILL",fh.read(4)));pos+=chsz+4
    elif t==0xCAC3: cmap.append((o,sz,"CARE",None));pos+=chsz
    elif t==0xCAC4: pos+=chsz+4
    o+=sz
def rd(ob,nb):
    buf=bytearray(nb*BLK);end=ob+nb
    for o,sz,t,extra in cmap:
        if o>=end:break
        if o+sz<=ob:continue
        lo,hi=max(o,ob),min(o+sz,end);dst,n=(lo-ob)*BLK,(hi-lo)*BLK
        if t=="RAW":
            fh.seek(extra+(lo-o)*BLK);buf[dst:dst+n]=fh.read(n)
        elif t=="FILL":
            buf[dst:dst+n]=extra*(n//4)
    return bytes(buf)
m=rd(3,16)
print("hdr[0:56] ",m[0:56].hex(" "))
print("hdr[56:128]",m[56:128].hex(" "))
print("tbl[128:184]",m[128:184].hex(" "))
for off in range(0,140,4):
    print(off, m[off:off+4].hex(), struct.unpack("<I",m[off:off+4])[0])
