# -*- coding: utf-8 -*-
"""Wait for BROM then flash fastboot-enabled BOOT_1 into boot1 region, verify readback."""
import os, sys, logging, hashlib, time
BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
IMG  = r"E:\doubao\q2\preloader\boot1-fastboot.bin"
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)
from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
def sha(b): return hashlib.sha256(b).hexdigest()

data = open(IMG, 'rb').read()
assert len(data) == 0x400000, "image size"
print("image sha", sha(data), flush=True)

def try_connect():
    config = MtkConfig(loglevel=logging.CRITICAL, gui=None, guiprogress=None)
    config.loader = DA
    mtk = Mtk(config=config, loglevel=logging.CRITICAL, serialportname=None)
    config.set_peek(mtk.daloader.peek)
    try:
        return DaHandler(mtk, logging.CRITICAL).configure_da(mtk, None)
    except Exception as e:
        print("connect attempt error:", type(e).__name__, e, flush=True)
        return None

deadline = time.time() + 240
mtk = None
while time.time() < deadline:
    mtk = try_connect()
    if mtk is not None and mtk.config.hwcode == 0x996:
        print("CONNECTED hwcode 0x%X" % mtk.config.hwcode, flush=True)
        break
    mtk = None
    time.sleep(1.5)

if mtk is None:
    raise SystemExit("FAIL: no BROM/DA connection within timeout")

print(">>> writing boot1 (addr 0, len 0x400000)", flush=True)
r = mtk.daloader.writeflash(addr=0, length=0x400000, filename="", parttype="boot1", wdata=data, display=False)
print("writeflash:", r, flush=True)
time.sleep(1)
back = bytes(mtk.daloader.readflash(addr=0, length=0x400000, filename='', parttype='boot1', display=False))
print("readback sha", sha(back), flush=True)
ok = (back == data)
print("readback == image :", ok, flush=True)
if not ok:
    raise SystemExit("FAIL: readback mismatch")
print("PASS: boot1 patched and verified. Rebooting...", flush=True)
try:
    mtk.daloader.shutdown(bootmode=1)
except Exception as e:
    print("shutdown err", e, flush=True)
print("DONE", flush=True)
