import struct
for p in ("vbmeta","vbmeta_system","vbmeta_vendor"):
    fn=r"E:\doubao\q2\rec\%s-head.bin"%p
    try:
        d=open(fn,"rb").read(4096)
    except Exception as e:
        print(p,"ERR",e); continue
    magic=d[:4]
    if magic!=b"AVB0":
        print(p,"magic",magic); continue
    flags=struct.unpack_from("<I",d,0x78)[0]
    rollback=struct.unpack_from("<Q",d,0x70)[0]
    algo=struct.unpack_from("<I",d,28)[0]
    print(f"{p}: magic=AVB0 algo={algo} rollback_index={rollback} flags=0x{flags:08x} hashtree_disabled={bool(flags&1)} verification_disabled={bool(flags&2)}")
