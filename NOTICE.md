# 来源、许可与风险声明

## 一、本库的定位

这是一份**单机实测记录 + 物料归档**：所有结论都来自一台真实设备（realme Q2 5G `RMX2117CN`）上的实际操作与回执。
目的是给自己复盘、以及在同型号设备上少踩坑，**不是通用教程**。

## 二、第三方组件与许可

| 组件 | 在本库中的位置 | 来源 | 许可 / 归属 |
| --- | --- | --- | --- |
| `DA_BR_MT6853.bin` | `files\da\` | MediaTek Download Agent（第三方分发） | 归属联发科，**不可再分发**，仅本机自用留档 |
| mtkclient | `MANIFEST.md` 索引（未复制） | 开源社区 BROM/DA 工具 | GPL-3.0 |
| TWRP / OrangeFox | `files\recovery\` | Team Win / OrangeFox 社区 | GPL 系，保留原作者署名 |
| Magisk v27.0 | `files\magisk\` | topjohnwu/Magisk | GPL-3.0 |
| CarWith（`com.miui.carlink` 4.0.25） | `files\app\`、`files\modules\carwith-privapp` | 小米 | **专有软件**。2026-12-15 已从公开仓库与 Release 下架，仅本机保留，仓库不再分发 |
| HyperOS 4 移植包 | 未收录（见 MANIFEST） | 第三方移植作者，非 realme/小米官方 | 非官方包，版权归原厂 |
| realme 官方固件（C.17 / F.11 / F.07） | 未收录（见 MANIFEST） | realme 官方 | 原厂版权 |
| Zadig / UsbDk | `files\drivers\` | 开源 USB 工具 | 各自上游许可 |
| 紫罗兰工具箱 V3.7 | 未收录（见 MANIFEST） | 第三方整合工具包 | 依其原始说明使用 |
| 自签 WinUSB 驱动（`mtkwu.inf`/`.cer`/`.cat`） | `files\drivers\` | 本机自制 | 仅用于本机测试签名，**不具通用性** |

> 本库不重新分发上述任何组件的许可证文本之外的权利。若你要对外分享，请先删除 `files\da\`、`files\app\`、`files\magisk\` 与所有原厂/移植固件。

## 三、隐私与设备标识（重要）

本库包含**设备专属**内容：

- 序列号 `H6495T9LU4YD99JF`（出现在 README、docs、以及部分日志里）
- `seccfg`（含设备锁定状态与硬件绑定字段）
- `preloader`（`BOOT_1` 原厂/重排版本）
- 与本机 UFS 分区表、flashsize 绑定的偏移与哈希

**结论：不要把本库原样上传到公开仓库或网盘。** 若确需公开，至少：

1. 删除 `files\da\`、`files\app\`、`files\seccfg\`、`files\preloader\`、`files\boot\`、`files\lk\`
2. 全文替换序列号为 `SN_REDACTED`
3. 删除 `bootcap`、`carwith` 相关日志中的 SN / MAC / IMEI 残留

## 四、风险声明

刷机、改 seccfg、改 LK、改 vbmeta 都有**不可逆**风险：

- **变砖**：刷错分区（尤其把 `boot.img` 写进 `BOOT_1`）可能直接无法开机，只能靠 BROM 救
- **丢数据**：解锁、跨版本升级、双清都会清空 `/data`
- **失保修**：解锁后 `verifiedbootstate=orange`，官方售后可据此判定
- **安全降级**：解锁 + 关闭 verity + root 会削弱系统完整性保护，勿在此状态下处理敏感账号
- **移植包本身不稳定**：OS4 是第三方移植，存在音量键失效、调度断言、内存记账失败等已知缺陷

本库作者不对任何设备损坏、数据丢失、保修失效或衍生损失负责。**照做即表示你自行承担全部风险。**

## 五、适用范围

- 仅适用于 **realme Q2 5G（`RMX2117CN` / MT6853 / UFS / A-only）**
- 库内镜像与 seccfg **只对 `H6495T9LU4YD99JF` 这一台有效**
- 其他机型、其他批次、其他系统版本，偏移与哈希全部不同，**不得套用**

## 六、致谢

- mtkclient 社区（BROM/DA 通道与 seccfg 解析）
- TWRP / OrangeFox 团队（recovery）
- Magisk（topjohnwu）
- 以及此前整理 C.17 降级与解锁思路的公开资料作者
