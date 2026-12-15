# -*- coding: utf-8 -*-
"""Restore C.17 firmware partitions (the set the OS4.0 batch overwrote) through DA/BROM."""
import os, sys, logging, time, hashlib
BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
BK   = r"E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private"
BK1  = os.path.join(BK, "backup")
PRE  = r"E:\doubao\q2\preloader\boot1-fastboot.bin"
PRELOADER_FILE = os.path.join(BASE, "preloader_oppo6853.bin")
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)
from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.gpt import GptSettings

def sha(b): return hashlib.sha256(b).hexdigest()

JOBS = [("lk","lk.bin"),("lk2","lk2.bin"),("boot","boot.bin"),("recovery","recovery.bin"),
        ("dtbo","dtbo.bin"),("vbmeta","vbmeta.bin"),("vbmeta_system","vbmeta_system.bin"),
        ("vbmeta_vendor","vbmeta_vendor.bin"),("cdt_engineering","cdt_engineering.bin"),
        ("main_cdt","main_cdt.bin"),("md1img","md1img.bin"),("spmfw","spmfw.bin"),
        ("audio_dsp","audio_dsp.bin"),("pi_img","pi_img.bin"),("dpm_1","dpm_1.bin"),
        ("dpm_2","dpm_2.bin"),("scp1","scp1.bin"),("scp2","scp2.bin"),
        ("sspm_1","sspm_1.bin"),("sspm_2","sspm_2.bin"),("mcupm_1","mcupm_1.bin"),
        ("mcupm_2","mcupm_2.bin"),("cam_vpu1","cam_vpu1.bin"),("cam_vpu2","cam_vpu2.bin"),
        ("cam_vpu3","cam_vpu3.bin"),("gz1","gz1.bin"),("gz2","gz2.bin"),
        ("tee1","tee1.bin"),("tee2","tee2.bin"),("logo","logo.bin"),("misc","misc.bin")]

def connect():
    cfg = MtkConfig(loglevel=logging.CRITICAL, gui=None, guiprogress=None)
    cfg.loader = DA
    cfg.gpt_settings = GptSettings(0, 0, 0)
    m = Mtk(config=cfg, loglevel=logging.CRITICAL, serialportname=None)
    cfg.set_peek(m.daloader.peek)
    try:
        return DaHandler(m, logging.CRITICAL).configure_da(m, PRELOADER_FILE)
    except Exception:
        return None

mtk = None
end = time.time() + 420
while time.time() < end:
    mtk = connect()
    if mtk is not None and mtk.config.hwcode == 0x996:
        print("CONNECTED", flush=True); break
    mtk = None; time.sleep(2)
if mtk is None: raise SystemExit("FAIL: no BROM")

da = mtk.daloader.da
if getattr(da, "ufs", None) is None:
    da.reinit()
gp = mtk.daloader.get_gpt("user")[1]
ss = gp.sectorsize or 0x200
P = {str(p.name).strip(): (int(p.sector)*ss, int(p.sectors)*ss) for p in gp.partentries}
print("sectorsize", hex(ss), "partitions", len(P), flush=True)
if P["metadata"][0] != 0x1EDA2000:
    raise SystemExit("ABORT: layout mismatch")

def wp(name, data, parttype="user"):
    addr, size = P[name]
    data = data[:size]
    r = mtk.daloader.writeflash(addr=addr, length=len(data), filename="", parttype=parttype, wdata=data, display=False)
    print("  %-15s %9d -> %s" % (name, len(data), r), flush=True)
    return bool(r)

ok = True
for name, fn in JOBS:
    if not wp(name, open(os.path.join(BK1, fn), "rb").read()):
        ok = False; print("FAILED", name, flush=True); break

if ok:
    ok = wp("boot1", open(PRE, "rb").read(), "boot1")
    ok = wp("boot2", open(os.path.join(BK, "boot2.bin"), "rb").read(), "boot2") and ok

print("RESULT:", "OK" if ok else "FAILED", flush=True)
print("DONE", flush=True)
