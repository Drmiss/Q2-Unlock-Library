# realme Q2 5G（RMX2117CN / MT6853）解锁·刷机·修复资料库

本库把真我 Q2 5G 的全部实操资料集中到一处：**真解 BL → 恢复 fastboot → 去 dm-verity → Magisk root → TWRP/橙狐 → 刷 realme UI 3.0(F.11) → 刷 HyperOS 4(OS4) → 开机/锁屏修复**。
每条结论都对应本机（SN `H6495T9LU4YD99JF`）的实测回执，不是抄来的通用教程。

- 建库时间：2026-12-15
- 在线库（已公开）：<https://github.com/Drmiss/Q2-Unlock-Library>
- 库体量：580 MB（162 个文件，含文档与校验表），不含 GB 级固件；固件与工具链在 `MANIFEST.md` 里按路径索引
- 原工作目录（未改动）：`E:\doubao\q2`
- 入库范围：仓库 **157 个文件 / 191.2 MB**（文档、脚本、4 个 boot.img、seccfg/preloader/lk 等）；另外 3 个大件走 Release：[assets-v1](https://github.com/Drmiss/Q2-Unlock-Library/releases/tag/assets-v1)（橙狐/TWRP 的 zip、128 MB recovery 原始镜像，合计 241.3 MB）
- **小米 CarWith（`com.miui.carlink`）已下架**：仓库与 Release 都不再提供其 APK 及内嵌它的模块 zip，需自备安装包

> ⚠️ 本库含**设备专属**的 seccfg、preloader、boot、lk 镜像与 DA。它们只对这台机器、这套版本有效，**不要刷到别的机器**。刷写前务必先备份自己的对应分区。

## 一分钟看懂整体路线

```
F.04(A12) ──降级──> C.17(A11) ──真解BL──> fastboot 可用 ──去 verity──> Magisk v27
                                       │
                                       ├─> TWRP / 橙狐 rec（不掉）
                                       ├─> F.11 (realme UI 3.0 / A12) 全量直刷
                                       └─> OS4.0.0.22.XONCNM (HyperOS 4 / A17) 全量直刷
                                                └─> 开机露桌面 / 锁屏半成品 → q2_bootguard 模块
```

关键点一句话版：

1. **解 BL 卡在 DAA**：`0E8D:20FF` 只写不回、深度测试 App 崩、fastbootd 不许写 —— 最后是靠**自签 WinUSB 驱动**把 BROM/DA 通道顶开，才拿到 seccfg 读写能力。
2. **fastboot 和 BL 是两件事**：seccfg 写完 BL 已解锁，但 fastboot 要靠**重排 BOOT_1 布局**（`boot1-fastboot.bin`）才有。
3. **dm-verity 警告必须改三个 vbmeta**：fastboot 只改主 vbmeta，`vbmeta_system` / `vbmeta_vendor` 的 flags 得进 recovery 手工写 `00 00 00 03`（大端）。
4. **Magisk 必须 `KEEPVERITY=true`**：默认 `false` 打出来的 boot 起不来，LK 4 秒后掉回 fastboot。
5. **recovery 不掉是"副作用"**：`install-recovery.sh` 要求 boot 为原厂 sha1，boot 被 Magisk 改过 → 还原失败 → 第三方 rec 保留。
6. **开机提示在 LK 里**：两屏提示（dm-verity corruption / Orange State）是 LK 打印的，Android 层 vbmeta 改动管不到，要直接补 LK 机器码。
7. **开机露桌面是移植包的锅**：SystemUI 起锁屏要 30 秒，期间 launcher 已被合成。最终用 `q2_bootguard` 模块提前压系统目标亮度 + 顶住渐变解决。

## 目录地图

```
Q2-Unlock-Library\
├─ README.md                 ← 本文件：总览与路线
├─ MANIFEST.md               ← 大文件索引（固件/工具箱/备份，附路径与哈希）
├─ NOTICE.md                 ← 来源、许可证、风险与免责
├─ SHA256SUMS.txt            ← 库内每个文件的 SHA-256，可一键校验
├─ docs\
│   ├─ 01-设备与版本线.md
│   ├─ 02-解BL全流程.md          ← 核心：从入口探测到 seccfg 写入
│   ├─ 03-fastboot恢复.md        ← BOOT_1 布局重排与白名单问题
│   ├─ 04-AVB与dm-verity.md      ← 三 vbmeta flags、大端序坑
│   ├─ 05-Magisk-root.md         ← v27 设备端打补丁、KEEPVERITY 坑
│   ├─ 06-Recovery与持久化.md    ← 橙狐/TWRP、为何不被还原
│   ├─ 07-去提示LK补丁.md        ← C.17 与 F.11 两套偏移、反查方法
│   ├─ 08-刷OS4与开机修复.md     ← OS4 全量直刷、bootguard 演进到 v31
│   ├─ 09-回滚与救砖.md
│   └─ 10-踩坑速查.md
├─ scripts\
│   ├─ 01-edl-da\        EDL/DA 通道、驱动、GPT 解析
│   ├─ 02-seccfg\        seccfg 预检、生成候选、写入、擦除、验证
│   ├─ 03-fastboot\      BOOT_1 重排、vbmeta 解析、固件还原
│   ├─ 04-root-recovery\ Magisk 打补丁、rec 取证、LK 补丁（c17 + f11）
│   ├─ 05-os4\           OS4/F.11 全量直刷、super 处理
│   └─ 06-modules\       模块构建、CarWith 安装、DTB/按键取证
└─ files\
    ├─ da\               DA_BR_MT6853.bin
    ├─ seccfg\           解锁前 / 候选(4096B，即实写块) / 解锁后 / 早期512B块 / 预检与擦除回执
    ├─ preloader\        BOOT_1 原件、重排后可进 fastboot 的 BOOT_1、官方 preloader
    ├─ lk\               C.17 原厂/去提示，F.11 原厂/去提示
    ├─ boot\             C.17 与 F.11 的原厂 boot、Magisk 补丁 boot
    ├─ vbmeta\           主/vbmeta_system/vbmeta_vendor 头部与 flags=3 版本
    ├─ recovery\         橙狐 3.5.2_11、橙狐 zip、TWRP Color597 zip
    ├─ magisk\           Magisk v27.0 APK
    ├─ modules\          q2_bootguard(v31) / q2_perf / 已废弃 bootlock / 音量键替代 / CarWith 模块外壳（APK 已下架）
    ├─ drivers\          自签 WinUSB 驱动、UsbDk、Zadig
    └─ app\              com.miui.carlink 4.0.25（已下架，仅本机保留）
```

## 快速开始

**只想复习流程** → 直接读 `docs/02` 到 `docs/08`，按顺序看。

**要重刷当前系统（OS4）** → `scripts\05-os4\flash_f13.ps1`，把里面 `$im` 改到你的 `images` 目录，再按 `docs/08` 的顺序执行。

**要救砖/回锁** → `docs/09`，BROM 永远可用，用 DA 直写备份分区。

**校验手上文件是不是这套** →

```powershell
cd E:\doubao\Q2-Unlock-Library
(Get-FileHash -Algorithm SHA256 .\files\lk\lk-C17-nowarn.bin).Hash
# 期望 69E9C5DDF3686BC1DDE4F2C15020A34DB332D113DF9066C50C325ECC6C0A8B8E
(Get-FileHash -Algorithm SHA256 .\files\seccfg\seccfg-before-unlock.bin).Hash
# 期望 FF523BF7E2AAC36378783C309DF69F0C731F401853FA5D993B3DE99744D4775D
```

## 这台机器的关键指纹

| 项目 | 值 |
| --- | --- |
| 机型 / 平台 | realme Q2 5G `RMX2117CN` / MT6853（天玑800U）/ UFS / A-only |
| 序列号 | `H6495T9LU4YD99JF` |
| 出厂→当前系统 | F.04(A12) → C.17(A11) → A.27(A10) → C.17 → F.11(A12/UI3.0) → **OS4.0.0.22.XONCNM(A17/HyperOS4 移植包)** |
| 解锁状态 | `ro.boot.flash.locked=0`、`device_state=unlocked`、`verifiedbootstate=orange` |
| 当前 root | Magisk v27.0（boot 内，`KEEPVERITY=true`） |
| 当前 rec | 橙狐 3.5.2_11 / TWRP 3.7.0_12-Color597（两版都实测可进） |
| 当前 LK | F.11 去提示版 `MD5 7C9123CA326BEB3149B4B102BAE2456F` |
| flashsize | 127,959,826,432 B（约 119 GiB） |

## 本库已知限制

- **音量+ 键在 OS4 移植包里彻底不可用**：移植包 DTB 按 MT6359 配置，本机实际 PMIC 是 MT6358，EINT 1 根本不存在，内核侧无任何信号，用户态无解。详见 `docs/08`。
- 移植包 `sched_avg.c:1255` 断言 ×11、`failed write pid to memcg` ×219 属内核/framework 缺陷，软件层不可改。
- 开机到锁屏之间约 30 秒黑屏是 SystemUI 建锁屏视图慢所致，模块只能保证"不露桌面"，缩不短。
- 固件、紫罗兰工具箱、58 分区备份等大件**没有复制进库**，见 `MANIFEST.md`。
