import os,sys,logging,time
BASE=r"E:\doubao\mtktools\mtkclient\mtkclient命令行_by酷安@某贼_2025.2.23-1"
DA=r"E:\doubao\q2\da\DA_BR_MT6853.bin"
sys.path.insert(0,BASE); sys.path.insert(0,os.path.join(BASE,"mtkclient")); os.chdir(BASE)
from mtkclient.Library.mtk_class import Mtk
from mtkclient.config.mtk_config import MtkConfig
from mtkclient.Library.DA.mtk_da_handler import DaHandler
from mtkclient.Library.gpt import GptSettings
cfg=MtkConfig(loglevel=logging.CRITICAL,gui=None,guiprogress=None); cfg.loader=DA; cfg.gpt_settings=GptSettings(0,0,0)
m=Mtk(config=cfg,loglevel=logging.CRITICAL,serialportname=None); cfg.set_peek(m.daloader.peek)
mtk=DaHandler(m,logging.CRITICAL).configure_da(m, os.path.join(BASE,"preloader_oppo6853.bin"))
print("CONNECTED", mtk is not None, flush=True)
if mtk:
    print("category", mtk.daloader.partition_table_category(), flush=True)
    g=mtk.daloader.get_gpt("user")
    print("gpt tuple len", len(g), "type", type(g[1]), flush=True)
    gp=g[1]
    items = gp.partentries if hasattr(gp,"partentries") else gp
    print("count", len(items), flush=True)
    for it in items[:3]:
        print("   ", it if isinstance(it,dict) else vars(it), flush=True)
