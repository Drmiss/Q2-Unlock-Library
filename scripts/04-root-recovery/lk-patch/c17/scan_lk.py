import re
p=r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\lk.bin"
d=open(p,"rb").read()
print("lk size", len(d))
pats=[b"dm-verity corruption", b"Your device is corrupt", b"Press power button", b"Orange State", b"orange_state",
      b"Your device has been unlocked", b"Device is unlocked", b"can't be trusted", b"5 seconds"]
for s in pats:
    idx=[m.start() for m in re.finditer(re.escape(s), d)]
    print(f"{s!r}: {idx[:6]}  count={len(idx)}")
