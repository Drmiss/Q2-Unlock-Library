p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
print("0x4b8b8:", d[0x4b8b8:0x4b8c0].hex())
print("0x4b908:", d[0x4b908:0x4b910].hex())
