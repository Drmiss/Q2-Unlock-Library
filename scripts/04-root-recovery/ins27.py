import zipfile
z=zipfile.ZipFile(r"E:\doubao\q2\rec\Magisk-v27.0.apk")
for n in z.namelist():
    if n.startswith("lib/arm64") or n.startswith("lib/armeabi") or n.startswith("assets/") or "update-binary" in n:
        print(n, z.getinfo(n).file_size)
