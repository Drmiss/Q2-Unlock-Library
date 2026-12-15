d=open(r"E:\doubao\q2\rec\stock-boot.img","rb").read()
print("stock size", len(d))
print("head magic", d[:8])
print("tail 64:", d[-64:])
i=d.rfind(b"AVBf")
print("AVBf at", i)
if i>0:
    import struct
    foot=d[i:]
    print("footer magic", foot[:4])
    ver=struct.unpack(">I", foot[4:8])[0]
    orig=struct.unpack(">Q", foot[8:16])[0]
    vb_off=struct.unpack(">Q", foot[16:24])[0]
    vb_size=struct.unpack(">Q", foot[24:32])[0]
    print(f"footer ver={ver} original_image_size={orig} vbmeta_offset={vb_off} vbmeta_size={vb_size}")
n=open(r"E:\doubao\q2\rec\new-boot-magisk27.img","rb").read()
print("v27 size", len(n))
i2=n.rfind(b"AVBf")
print("v27 AVBf at", i2)
print("v27 tail 64:", n[-64:])
