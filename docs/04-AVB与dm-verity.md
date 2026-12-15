# 04 AVB 与 dm-verity 警告

目标：消除 `dm-verity corruption / Your device is corrupt` 白字，让 `ro.boot.veritymode` 变空。

## 一、改 vbmeta flags

标准做法是 fastboot 带两个开关：

```bash
fastboot --disable-verity --disable-verification flash vbmeta files\vbmeta\vbmeta-head.bin
```

写入后主 `vbmeta` 的 flags 变成 `0x00000003`（disable-verity + disable-verification 两位）。

## 二、坑：fastboot 只改了主 vbmeta

`vbmeta_system` 和 `vbmeta_vendor` **仍是 0**。而 LK 校验 `system` / `vendor` 时用的是这两个子 vbmeta，所以警告照旧。

本机实测：主 vbmeta flags=3 之后，开机依然弹 `dm-verity corruption`。

## 三、正确做法：进 recovery 手工写两个子 vbmeta

### 关键：AVB 结构是**大端序**

`flags` 字段在 vbmeta 头部偏移 **`0x78`**（120 字节），4 字节，**big-endian**。所以"全开"不是 `03 00 00 00`，而是：

```
00 00 00 03
```

这一点如果按小端写反，写进去就是 `0x03000000`，AVB 解析出的位完全不同，警告不会消。

### 执行（recovery 里以 root）

```bash
# 找到 vbmeta_system / vbmeta_vendor 的真实块设备后，写入 0x78 处 4 字节
printf '\x00\x00\x00\x03' | dd of=/dev/block/by-name/vbmeta_system bs=1 seek=120 conv=notrunc
printf '\x00\x00\x00\x03' | dd of=/dev/block/by-name/vbmeta_vendor bs=1 seek=120 conv=notrunc

# 回读确认
dd if=/dev/block/by-name/vbmeta_system bs=1 skip=120 count=4 2>/dev/null | hexdump -C
# 期望 00 00 00 03
```

本机两个分区回读均为 `0x00000003` 后警告消失。

固化后的文件也在库里：`files\vbmeta\vbmeta_system-flags3.bin`、`files\vbmeta\vbmeta_vendor-flags3.bin`（各 4096 B，可直接用 fastboot 或 DA 刷回）。

## 四、验证

```bash
adb shell getprop ro.boot.veritymode
# 空（原来是 eio）
```

注意：`ro.boot.verifiedbootstate` 仍会是 `orange` —— 那是**解锁态的正常表现**，不是错误。

## 五、和 LK 层提示的区别（很容易混）

| 提示 | 来源 | 改 vbmeta 有用吗 |
| --- | --- | --- |
| `dm-verity corruption`（Android 层判定） | LK 读 vbmeta 后打印 | **部分有用**：三个 vbmeta 都 flags=3 才可能不打印 |
| `Orange State`（解锁警告） | LK 里写死的打印 | **完全没用** |
| `Your device will boot in 5 seconds` | LK 里 `wait_key(5000)` | **完全没用** |

本机最终是两头都做：vbmeta 三个都置 3，**同时**补 LK（见 `docs/07`），才彻底没有开机提示。

## 六、脚本

- `scripts\03-fastboot\parse_vbmeta.py` / `parse_vbmeta_be.py` —— 解析头部（后者按大端解 flags）
- `scripts\03-fastboot\hexdump_vbmeta.py` —— 直接看 `0x78` 附近
- `scripts\03-fastboot\avbcheck.py` —— 校验 flags 与描述符
- `scripts\04-root-recovery\chk_dm.sh` —— 设备端查 dm 映射只读状态与 flags

## 七、回滚

```bash
fastboot flash vbmeta_system <原厂 vbmeta_system.img>
fastboot flash vbmeta_vendor <原厂 vbmeta_vendor.img>
```

原厂镜像在 F.11 镜像包 `images\` 下（各 4 KB），本库未收录，见 `MANIFEST.md`。
