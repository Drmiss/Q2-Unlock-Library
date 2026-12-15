import struct
p=r"E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images\super.img"
f=open(p,"rb")
h=f.read(28)
magic,maj,minr,fhs,chs,blk,tblk,tch,ck=struct.unpack("<IHHHHIIII",h)
tot=0
for i in range(tch):
    t,res,a,b=struct.unpack("<HHII",f.read(12))
    blocks=a; csz=b
    f.seek(csz-12,1)
    tot+=blocks
print("sum_blocks",tot,"header_total",tblk,"equal",tot==tblk)
print("raw_GiB %.2f"%(tot*blk/1024**3), "raw_bytes",tot*blk)
f.close()
