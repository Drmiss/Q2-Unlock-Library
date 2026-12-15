import zipfile,os,shutil
src=r"E:\doubao\q2\rec\Magisk-v27.0.apk"
dst=r"E:\doubao\q2\rec\m27"
shutil.rmtree(dst, ignore_errors=True)
os.makedirs(dst)
z=zipfile.ZipFile(src)
z.extractall(dst)
need={
 "magiskboot": r"lib/arm64-v8a/libmagiskboot.so",
 "magiskinit": r"lib/arm64-v8a/libmagiskinit.so",
 "magisk64":   r"lib/arm64-v8a/libmagisk64.so",
 "magisk32":   r"lib/armeabi-v7a/libmagisk32.so",
 "magiskpolicy": r"lib/arm64-v8a/libmagiskpolicy.so",
 "busybox":    r"lib/arm64-v8a/libbusybox.so",
}
a=os.path.join(dst,"assets")
for name,rel in need.items():
    shutil.copy2(os.path.join(dst,rel.replace("/",os.sep)), os.path.join(a,name))
    print(name, os.path.getsize(os.path.join(a,name)))
print("assets:", sorted(os.listdir(a))[:20])
