# -*- coding: utf-8 -*-
"""Reboot Q2 into normal system from DA mode (bootmode=1)."""
import os, sys, logging
BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)
from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler

config = MtkConfig(loglevel=logging.INFO, gui=None, guiprogress=None)
config.loader = DA
mtk = Mtk(config=config, loglevel=logging.INFO, serialportname=None)
config.set_peek(mtk.daloader.peek)
mtk = DaHandler(mtk, logging.INFO).configure_da(mtk, None)
if mtk is None: raise SystemExit("connect failed")
ok = mtk.daloader.shutdown(bootmode=1)
print("reboot sent:", ok)
