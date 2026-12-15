# -*- coding: utf-8 -*-
"""Q2 seccfg unlock: write hardware-signed candidate, verify, wipe userdata regions."""
import os, sys, logging, json, hashlib, time

BASE = r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA   = r"E:\doubao\q2\da\DA_BR_MT6853.bin"
OUT  = r"E:\doubao\q2\seccfg"
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, BASE); sys.path.insert(0, os.path.join(BASE, "mtkclient")); os.chdir(BASE)

from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.gpt import GptSettings

def sha(b): return hashlib.sha256(b).hexdigest()

pf = json.load(open(os.path.join(OUT, "seccfg-preflight.json")))
cand = open(os.path.join(OUT, "seccfg-candidate.bin"), "rb").read()
assert len(cand) == 4096 and sha(cand) == pf["candidate_sha256"], "candidate corrupted"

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
off = parts['seccfg']['offset']
assert off == pf["write_offset"], "seccfg offset changed"

print(">>> writing seccfg candidate at 0x%X" % off)
r = mtk.daloader.writeflash(addr=off, length=4096, filename="", parttype="user", wdata=cand, display=True)
print("writeflash returned:", r)

time.sleep(1)
back = mtk.daloader.readflash(addr=off, length=4096, filename='', parttype='user', display=False)
back = bytes(back)
print("readback sha256 =", sha(back))
print("readback == candidate :", back == cand)
if back != cand:
    raise SystemExit("FAIL: readback mismatch, stopping before wipe")

report = {"written": True, "offset": off, "verified_sha256": sha(back), "time": time.strftime("%Y-%m-%d %H:%M:%S")}

for name in ("metadata", "userdata", "md_udc"):
    it = parts[name]
    print(">>> erasing %s (0x%X, %.1f MB)" % (name, it['offset'], it['length'] / 1048576))
    ok = mtk.daloader.formatflash(addr=it['offset'], length=it['length'], parttype='user', display=True)
    print("    result:", ok)
    report["erase_" + name] = bool(ok)

json.dump(report, open(os.path.join(OUT, "seccfg-unlock-result.json"), "w"), indent=2)
print("DONE. seccfg unlocked + data regions wiped. Reset required.")
