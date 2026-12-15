# -*- coding: utf-8 -*-
import os, sys, logging, time
BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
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
        return DaHandler(m, logging.CRITICAL).configure_da(m, None)
    except Exception as e:
        print("err", type(e).__name__, e, flush=True)
        return None

end = time.time() + 60
mtk = None
while time.time() < end:
    mtk = connect()
    if mtk is not None and mtk.config.hwcode == 0x996:
        print("CONNECTED", flush=True); break
    mtk = None; time.sleep(2)
if mtk is None:
    raise SystemExit("NO_CONNECT")

try:
    da = mtk.daloader.da
    if getattr(da, "ufs", None) is None:
        da.reinit()
    print("lu0", hex(da.ufs.lu0_size) if getattr(da, "ufs", None) else None, flush=True)
    gp = mtk.daloader.get_gpt("user")[1]
    ss = gp.sectorsize or 0x200
    P = {str(p.name).strip(): (int(p.sector)*ss, int(p.sectors)*ss) for p in gp.partentries}
    print("sectorsize", hex(ss), "count", len(P), flush=True)
    for k in ("metadata", "super", "boot", "userdata", "lk", "preloader"):
        print("  ", k, hex(P[k][0]) if k in P else "MISSING", hex(P[k][1]) if k in P else "", flush=True)
except Exception as e:
    print("probe err", type(e).__name__, e, flush=True)
print("PROBE_DONE", flush=True)


