import struct
f=open(r"E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img","rb")
magic,maj,minr,fhs,chs,blk,tblk,tch,ck=struct.unpack("<IHHHHIIII",f.read(28))
print("magic %x blk %d total_blks %d chunks %d file_hdr_sz %d chunk_hdr_sz %d"%(magic,blk,tblk,tch,fhs,chs))
tot=0; raw=0
for i in range(tch):
    t,res,csz,tsz=struct.unpack("<HHII",f.read(12))
    f.seek(csz-12,1)
    tot+=tsz
    if t==0xCAC1: raw+=tsz
print("sum chunks blocks",tot,"=> bytes",tot*blk, "%.2f GiB"%(tot*blk/1024**3))
print("raw-data bytes", raw*blk, "%.2f GiB"%(raw*blk/1024**3))
