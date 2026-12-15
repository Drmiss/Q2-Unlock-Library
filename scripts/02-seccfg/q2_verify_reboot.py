# -*- coding: utf-8 -*-
"""Verify seccfg persisted; then try reboot (bootmode=1)."""
import os, sys, logging, hashlib, json
BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
OUT  = r"E:\doubao\q2\seccfg"
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)
from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.gpt import GptSettings
def sha(b): return hashlib.sha256(b).hexdigest()

config = MtkConfig(loglevel=logging.INFO, gui=None, guiprogress=None)
config.loader = DA
mtk = Mtk(config=config, loglevel=logging.INFO, serialportname=None)
config.set_peek(mtk.daloader.peek)
mtk = DaHandler(mtk, logging.INFO).configure_da(mtk, None)
if mtk is None: raise SystemExit("connect failed")

mtk.config.gpt_settings = GptSettings(0, 0, 0)
raw, gpt = mtk.daloader.get_gpt()
page = mtk.daloader.daconfig.pagesize
parts = {p.name: {"offset": p.sector * page, "length": p.sectors * page} for p in gpt.partentries}
off = parts['seccfg']['offset']
live = bytes(mtk.daloader.readflash(addr=off, length=4096, filename='', parttype='user', display=False))
print("fresh-session seccfg sha256 =", sha(live))
print("matches candidate :", sha(live) == json.load(open(os.path.join(OUT,'seccfg-preflight.json')))['candidate_sha256'])
print("header:", [hex(x) for x in __import__('struct').unpack('<7I', live[:28])])
print("reboot:", mtk.daloader.shutdown(bootmode=1))
