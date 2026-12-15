import zipfile,hashlib,os
p=r"E:\doubao\q2\rec\orangefox.zip"
z=zipfile.ZipFile(p)
out=r"E:\doubao\q2\rec\recovery_orangeFox.img"
with z.open("TWRP/recovery.img") as f, open(out,"wb") as g:
    h=hashlib.sha256()
    while True:
        b=f.read(1<<20)
        if not b: break
        g.write(b); h.update(b)
print("written", os.path.getsize(out), h.hexdigest())
