import re
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
print("--- 含 .c 的文件名线索 ---")
for m in re.finditer(rb"[A-Za-z0-9_/\\-]{3,40}\.c\b", d):
    print(hex(m.start()), m.group().decode(errors="replace"))
