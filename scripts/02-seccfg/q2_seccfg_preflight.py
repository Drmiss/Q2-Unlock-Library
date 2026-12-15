# -*- coding: utf-8 -*-
"""Q2 seccfg preflight: read live seccfg, verify hardware SEJ, build candidate. NO WRITE."""
import os, sys, logging, json, hashlib, struct

BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
OUT  = r"E:\doubao\q2\seccfg"
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.join(BASE, "mtkclient"))
os.chdir(BASE)

from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.Hardware.seccfg import SecCfgV4

def sha(b): return hashlib.sha256(b).hexdigest()

config = MtkConfig(loglevel=logging.INFO, gui=None, guiprogress=None)
config.loader = DA
mtk = Mtk(config=config, loglevel=logging.INFO, serialportname=None)
config.set_peek(mtk.daloader.peek)
mtk = DaHandler(mtk, logging.INFO).configure_da(mtk, None)
if mtk is None:
    print("FAIL: connect failed"); sys.exit(2)
print("hwcode = 0x%X" % mtk.config.hwcode)

from mtkclient.Library.gpt import GptSettings
mtk.config.gpt_settings = GptSettings(0, 0, 0)
raw, gpt = mtk.daloader.get_gpt()
page = mtk.daloader.daconfig.pagesize
parts = {p.name: {"offset": p.sector * page, "length": p.sectors * page} for p in gpt.partentries}
print("page=%d  seccfg off=0x%X len=0x%X" % (page, parts['seccfg']['offset'], parts['seccfg']['length']))

def read(name):
    it = parts[name]
    b = mtk.daloader.readflash(addr=it['offset'], length=it['length'], filename='', parttype='user', display=False)
    if not isinstance(b, (bytes, bytearray)) or len(b) != it['length']:
        raise SystemExit("FAIL: incomplete read " + name)
    return bytes(b)

cur = read('seccfg')
print("live seccfg sha256 =", sha(cur))
print("header =", [hex(x) for x in struct.unpack('<7I', cur[:28])])
open(os.path.join(OUT, 'seccfg-live.bin'), 'wb').write(cur)
bk = r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup\seccfg.bin"
if os.path.exists(bk):
    old = open(bk, 'rb').read()
    print("backup sha256      =", sha(old))
    print("live == backup     =", cur == old)

if mtk.daloader.xft is None:
    raise SystemExit("FAIL: XFLASH hardware crypto interface unavailable")
hwc = mtk.daloader.xft.cryptosetup()
print("hwc ok:", hwc is not None)

src = SecCfgV4(hwc, mtk)
if not src.parse(cur) or src.hwtype != 'V4':
    raise SystemExit("FAIL: parse/hwtype = %r" % (src.hwtype,))
print("hwtype =", src.hwtype, " lock_state=%r critical=%r" % (src.lock_state, src.critical_lock_state))
ok, gen = src.create('unlock')
if not ok or len(gen) != 512:
    raise SystemExit("FAIL: candidate generation failed")
cand = bytes(gen[:60]) + cur[60:4096]

chk = SecCfgV4(hwc, mtk)
if not chk.parse(cand) or chk.hwtype != 'V4' or (chk.lock_state, chk.critical_lock_state) != (3, 1):
    raise SystemExit("FAIL: independent candidate validation failed (state=%r,%r hwtype=%r)" % (
        chk.lock_state, chk.critical_lock_state, chk.hwtype))
changes = [i for i, (a, b) in enumerate(zip(cur[:4096], cand)) if a != b]
if not changes or any(i not in (12, 16) and not 28 <= i < 60 for i in changes):
    raise SystemExit("FAIL: unexpected diff offsets %r" % changes[:20])

open(os.path.join(OUT, 'seccfg-before-unlock.bin'), 'wb').write(cur)
open(os.path.join(OUT, 'seccfg-candidate.bin'), 'wb').write(cand)
json.dump({'original_sha256': sha(cur), 'candidate_sha256': sha(cand),
           'write_offset': parts['seccfg']['offset'], 'write_length': 4096,
           'diff_offsets': changes, 'flash_written': False},
          open(os.path.join(OUT, 'seccfg-preflight.json'), 'w'), indent=2)
print("diff offsets =", changes)
print("candidate sha256 =", sha(cand))
print("PASS: hardware SEJ verified original and candidate. no write performed.")
