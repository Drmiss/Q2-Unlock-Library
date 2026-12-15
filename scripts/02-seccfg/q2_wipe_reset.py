# -*- coding: utf-8 -*-
"""Q2: wipe metadata/userdata/md_udc then reset (seccfg already unlocked)."""
import os, sys, logging, json, hashlib, time

BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
OUT  = r"E:\doubao\q2\seccfg"
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)

from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.gpt import GptSettings

config = MtkConfig(loglevel=logging.INFO, gui=None, guiprogress=None)
config.loader = DA
mtk = Mtk(config=config, loglevel=logging.INFO, serialportname=None)
config.set_peek(mtk.daloader.peek)
mtk = DaHandler(mtk, logging.INFO).configure_da(mtk, None)
if mtk is None: raise SystemExit("FAIL: connect failed")

mtk.config.gpt_settings = GptSettings(0, 0, 0)
raw, gpt = mtk.daloader.get_gpt()
page = mtk.daloader.daconfig.pagesize
parts = {p.name: {"offset": p.sector * page, "length": p.sectors * page} for p in gpt.partentries}

rep = {"erase": {}}
for name in ("metadata", "userdata", "md_udc"):
    it = parts[name]
    print(">>> erasing %s (0x%X, %.1f MB)" % (name, it['offset'], it['length'] / 1048576))
    try:
        ok = mtk.daloader.formatflash(it['offset'], it['length'], name, 'user', display=True)
    except TypeError:
        ok = mtk.daloader.formatflash(addr=it['offset'], length=it['length'], partitionname=name,
                                     parttype='user', display=True)
    print("    result:", ok)
    rep["erase"][name] = bool(ok)

json.dump(rep, open(os.path.join(OUT, "wipe-result.json"), "w"), indent=2)
print("wiped:", rep)
try:
    mtk.daloader.reset()
    print("reset issued")
except Exception as e:
    print("reset via daloader failed:", e)
    try:
        mtk.preloader.reset()
    except Exception as e2:
        print("reset via preloader failed:", e2)
