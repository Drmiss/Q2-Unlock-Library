import zipfile,os
z=zipfile.ZipFile(r"E:\doubao\q2\rec\orangefox.zip")
names=[n for n in z.namelist() if n.lower().endswith(".zip") or "magisk" in n.lower()]
for n in names: print(n, z.getinfo(n).file_size)
os.makedirs(r"E:\doubao\q2\rec\tools", exist_ok=True)
for n in names:
    if n.lower().endswith(".zip"):
        out=os.path.join(r"E:\doubao\q2\rec\tools", os.path.basename(n))
        with z.open(n) as f, open(out,"wb") as g: g.write(f.read())
        print("extracted ->", out, os.path.getsize(out))
