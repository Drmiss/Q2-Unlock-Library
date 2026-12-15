# -*- coding: utf-8 -*-
"""Verify restored partitions by reading them back through DA and comparing sha256."""
import os, sys, logging, time, hashlib
BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
BK1  = r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup"
PRE  = r"E:\doubao\q2\preloader\boot1-fastboot.bin"
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)
from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.gpt import GptSettings

def sha(b): return hashlib.sha256(b).hexdigest()

def connect():
    cfg = MtkConfig(loglevel=logging.CRITICAL, gui=None, guiprogress=None)
    cfg.loader = DA
    cfg.gpt_settings = GptSettings(0, 0, 0)
    m = Mtk(config=cfg, loglevel=logging.CRITICAL, serialportname=None)
    cfg.set_peek(m.daloader.peek)
    try:
        return DaHandler(m, logging.CRITICAL).configure_da(m, os.path.join(BASE, "preloader_oppo6853.bin"))
    except Exception:
        return None

mtk = None
end = time.time() + 180
while time.time() < end:
    mtk = connect()
    if mtk is not None and mtk.config.hwcode == 0x996:
        print("CONNECTED", flush=True); break
    mtk = None; time.sleep(2)
if mtk is None: raise SystemExit("FAIL no BROM")

gp = mtk.daloader.get_gpt("user")[1]
ss = gp.sectorsize or 0x200
P = {str(p.name).strip(): (int(p.sector)*ss, int(p.sectors)*ss) for p in gp.partentries}

checks = [("lk","lk.bin"),("boot","boot.bin"),("dtbo","dtbo.bin"),("vbmeta","vbmeta.bin"),
          ("misc","misc.bin"),("logo","logo.bin"),("md1img","md1img.bin")]
allok = True
for name, fn in checks:
    local = open(os.path.join(BK1, fn), "rb").read()
    addr = P[name][0]
    back = bytes(mtk.daloader.readflash(addr=addr, length=len(local), filename='', parttype='user', display=False))
    ok = sha(back) == sha(local)
    allok = allok and ok
    print("%-10s %s  %s" % (name, "OK  " if ok else "DIFF", sha(back)[:16]), flush=True)

pre = open(PRE, "rb").read()
b1 = bytes(mtk.daloader.readflash(addr=0, length=0x400000, filename='', parttype='boot1', display=False))
ok1 = sha(b1) == sha(pre)
allok = allok and ok1
print("%-10s %s  %s" % ("boot1", "OK  " if ok1 else "DIFF", sha(b1)[:16]), flush=True)

print("VERIFY:", "ALL_OK" if allok else "MISMATCH", flush=True)
print("DONE", flush=True)
