# 05 Magisk root（面具）

结论先给：**必须用设备端打补丁，且必须 `KEEPVERITY=true KEEPFORCEENCRYPT=true`**，否则打出来的 boot 起不来。

## 一、为什么不能在 TWRP 里直接刷 zip

TWRP 里刷 Magisk 23 的 zip 失败：

```
mount /dev/block/dm-0 on /system failed: I/O error
```

原因：`/system` 是 **erofs + dm 只读映射**（`/sys/block/dm-0/ro = 1`），TWRP 挂不上。系统级 zip 在 TWRP 里基本都会这样失败。

所以走 **Magisk APK 自带的 `assets/boot_patch.sh`** 在设备上直接改 boot.img，绕开 `/system` 依赖。

## 二、物料

- Magisk **v27.0** 官方 APK：12,498,796 B，sha `F511BD33…`（本库 `files\magisk\Magisk-v27.0.apk`）
- 下载坑：GitHub 直连不通，走 `gh-proxy.com` 镜像才下到
- 原厂 boot：C.17 用 `files\boot\boot-C17-stock.img`，F.11 用 `files\boot\boot-F11-stock.img`

### 关键一步：把 arm64 二进制摆成 assets 同名

APK 里的 `lib/arm64-v8a` 有 `magiskboot` / `magiskinit` / `magisk64` / `magiskpolicy` / `busybox`，`lib/armeabi-v7a` 有 `magisk32`。但 `boot_patch.sh` 是从 `assets/` 找同名文件的，**PC 端的 `lib/x86*` 全部不可用**。

`scripts\04-root-recovery\prep27.py` 就是干这件事：把 arm64-v8a 与 armeabi-v7a 的二进制复制成 `assets/` 下的同名文件。

## 三、打补丁流程（F.11 实测，C.17 同理）

```bash
# 1. 推物料
adb push assets/. /data/local/tmp/m27/
adb push boot-F11-stock.img /data/local/tmp/m27/boot.img

# 2. 设备端打补丁（两个开关都要 true）
adb shell "cd /data/local/tmp/m27 && chmod -R 755 . && KEEPVERITY=true KEEPFORCEENCRYPT=true sh boot_patch.sh boot.img"

# 3. 取回
adb pull /data/local/tmp/m27/new-boot.img new-boot-f11-magisk.img
```

```bash
# 4. 写入
fastboot flash boot new-boot-f11-magisk.img
```

## 四、`KEEPVERITY` 这个坑（最重要的记录）

| 设置 | 结果 |
| --- | --- |
| 默认 `KEEPVERITY=false` | **boot 起不来**，LK 约 4 秒后掉回 fastboot |
| `KEEPVERITY=true` + `KEEPFORCEENCRYPT=true` | 正常启动 |

Magisk 23 和 v27 **都是这个表现**。原因是这台机器的 AVB/dm-verity 链路在 boot 里还有依赖，关掉 verity 就不满足 LK 的校验前置条件。

> 这跟 `docs\04` 里"vbmeta 三个都置 flags=3"不冲突：vbmeta 是分区级开关，`KEEPVERITY` 是 boot 内部补丁策略，两个都要对。

## 五、产物与指纹

| 文件 | 系统 | MD5 | 大小 |
| --- | --- | --- | --- |
| `boot-C17-magisk27-keepverity.img` | C.17 | — | 33,554,432 B |
| `boot-F11-magisk27-keepverity.img` | F.11 | `9ACBEA5F1C2811D4AEB9349B3FB332FD` | 33,554,432 B |

F.11 补丁 boot 的 sha256 = `7ACD342793485B433DA4400023471DFCAB64E044A56C57BD0F9EBDD64F826B0E`，原厂 boot MD5 = `CCDC6FFA13DDD376179C8276012F0772`。

## 六、验证

```bash
adb shell getprop sys.boot_completed   # 1
adb shell ps -A | grep magiskd         # 有 magiskd
adb shell su -c id                     # uid=0(root) context=u:r:magisk:s0
adb shell magisk -V                    # 27000
adb shell magisk -v                    # 27.0:MAGISK:R
adb shell ls -l /system/bin/su /debug_ramdisk/su   # 都软链到 ./magisk
```

## 七、双清之后"root 丢了"是错觉

本机实测过一次：双清后 Magisk App 没了，用户以为 root 全丢。实际：

- boot 分区 sha256 仍是 `6640BCF6…`（就是那份 Magisk v27 + KEEPVERITY=true 的补丁 boot）
- **root 一直在 boot 里**，只是 `/data` 清空把 Magisk App 删了

处理：重装 `Magisk-v27.0.apk` 即可，`magiskd` 会重新跑起来，`su -c id` 立刻恢复 `u:r:magisk:s0`。不需要重新打补丁。

## 八、回滚（卸 root）

```bash
fastboot flash boot files\boot\boot-F11-stock.img   # 或 boot-C17-stock.img
```

会同时掉 root。注意：**一旦 boot 回到原厂，第三方 recovery 就会被 `install-recovery.sh` 还原掉**（机制见 `docs\06`）。
