---
name: jlc-easyeda-pro-skill
description: >-
  嘉立创EDA专业版（EasyEDA Pro / JLCEDA Pro）全流程设计与自动化技能：整合官方
  easyeda-cli 操作工作流、嘉立创官网 PCB 工艺能力规范、嘉立创 SMT 贴片与元器件选型规范
  （Basic/Extended、BOM/CPL、极性、Mark点、工艺边、参数核验）、原理图/符号库/封装命名规范，
  以及 P0–P7 布局布线工程法则。只要用户要画原理图、设计 PCB、选立创元器件、查嘉立创工艺/DFM 规范、
  通过 `lceda-pro`/`easyeda-pro` CLI 建工程或出 Gerber/BOM/CPL，优先加载本技能。
---

# 嘉立创EDA专业版 · 全流程设计规范与 CLI 自动化技能 (`jlc-easyeda-pro`)

本技能把三套分散的知识整合为一套可执行、可验收的统一工作规范：

1. **CLI 自动化层**（源自官方 `easyeda-cli-skill` 及 4.1.128 实测）：客户端检测、`--help` / `doc api` / `doc format` 渐进式发现、异步 Source API 与等待屏障、会话管理。
2. **嘉立创官方制造与贴片规范**（源自 `jlc.com` / `jlc-smt.com` / `prodocs.lceda.cn` / `jlcpcb.com`）：PCB 工艺极限与推荐值、阻焊桥、盘中孔、SMT 器件间距、Mark 点、工艺边、Basic/Extended 选型、BOM/CPL 与 0° 方向、封装 `[PKT]` 命名体系。
3. **电路与 PCB 工程法则**（整合自 `easyeda-agent` 实战规则手册）：原理图分区与连线铁律、元器件参数核验铁律、P0–P7 布局优先级、去耦与热回路、信号完整性、铺铜禁忌、双层/四层叠层与 DRC 门禁。

> **冲突裁决顺序（权威优先级）**
>
> 1. **本机运行的 `lceda-pro` / `easyeda-pro` 的 `--help` 与 `doc api` / `doc format` 输出**（CLI 接口与文件格式的唯一权威）
> 2. **嘉立创官网最新工艺能力页 / 下单系统实时规则 / 原厂 Datasheet**（制造与电气参数的唯一权威）
> 3. **本技能 `references/` 规范文档**（人读与 AI 门禁依据）
> 4. **经验/历史案例**（仅作参考，不能覆盖上述三条）

---

## 按任务按需加载参考（Progressive Disclosure）

不要一次性读完所有参考文件，按当前阶段按需读取：

| 当前阶段 / 任务 | 必读参考文件 |
| --- | --- |
| 启动 CLI、检测客户端、建工程、跑 `invoke` / Source API / 自动布线 / 导出 | [cli-automation-playbook.md](references/cli-automation-playbook.md) |
| 选型、查 LCSC C 号、核验电阻/电容/IC/LED 参数、判断 Basic/Extended、准备 BOM/CPL/Mark/工艺边 | [jlcpcb-smt-and-bom-specs.md](references/jlcpcb-smt-and-bom-specs.md) |
| 画原理图、排布分区、处理引脚/网络/NC/位号、建符号或核对封装命名 | [schematic-and-library-specs.md](references/schematic-and-library-specs.md) |
| 设置 PCB 线宽/间距/过孔/阻焊桥/板边/丝印/槽孔/邮票孔/盘中孔 | [jlcpcb-pcb-specs.md](references/jlcpcb-pcb-specs.md) + [jlcpcb-rules.json](references/jlcpcb-rules.json) |
| PCB 布局、P0–P7 裁决、去耦/热回路、USB/Type-C/晶振/差分、铺铜与禁布区、DRC 收尾 | [pcb-layout-routing-specs.md](references/pcb-layout-routing-specs.md) |

---

## 端到端标准工作流（S0 → S6）

### S0. 明确约束与运行环境
- 明确供电电压范围（例如 1S 锂电 `3.0V–4.2V`，**严禁用仅支持 4.5V+ 的 NE555，必须用 CMOS TLC555/LMC555**）、接口类型（如 Type-C 仅电源/带 USB 2.0）、电流预算、板框/机械约束与目标层数（默认双层 1oz）。
- 先检测本地客户端：运行本技能自带的 `scripts/detect-easyeda-cli.sh`（macOS/Linux/Git Bash）或 `scripts/detect-easyeda-cli.ps1`（Windows PowerShell），加上 `--doctor`；或直接探测 `lceda-pro` / `easyeda-pro` 的 `--help`、`doctor`、`mode query`。
- 确认运行模式：`ONLINE`（云端工程，不支持 `getProjectsPaths()`，不可切离线）、`HALF_OFFLINE` 或 `OFFLINE`（本地 `.eprj3` 双向同步）。

### S1. 器件选型与身份核验（严禁凭记忆猜）
- **优先使用立创基础库（Basic Part）**免换料费；避开 `C99xxxxxxx` 社区伪编号。
- 保留完整来源：`厂商 + MPN + LCSC C 号 + 封装名 + 符号 UUID + 关键电气参数原始单位`（区分 `mΩ` 与 `MΩ`！）。
- **逐脚核验真实几何**：用 `LIB_Symbol.getGeometry` / `SCH_SourcePin.getGeometry` 读取真实 `pinNumber`、`pinName`、`side`、`x/y` 和极性（**同为 0805 LED，不同料号如 `NCD0805R1` 与 `KT-0805G/Y` 的 1/2 脚极性可能完全相反！**）。

### S2. 原理图设计（Source API 优先）
- 使用 A4 标准图纸与完整标题栏信息；按**电源左 → 主控/核心中 → 驱动/输出右**分区。
- **连接铁律**：每个接入网络的引脚必须先拉出**非零长度、水平或垂直**的导线桩（建议 20–30 raw）；禁止斜线、禁止零长占位线、禁止穿过无关引脚、禁止 T 型交点漏标 junction。
- 所有**有意不接**的引脚（如 Type-C 的 SBU/DP/DN、555 的 DISCH、DW01A 的 TD 等）**必须显式调用 `setNoConnect`**。
- 写完 Source 后必须 await 正确屏障：
  - 要读网表 / 跑 DRC → `SCH_Document.waitForAllDocsConsistent()`
  - 要读取磁盘 `.eprj3` / 关会话 → `SCH_SourceDocument.waitForPersistReady()`
- 跑 `SCH_Drc.check(true, false, true)`，区分 `error`/`fatalError` 与 `warn`，**error 必须清零**。

### S3. PCB 初始化与工艺规则对齐
- 打开并激活目标 PCB → `PCB_Document.importChanges(undefined, true)`（无头会话必须传 `force=true`）。
- 读回实板器件与网表核对位号/网络完整度，确认**无游离/重复 Board**。
- 先画板框（推荐圆角矩形 `R = 2–3mm`，确保不切安装孔），再按 [jlcpcb-pcb-specs.md](references/jlcpcb-pcb-specs.md) 核对板载规则：
  - 常规双层板推荐：**线距 ≥ 6mil**（极限 4mil）、**普通信号 ≥ 6–10mil**（0.15–0.25mm）、**电源支线 ≥ 10mil (0.25mm)**、**电源主干 ≥ 16–20mil (0.4–0.5mm)**、**过孔 0.3mm/0.6mm**（电源/散热阵列按电流配置）、**铜到板边 ≥ 0.3mm（V-Cut ≥ 0.4mm）**。

### S4. PCB 布局（严格遵守 P0 → P7 优先级）
- **P0 机械/板边接口**：安装孔 → 板边连接器（Type-C 鼻尖突出板框 0.5–1mm、插拔走廊净空）→ 锁定。
- **P1 安全间距/隔离**：高压/隔离区（纯低压板跳过）。
- **P2 热回路与关键去耦**：开关电源输入回路、IC 去耦电容（2 层板距电源脚 ≤150mil）、晶振+负载电容贴近 MCU 振荡脚。
- **P3 回流连续性**：保证完整参考地，避免高频信号跨分割或贴板边。
- **P4 热管理**：发热器件（如 TP4056）底焊盘打 GND 散热过孔阵列，电解电容远离热源 ≥5mm。
- **P5 功能分区**：模块化成不重叠区块。
- **P6 DFM**：SMD 间距 ≥0.2–0.3mm、大件旁 ≥1.0mm、SMD 与插件 ≥0.5mm、禁普通表贴盘中孔、同类件/极性朝向统一、必要时加 Mark 点与工艺边。
- **P7 收尾美化**：栅格对齐、位号与逐脚功能/极性丝印（**不压焊盘、不压元件本体下方、字高 ≥1.0mm、线宽 ≥0.15mm**）。

### S5. PCB 布线、铺铜与原生 DRC
- 禁止 90° 直角走线（用 45° 折线或圆弧）；相邻同网焊盘先分别出线再连接；关键网/电源网优先手布或指定更宽线宽类。
- 启动 `PCB_Document.startAutoRouting`（推荐 `ULTRA_FAST` + `engineConfig`）并轮询 `getAutoJobStatus` 到终态。
- 双层板顶/底层铺 GND 动态铜（去孤岛、铜到边 ≥0.3–0.5mm），必要处补 GND 缝合孔（间距 ≤2mm 或按热焊盘 1mm 阵列），避免孤铜与无网死铜。
- **终验铁律**：显式保存 → 重载/刷新铺铜 → `PCB_Drc.checkDetailed()` 逐项清零（短路=0、未连接=0、间距违规=0、板边违规=0）。

### S6. 交付、导出与会话清理
- 导出并核验所需资料：原理图 PNG/SVG/PDF、网表、BOM（带立创 C 号与 Basic/Extended 标注）、Gerber、Pick & Place 坐标文件（mm + 确认 0° 方向与极性）、DRC 摘要。
- 在回复中报告：检测到的版本与运行模式、关键选型/计算依据、DRC 结果、导出文件路径，并明确说明尚未覆盖的实物/硬件验证项。
- **关闭本任务创建的 CLI 会话**：`session close --session <id> --destroy`（绝不关闭 `origin:user` 的用户窗口）。

---

## 核心高频红线（违反即返工）

1. **电压匹配**：`NE555` 最低 4.5V，1S 锂电（3.0–4.2V）必须用 CMOS `TLC555` / `LMC555` / `ICM7555`。
2. **Type-C 充电**：`CC1`、`CC2` 必须**各接一颗独立 `5.1kΩ` 下拉到 GND**，否则 PD 充电头不输出 5V。
3. **锂电保护**：`DW01A` 的 `GND`（6 脚）与 `FS8205A` 的 `S1`（2/3 脚）接电池 **`B-`**；系统 `GND`（含 `TP4056` GND/EP、`Type-C` GND、负载地）接 `FS8205A` 的 **`S2`**（6/7 脚），**严禁把 `B-` 和 `GND` 直接短接**。
4. **LED 极性**：永远先看 `getGeometry` 返回的 `pinNumber`/`pinName`（`A`/`+` vs `K`/`-`），禁止按封装名猜正负极。
5. **电阻 SI 单位**：`330mΩ = 0.33Ω`，与 `33Ω` / `330MΩ` 严格区分大小写。
6. **丝印与盘中孔**：丝印绝不压焊盘；常规双层板不要在普通 SMD 焊盘上直接打未塞孔过孔。
7. **DRC 布尔值陷阱**：`SCH_Drc.check(true, false, false)` 会把 `warning` 也算成 `false`，务必用 `includeVerboseError=true` 读取明细分类判断。
8. **保存与验证**：`invoke` 外层 `ok:true` 只代表 JS 跑完了，**不代表业务成功**；Source API 必须检查内部 `res.ok` 并等待对应 barrier。
