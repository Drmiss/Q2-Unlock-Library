# 03 恢复 fastboot（BOOT_1 布局重排）

**BL 解锁 ≠ fastboot 可用。** 这台机器 seccfg 写完后 fastboot 仍然进不去，必须单独处理 `BOOT_1`。

> 注意：这里的 `BOOT_1` **不是 `boot.img`**。`BOOT_1` 是 preloader 分区（`preloader_ufs` 那份），4 MiB；`boot` 是内核 + ramdisk，32 MiB。刷错会直接变砖。

## 一、为什么原厂 BOOT_1 不行

现成指南里的 `patch-preloader` 只接受一个**白名单哈希**的原厂 `BOOT_1`（期望 sha `0a7fde26…ce559`）。本机实测：

- `BOOT_1` 前 **404,484 字节**与 C.17 官方包里的 `preloader_ufs.img` **逐字节相同**
- 整区 sha256 = `8650861d…3780bb`
- **与白名单不符**

原因：那份白名单对应的是 **F.12 时期遗留的 preloader**。指南流程是 F.12 → C.17 降级，而 OTA 降级**不重写 `BOOT_1`**，所以指南假设的 preloader 和本机实际的不一样。

### 试过的重建都失败

用 F.12 卡刷包里的 preloader 重建 4 MiB，试了 5 种布局：

- 纯零填充
- 全 `FF` 填充
- 8K 尾部补零
- 以及另两种偏移对齐组合

**全部未命中白名单哈希** —— 说明那份"原厂镜像"不是靠填充能复现出来的，来源本身不同。

结论：**卡的是来源校验，不是能力**。DA 已经能读写任意分区，刷 TWRP / Magisk / ROM 根本不需要 fastboot。

## 二、实际做法：重排布局生成可进 fastboot 的 BOOT_1

不使用白名单补丁，改为对**本机自己的原厂 BOOT_1** 做布局重排，让 preloader 把 fastboot 口开出来。

- 脚本：`scripts\03-fastboot\build_boot1_fastboot.py`
- 输入：`files\preloader\boot1-original-C17.bin`（4,194,304 B）
- 输出：`files\preloader\boot1-fastboot.bin`（4,194,304 B，sha `68df9bed…`）

写入与校验：

```powershell
# 用 DA 写入 boot1，然后整区回读比对
python mtk.py w boot1 files\preloader\boot1-fastboot.bin
python mtk.py r boot1 boot1-readback.bin
Get-FileHash -Algorithm SHA256 boot1-readback.bin   # 与 68df9bed… 一致
```

脚本：`scripts\03-fastboot\flash_boot1.py`、`write_boot1.py`

`BOOT_2` **保留原样**，作为第二备份，全程不动。

## 三、验收

```
fastboot devices
H6495T9LU4YD99JF	fastboot

fastboot getvar unlocked          → yes
fastboot getvar secure            → no
fastboot getvar warranty          → no
fastboot getvar max-download-size → 0x8000000
fastboot getvar slot-count        → 0        # A-only
```

`is-userspace: no` 才是真 fastboot（不是 fastbootd）。

## 四、电脑端驱动坑

- 正常开机后 `adb reboot bootloader`，本机**缺 `201C` 接口驱动**，fastboot 查不到设备。
- 装上匹配签名的驱动后 `fastboot devices` 立刻正常。
- 退出 fastboot 时本机曾进"关机充电"界面，长按电源即正常开机——**几行英文、黑屏、USB 提示音都不能算验收通过**。

## 五、回滚

- fastboot 通道：`fastboot flash boot1 files\preloader\boot1-original-C17.bin`
- fastboot 不可用：走 DA/BROM 直写 `boot1`，源文件同上
- 前提：任何时候都必须先把**自己的**原厂 `BOOT_1` 读出来存好（本库这份只对这台机器有效）

## 六、一句话记法

> 白名单哈希对不上，不是文件坏了，是它要的是 F.12 的 preloader；本机 C.17 的 `BOOT_1` 前 404,484 字节和官方 `preloader_ufs.img` 一字不差，重排布局才是正路。
