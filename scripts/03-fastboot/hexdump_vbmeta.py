d=open(r"E:\doubao\q2\rec\vbmeta-head.bin","rb").read(256)
for i in range(0,len(d),16):
    chunk=d[i:i+16]
    print(f"{i:04x}  "+" ".join(f"{b:02x}" for b in chunk)+"  "+"".join(chr(b) if 32<=b<127 else "." for b in chunk))
