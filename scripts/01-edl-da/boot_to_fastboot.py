# -*- coding: utf-8 -*-
"""Connect to BROM/DA (if present) and command reboot straight into fastboot mode."""
import os, sys, logging, time
BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)
from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
FASTBOOT_MODE = 2  # FASTBOOT_MODE (nested enum, pass bare int)

def try_connect():
    config = MtkConfig(loglevel=logging.CRITICAL, gui=None, guiprogress=None)
    config.loader = DA
    mtk = Mtk(config=config, loglevel=logging.CRITICAL, serialportname=None)
    config.set_peek(mtk.daloader.peek)
    try:
        return DaHandler(mtk, logging.CRITICAL).configure_da(mtk, None)
    except Exception as e:
        print("connect error:", type(e).__name__, e, flush=True)
        return None

mtk = None
for i in range(12):
    mtk = try_connect()
    if mtk is not None and mtk.config.hwcode == 0x996:
        print("CONNECTED", flush=True)
        break
    mtk = None
    time.sleep(1.5)

if mtk is None:
    print("NO_DA: device not in BROM now (maybe already rebooting)", flush=True)
    raise SystemExit(0)

print("sending shutdown -> FASTBOOT", flush=True)
r = mtk.daloader.shutdown(bootmode=FASTBOOT_MODE)
print("result:", r, flush=True)
print("DONE", flush=True)

