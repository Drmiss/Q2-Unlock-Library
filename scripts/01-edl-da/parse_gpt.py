import struct,sys
d=open(r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\gpt.bin","rb").read()
ent=d[1024:1024+128*128]
for i in range(128):
    e=ent[i*128:(i+1)*128]
    if e[:16]==b"\x00"*16: continue
    first,last=struct.unpack("<QQ",e[32:48])
    name=e[56:128].decode("utf-16-le").rstrip("\x00")
    if name in ("super","userdata","metadata","boot","lk"):
        print(f"{name:12} first={hex(first*512)} size={hex((last-first+1)*512)} ({(last-first+1)*512/1024**3:.2f} GiB)")
