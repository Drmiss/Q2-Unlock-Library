# -*- coding: utf-8 -*-
"""Write patched fastboot preloader into UFS boot1 + original into boot2."""
import os, sys, logging, time
BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
PRE  = r"E:\doubao\q2\preloader\boot1-fastboot.bin"
BOOT2 = r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\boot2.bin"
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)
from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.gpt import GptSettings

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
end = time.time() + 240
while time.time() < end:
    mtk = connect()
    if mtk is not None and mtk.config.hwcode == 0x996:
        print("CONNECTED", flush=True); break
    mtk = None; time.sleep(2)
if mtk is None:
    raise SystemExit("FAIL: no BROM")

pre = open(PRE, "rb").read()
print("pre len", len(pre), flush=True)
r1 = mtk.daloader.writeflash(addr=0, length=0x400000, filename="", parttype="boot1", wdata=pre, display=False)
print("boot1 ->", r1, flush=True)
b2 = open(BOOT2, "rb").read()
r2 = mtk.daloader.writeflash(addr=0, length=0x400000, filename="", parttype="boot2", wdata=b2, display=False)
print("boot2 ->", r2, flush=True)

back = bytes(mtk.daloader.readflash(addr=0, length=0x400000, filename='', parttype='boot1', display=False))
print("boot1 readback equal:", back == pre, flush=True)
print("RESULT:", "OK" if (r1 and r2 and back == pre) else "FAILED", flush=True)
print("DONE", flush=True)
