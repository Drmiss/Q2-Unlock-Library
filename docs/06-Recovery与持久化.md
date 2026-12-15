# 06 Recovery 与"为什么不掉"

## 一、两套 rec 都能用

| 镜像 | 版本 | 大小 | 校验 | 本机表现 |
| --- | --- | --- | --- | --- |
| 橙狐（`orangefox.zip` 内 `TWRP/recovery.img`） | **3.5.2_11**（Android 11） | 134,217,728 B | sha256 `83ccf093…` | 正常显示、adb 可用、root |
| TWRP Color597 | **3.7.0_12-Color597**（Android 12） | 134,217,728 B | MD5 `0dde6c24b6a3a9dc4cb9ce32d89ee648`，SHA1 `2a98fda51aa741533445edd9304b4b55d69e13e6` | F.11 上不黑屏，`ro.build.product = RMX2117` |

固化的镜像：`files\recovery\recovery_orangeFox-3.5.2_11.img`；zip 与 TWRP 包在 `files\recovery\` 下。

### 黑屏经验（很实用）

`TWRP-安卓12-Color597-V1.1` 和早期 fastboot 直刷的橙狐，都出现过 **USB 在枚举但屏幕全黑**。最后用**工具箱重刷 11 橙狐**后显示正常。

> 同一个镜像，**不同的刷写方式结果不同**。遇到黑屏先别换镜像，先用工具重刷一次。

## 二、为什么第三方 rec 不会被系统还原（重要机制）

这是很多人搞不明白的点：刷了 rec，重启几次就变回官方 rec。本机把机制查清了。

### 触发链

`/vendor/etc/init/vendor_flash_recovery.rc`：

```
service vendor_flash_recovery /vendor/bin/install-recovery.sh
    class main
    oneshot
```

**每次启动都跑一次**。脚本逻辑：

1. `applypatch --check recovery … 2b747be9` —— 检查 recovery 是不是期望的官方版本
2. 不等 → `applypatch --patch /vendor/recovery-from-boot.p --source boot:33554432:ce65f895… --target recovery …` —— 用补丁还原官方 rec

### 关键：还原要求 boot 是原厂

`--source boot:33554432:ce65f895…` 里那个 `ce65f895…` 是**原厂 boot 的 sha1**。

- boot 还是原厂 → 源校验通过 → **rec 被换回官方**
- boot 被 Magisk 改过 → 源校验失败 → 还原 **failed** → **第三方 rec 得以保留**

也就是说：**"rec 不掉"不是我们做了什么保护，而是 boot 被改过这个事实带来的副作用。**

### 复发条件

- **把 boot 刷回原厂（卸 Magisk）** → rec 会被还原
- **做官方 OTA** → 同上

只要 Magisk 还在 boot 里，rec 就不会被覆盖。本机实测：完整走一遍「rec → 系统（`boot_completed=1`）→ rec」，recovery 分区 MD5 始终 `9981D6B4…` / `83ccf093…` 未变。

### 旁证

- `/system` 是 **erofs 只读**，里面**没有** `recovery-from-boot.p`
- 还原源只在 `/vendor`：`/vendor/recovery-from-boot.p`，**30,703,949 B**

### 失败过的思路

试过用 Magisk 模块遮蔽 `/vendor` 这两个文件（`/data/adb/modules/norestore`）—— **未生效**，magic mount 没挂上。

但按上面的机制，**其实不需要它**。这个模块留档在 `files\modules\q2_bootlock-deprecated` 之外，脚本在 `scripts\04-root-recovery\mk_norestore.sh`。

## 三、rec 里的写入能力边界

| 目标 | TWRP 界面刷 zip | fastbootd |
| --- | --- | --- |
| `/system` 等只读 dm 映射 | ❌ 必失败（`I/O error`） | ✅ `is-logical:system: yes` 可写 |
| `boot` / `recovery` / `lk` | ✅ | ✅ |

TWRP 自带 fastbootd，`adb reboot fastboot` 进 fastbootd 后就能写动态分区。

super 总量 `0x1E5000000`（8.15 GB），已用约 6.25 GB —— 空间紧，这也是后面"CarWith 不能直接写进系统"的原因。

## 四、常用命令

```bash
# 刷 rec
fastboot flash recovery files\recovery\recovery_orangeFox-3.5.2_11.img

# 进 rec 并确认
adb reboot recovery
adb devices            # 应显示 recovery
adb shell getprop ro.twrp.version

# 回官方 rec（会让 rec 恢复官方）
fastboot flash recovery <private\backup\recovery.bin>
```

## 五、脚本

- `scripts\04-root-recovery\root_check.sh` / `root_check2.sh` —— 以 root 查还原文件与 rec 分区哈希
- `scripts\04-root-recovery\mk_norestore.sh` —— 生成 norestore 模块（留档，未生效）
- `scripts\04-root-recovery\chk_sys.sh` —— 查 `/system` 只读态与 dm 映射

## 六、结论速记

> rec 能不能保住，取决于 **boot 有没有被改**。想要第三方 rec 长期存活，就别把 boot 刷回原厂。
