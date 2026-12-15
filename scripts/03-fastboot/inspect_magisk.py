import zipfile
z=zipfile.ZipFile(r"E:\doubao\q2\rec\tools\magisk.zip")
for n in z.namelist():
    if n.startswith("assets/") or n.startswith("lib/arm64") or "update-binary" in n or n=="META-INF/com/google/android/update-binary":
        print(n, z.getinfo(n).file_size)
