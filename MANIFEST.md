# MANIFEST 大文件索引

库内只收"小件"（580 MB / 162 个文件）。GB 级的固件、工具链、分区备份**留在原位**，用本表定位。
表中的路径是 2026-12-15 建库时的实际位置，换机器/换盘需自行更新。

## 一、系统固件与刷机包

| 用途 | 路径 | 大小 |
| --- | --- | --- |
| **OS4 移植包镜像目录**（当前系统，32 个文件） | `E:\BaiduNetdiskDownload\RMX2117-OS4.0.0.22XONCNM-user-17\images` | 6,573 MB |
| OS4 `super.img` 原包 | 同上 `super.img` | 6,158 MB |
| OS4 可直刷 super | `E:\doubao\q2\f13\super_trunc.img` | 6,456,718,736 B |
| OS4 原厂 `lk.img` | 同上 images 目录 | 1,432,752 B（MD5 `A7354B46BDA847AED180362C5C4E027F`） |
| OS4 原厂 `boot.img` | 同上 | 33,554,432 B（MD5 `1DC343F6626EF54CB6EE85E2D8C3EE5F`） |
| OS4 包内 `recovery.img`（= TWRP Color597 同版） | 同上 | 134,217,728 B（MD5 `0DDE6C24B6A3A9DC4CB9CE32D89EE648`） |
| **F.11 全量 raw 镜像**（boot/lk/vbmeta/各动态分区） | `E:\doubao\q2\f11` | 6,349 MB / 54 文件 |
| F.11 官方整包（卡刷，TWRP 刷失败） | `E:\doubao\q2\rec\rom_f11.zip` | 5,107,978,656 B |
| F.07 官方整包 | `E:\doubao\q2\rec\rom_f07.zip` | 4,152,770,527 B |
| **C.17 官方回退包**（UI3→UI2 降级用） | `E:\doubao\q2\ota\ota_downgrade.zip` | 3,997,002,640 B（sha256 `1313770a…add646`） |

## 二、分区备份（最重要，务必异地存一份）

| 内容 | 路径 | 大小 |
| --- | --- | --- |
| **58 个分区只读备份**（含 seccfg / lk / boot / md1img / recovery / md_udc / metadata） | `E:\doubao\q2\guide\realme-q2-c17-unlock-guide-codex-initial-guide\private\backup` | 1,384 MB / 58 文件 |
| 早期转储（boot_orig / magisk_patched_boot / recovery_orig / preloader_a / vbmeta / seccfg） | `C:\Users\WF\Doubao\chats\2026-12-08\new-chat-4\q2_dump` | 212 MB |

> 备份必须"读两遍比对哈希"后再用。库里的 `files\seccfg`、`files\lk`、`files\boot` 都是从这套备份里挑出的关键件。

## 三、工具链

| 工具 | 路径 | 大小 | 说明 |
| --- | --- | --- | --- |
| **紫罗兰工具箱 V3.7** | `E:\doubao\紫罗兰工具箱V3.7` | 17,173 MB | 含 platform-tools（`adb`/`fastboot`）、刷机脚本、驱动 |
| **mtkclient（完整工程版）** | `E:\doubao\mtktools` | 668 MB | 含自带 Python、`mtk.py`、DA 目录 |
| mtkclient（另一份） | `E:\BaiduNetdiskDownload\mtkclient` | 54 MB | 备用副本 |
| platform-tools（本机实际在用） | `E:\doubao\紫罗兰工具箱V3.7\2026-12-12\new-chat-236\tools\platform-tools` | — | `adb.exe` / `fastboot.exe` |

> mtkclient 必须**在它自己的目录里**执行，`.state` 在工作目录。Python 用自带的，系统 3.12 缺 `fuse`。

## 四、取证素材（非必需，但排查时很有用）

| 内容 | 路径 | 大小 |
| --- | --- | --- |
| OS4 开机取证：dmesg / logcat（boot+live）/ events / timeline / 逐秒截图 | `E:\doubao\q2\bootcap` | 185 MB |
| CarWith / 音量键 / DTB 取证：dump、event、`/proc/interrupts`、jar、Settings.apk | `E:\doubao\q2\carwith` | 311 MB |

## 五、未收录的东西及原因

| 项目 | 原因 |
| --- | --- |
| `E:\doubao\firmware`（2.9 GB） | 是 **TS18 车机**固件，与 Q2 无关，不进本库 |
| MuMu 模拟器数据、CarLink 源码树 | 与解锁无关 |
| `super` 原包 / 各整包 zip | 体积过大（合计 19 GB+），且可从官方渠道重新下载 |
| 紫罗兰工具箱 | 17 GB，第三方整合包，按需安装 |

## 六、本库文件的校验

库内每个文件的 SHA-256 记在 `SHA256SUMS.txt`（相对路径 + 哈希），一键校验：

```powershell
cd E:\doubao\Q2-Unlock-Library
Get-ChildItem -Recurse -File | Where-Object { $_.Name -ne 'SHA256SUMS.txt' } | ForEach-Object {
  $h = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
  "{0}  {1}" -f $h, $_.FullName.Substring((Get-Location).Path.Length + 1)
} | Compare-Object (Get-Content .\SHA256SUMS.txt)
# 无输出 = 全一致
```

注意：校验表覆盖**本机全库 162 个文件**，其中 6 个不在仓库里：

**放 Release [assets-v1](https://github.com/Drmiss/Q2-Unlock-Library/releases/tag/assets-v1)（3 件，241.3 MB）**

| 文件 | 大小 | 原因 |
| --- | --- | --- |
| `files/recovery/recovery_orangeFox-3.5.2_11.img` | 128.0 MB | 超 GitHub 单文件 100 MB 硬限 |
| `files/recovery/orangefox.zip` | 56.7 MB | REST blob 单请求超限（实测 39.5 MB 可过、53.9 MB 报 422） |
| `files/recovery/twrp12-Color597.zip` | 56.6 MB | 同上 |

**已下架、仅本机保留（3 件，160.1 MB）**

| 文件 | 大小 | 说明 |
| --- | --- | --- |
| `files/app/com.miui.carlink_4.0.25.apk` | 53.9 MB | 小米 CarWith 专有软件，2026-12-15 从仓库与 Release 下架 |
| `files/modules/carwith-privapp/.../CarWith.apk` | 53.9 MB | 同上（APK 本体，模块外壳脚本仍保留在仓库里） |
| `files/modules/CarWith系统化_Magisk模块.zip` | 39.5 MB | 内嵌上面那个 APK，一并下架 |

从 GitHub 克隆后校验时，这 6 条会报缺失，**属正常**：前 3 条去 Release 下载，后 3 条需自备小米 CarWith 安装包（本机 `E:\doubao\q2\carwith` 有原件）。

