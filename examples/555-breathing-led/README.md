# 实战闭环案例：1S 锂电池供电、Type-C 充电 555 呼吸灯板（v2）

本目录保存了使用 **`jlc-easyeda-pro-skill`** 在 **JLCEDA Pro v4.1.128（ONLINE 模式，零扩展）** 从零新建工程 **`555呼吸灯板_TypeC充电_v2`** 并完整跑通原理图 → PCB → DRC → 制造资料导出的真实产物。

## 关键指标总览

| 维度 | 实测结果 |
| --- | --- |
| 器件总数 | **31 颗**（`Basic=23`, `Extended=8`，零 `C99xxxxxxx` 伪编号） |
| 独立网络 | **26 条**（含严格隔离的锂电保护 `B_NEG` 与系统 `GND`） |
| 引脚处理 | **105 个引脚**（已连 `94`，显式 `No-Connect` `11`） |
| 核心电路参数 | `TP4056` 充电电流 `545.5 mA`（`R3=2.2kΩ`）、`TLC555` 呼吸周期 `3.05 s`（`R8=10kΩ`, `C6=220µF`） |
| 原理图 DRC | **`0` fatalError / `0` error / `0` SHOWDANDLING / `0` CHECKFLOATPIN**（仅 1 条库编码 `ATTRMATCHCODE` warn） |
| PCB 规格 | **58 × 36 mm** 圆角矩形（`R=2.54mm`），2 层 1oz，绿油 |
| 布线与铺铜 | **`303` 条走线 / `25` 颗过孔 / 双面动态 `GND` 铺铜**（距板边内缩 `16mil≈0.40mm`，自动去孤岛） |
| 飞线（Ratlines） | **`0`** |
| **原生 PCB DRC** | **`state: "passed"` · `totalCount: 0` · `failedItems: 0`**（间距/物理/连接/网表/爬电 8 大类全 0） |

## 本目录交付文件

- `schematic.png` / `schematic.svg`：完整 4 分区原理图（避开 A4 标题栏，无短路/悬空）
- `schematic_drc.json`：原理图 DRC 实测结果
- `bom.csv`：由嘉立创EDA导出的真实 BOM
- `netlist.enet`：由嘉立创EDA导出的网表
- `pcb.png` / `pcb.pdf`：PCB 渲染视图与 PDF（如导出接口支持）
- `pcb_drc.json`：原生 `PCB_Drc.checkDetailed()` 全 0 违规凭证
- `gerber.zip`：制版 Gerber 文件
- `pick_and_place.csv`：SMT 坐标文件（CPL）

> 提示：本目录验证的是**软件端设计闭环与 DRC/导出通过**；打样焊接前仍建议在嘉立创下单预览页再次人工核对 `Type-C` 开口方向、电池座 `+ / -` 极性丝印与 `LED` 0° 贴装方向。
