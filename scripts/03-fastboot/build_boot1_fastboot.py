# -*- coding: utf-8 -*-
"""Build fastboot-enabling BOOT_1 from the official C.17 preloader, cross-checked by upstream script."""
import hashlib, os, subprocess, sys, tempfile, shutil, zipfile
from pathlib import Path

ROOT = Path(r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide")
UP = ROOT / 'third_party' / 'path_preloader.py'
OUTDIR = Path(r"E:\doubao\q2\preloader"); OUTDIR.mkdir(parents=True, exist_ok=True)
OTA = Path(r"E:\doubao\q2\ota\ota_downgrade.zip")

def sha(b): return hashlib.sha256(b).hexdigest()

# 1) 用官方 C.17 preloader 组成 4MB 干净 boot1
pre = zipfile.ZipFile(OTA).read('preloader_ufs.img')
src = pre + b'\x00' * (0x400000 - len(pre))
(OUTDIR / 'boot1-original-C17.bin').write_bytes(src)
print('input  len', len(src), 'sha', sha(src))

# 2) 我的实现（与 q2_tools.layout_patch 同算法，去掉哈希门禁）
def transform(original):
    assert len(original) == 0x400000
    assert original.startswith(b'COMBO_BOOT')
    assert original[0x200:0x208] == b'BRLYT\0\0\0'
    assert original.find(b'AND_ROMINFO_v') == 0x131c
    assert original[0x1368] == 0x22
    assert original[0x20d] * 256 == 0x1000
    raw = original[0x1000:-0x3000]
    out = bytearray(original)
    out[0x1000:] = b'\0' * (len(out) - 0x1000)
    out[0x2000:0x2000 + len(raw)] = raw
    for idx, val in ((0x20d, 0x20), (0x21d, 0x20), (0x211, 0x10), (0x212, 0x10), (0x221, 0x10), (0x222, 0x10)):
        out[idx] = val
    out[0x1000:0x1078] = original[0x131c:0x1394]
    out[0x104c] = 0
    out = bytes(out)
    assert out[0x2000:0x2000 + len(raw)] == raw
    return out

mine = transform(src)
print('mine   len', len(mine), 'sha', sha(mine))

# 3) 上游脚本独立复算
with tempfile.TemporaryDirectory(prefix='q2pf-') as tmp:
    tmp = Path(tmp)
    (tmp / 'in.bin').write_bytes(src)
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(UP), 'in.bin', 'out.bin'],
                       cwd=tmp, input='\n\n\n\n', capture_output=True, text=True, encoding='utf-8', timeout=60)
    produced = tmp / 'preloader_path' / 'out.bin'
    print('upstream rc', r.returncode, 'exists', produced.exists())
    if r.returncode or not produced.exists():
        print(r.stdout[-2000:]); print(r.stderr[-2000:])
        raise SystemExit('upstream failed')
    up = produced.read_bytes()

print('upstream len', len(up), 'sha', sha(up))
print('MATCH mine == upstream :', up == mine)

(OUTDIR / 'boot1-fastboot.bin').write_bytes(mine)
print('saved', OUTDIR / 'boot1-fastboot.bin')

# 4) 与备份的 boot2 比对，确认双份是否同源
import hashlib as H
for n in ('boot1.bin', 'boot2.bin'):
    p = ROOT / 'private' / n
    if p.exists():
        b = p.read_bytes()
        print(n, len(b), sha(b), 'same as C17-preloader-padded:', b == src)
