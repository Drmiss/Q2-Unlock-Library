import struct
p=r"E:\doubao\q2\f13\super_trunc.img"
f=open(p,"rb")
magic,major,minor,fhsz,chsz,blk,tb,tc,ck=struct.unpack("<IHHHHIIII",f.read(28))
print("blk=%d total_blks=%d chunks=%d"%(blk,tb,tc))
f.seek(fhsz); pos=fhsz; mx=0; mxb=0
for i in range(tc):
    t,r,sz,tot=struct.unpack("<HHII",f.read(chsz))
    if tot>mx: mx=tot; mxb=sz*blk; mi=i
    pos+=tot
    if i<tc-1: f.seek(pos)
print("最大 chunk 文件体=%d 字节 (%.1f MB), 对应块=%.1f MB, idx=%d"%(mx,mx/1048576,mxb/1048576,mi))
