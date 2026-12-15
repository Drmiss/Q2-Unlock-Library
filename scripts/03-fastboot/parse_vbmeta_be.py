import struct
for p in ("vbmeta","vbmeta_system","vbmeta_vendor"):
    d=open(r"E:\doubao\q2\rec\%s-head.bin"%p,"rb").read(4096)
    if d[:4]!=b"AVB0": print(p,"not AVB0"); continue
    be=lambda off,size: int.from_bytes(d[off:off+size],"big")
    print(f"{p}: major={be(4,4)} algo={be(28,4)} auth_block={be(12,8)} aux_block={be(20,8)} "
          f"desc_off={be(96,8)} desc_size={be(104,8)} rollback={be(112,8)} flags=0x{be(120,4):08x}")
