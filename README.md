# jlc-easyeda-pro-skill

**中文** | [English](#english)

一套面向 AI Agent（Claude Code、Codex、Cursor、Gemini CLI、Antigravity、OpenCode 等）的**嘉立创EDA专业版（EasyEDA Pro / JLCEDA Pro）全流程设计与自动化开源技能**。

**无需在嘉立创EDA内安装任何扩展/插件**——直接调用桌面客户端内置 CLI（v4.1.70+），并将嘉立创官网 PCB 工艺能力规范、SMT 贴片与元器件选型规范、原理图/符号库/封装命名规范、P0–P7 布局布线工程法则以及**离线 DFM 自动校验脚本与 3 个可复现测试案例**整合进同一个跨平台仓库。

---

## 目标验收表

| 编号 | 目标项 | 验收标准 | 对应交付物 / 验证方式 | 状态 |
| --- | --- | --- | --- | --- |
| G1 | 零扩展直连内置 CLI | 无需安装 `.eext` 扩展，自带跨平台客户端检测脚本 | `scripts/detect-easyeda-cli.{sh,ps1,cmd}` / 案例 1 | ✅ 已完成 |
| G2 | 嘉立创 PCB 工艺规范整合 | 覆盖 1oz–4.5oz 线宽/线距、过孔/焊环、6层+免费盘中孔、阻焊桥、槽孔/邮票孔/V-Cut、丝印与叠层 | `references/jlcpcb-pcb-specs.md` + `references/jlcpcb-rules.json` | ✅ 已完成 |
| G3 | SMT 与元器件选型规范整合 | 覆盖 Basic/Extended、禁 `C99xxxxxxx` 伪编号、`mΩ`/`MΩ` 单位核验、BOM/CPL/0°极性、Mark 点、工艺边、器件间距 | `references/jlcpcb-smt-and-bom-specs.md` | ✅ 已完成 |
| G4 | 原理图、库与 PCB 工程规范 | 覆盖 y-UP/5 raw 网格、非零桩线、`#` 低有效、立创 `[PKT]` 封装命名、P0–P7 布局优先级、铺铜与 DRC 清单 | `references/schematic-and-library-specs.md` + `references/pcb-layout-routing-specs.md` | ✅ 已完成 |
| G5 | 离线 DFM 与电气红线检查器 | 零第三方依赖 Python 脚本，可自动放行正例并拦截全部反例 | `scripts/check_dfm_rules.py` / 案例 2 | ✅ 已完成 |
| G6 | 真实硬件设计参数与极性审计 | 对「1S 锂电 Type-C 充电 555 呼吸灯板」进行真实充电电流、呼吸周期、达林顿负载率、LED 极性与引脚覆盖率审计 | `tests/fixtures/555_breathing_led_spec.json` / 案例 3 | ✅ 已完成 |
| G7 | 跨平台开源交付 | 公开仓库、中文 README、目标验收表、连续 Commit 记录、至少 3 个可运行测试案例 | 本仓库 (`Aki-Autumn/jlc-easyeda-pro-skill`) + `tests/run_all.py` | ✅ 已完成 |
| G8 | 真实 JLCEDA Pro 全流程闭环 | 从零新建工程跑通 31 器件原理图 + 58×36mm PCB + 自动布线 + 双面铺铜 + DRC=0 + 导出 Gerber/BOM/CPL | [`examples/555-breathing-led/`](examples/555-breathing-led/README.md) | ✅ 已完成 |

---

## 环境要求

| 项目 | 要求 |
| --- | --- |
| Python | **Python 3.9+**（运行离线 DFM 检查器与 3 个测试案例，零第三方依赖） |
| 嘉立创EDA专业版桌面客户端 | **v4.1.70+**（推荐 **v4.1.118+**，仅实际驱动画布/Source API 时需要；案例 2、3 支持纯离线运行） |
| 发行版 | 国内版 `lceda-pro`（[lceda.cn](https://lceda.cn/page/download)）或国际版 `easyeda-pro`（[easyeda.com](https://easyeda.com/page/download)） |
| 不需要 | **无需**在嘉立创EDA里安装任何扩展/插件，也无需额外 daemon |
| 不支持 | 网页版（无内置 CLI）、旧版 6.x 标准版 |

---

## 安装步骤

### 1. 克隆仓库

```bash
# 本地运行测试与开发
git clone https://github.com/Aki-Autumn/jlc-easyeda-pro-skill.git
cd jlc-easyeda-pro-skill
```

### 2. 安装到各 AI Agent 平台（直接可用）

| Agent 平台 | 安装命令 / 目标目录 |
| --- | --- |
| Claude Code | `git clone https://github.com/Aki-Autumn/jlc-easyeda-pro-skill.git ~/.claude/skills/jlc-easyeda-pro-skill` |
| Antigravity / Gemini CLI（Windows PowerShell） | `git clone https://github.com/Aki-Autumn/jlc-easyeda-pro-skill.git "$HOME\.gemini\config\skills\jlc-easyeda-pro-skill"` |
| 项目级通用目录（`.agents/skills`） | `git clone https://github.com/Aki-Autumn/jlc-easyeda-pro-skill.git .agents/skills/jlc-easyeda-pro-skill` |
| Codex / Cursor / OpenCode 等 | 放入各自 skills 目录，保证 `SKILL.md` 直接位于 `jlc-easyeda-pro-skill/SKILL.md` |
| 网页端无终端 AI | 上传 `SKILL.md` 与 `references/` 作为知识库参考 |

也可以直接把下面一句话发给支持安装技能的 AI Agent：

> 请安装 `jlc-easyeda-pro-skill`：从 `https://github.com/Aki-Autumn/jlc-easyeda-pro-skill.git` 克隆到本平台的 skills 目录下的 `jlc-easyeda-pro-skill/` 文件夹，确保 `SKILL.md` 直接位于该目录中，并运行 `python tests/run_all.py` 验证安装。

---

## 复现说明：3 个可运行的测试案例

一键运行全部 3 个测试案例：

```bash
python tests/run_all.py
```

也可以逐个单独运行：

### 案例 1：跨平台嘉立创EDA专业版 CLI 检测脚本校验

- **运行命令**：
  ```bash
  python tests/test_case_1_detect_cli.py
  ```
- **验证内容**：在 Windows 调用 `scripts/detect-easyeda-cli.ps1 -NoProbe`，在 macOS/Linux 调用 `scripts/detect-easyeda-cli.sh --no-probe`，校验返回 JSON 的结构与 10 项必需字段（`ok`、`skill`、`os`、`arch`、`distribution`、`edition`、`product`、`executable`、`onPath`、`warnings`）。
- **预期结果**：
  - 退出码 `0`；
  - 若本机已安装客户端，输出 `[PASS] 已检测到客户端: JLCEDA Pro (lceda-pro) | ...`（或国际版 `EasyEDA Pro`）；
  - 若本机未安装客户端，安全返回 `ok=false` 且输出 `[PASS] 本机未检测到客户端，检测脚本已按规范安全返回 ok=false（结构校验通过）`；
  - `JSON 字段完整度: 10/10 项齐全`。

### 案例 2：嘉立创 PCB / SMT / 电气红线 DFM 自动校验

- **运行命令**：
  ```bash
  python tests/test_case_2_dfm_check.py
  ```
  或直接单独调用检查器查看明细：
  ```bash
  python scripts/check_dfm_rules.py tests/fixtures/555_breathing_led_good.json
  python scripts/check_dfm_rules.py tests/fixtures/bad_design_cases.json
  ```
- **验证内容**：基于 `references/jlcpcb-rules.json` 对正例（`555_breathing_led_good.json`，31 颗真实立创库器件）与反例（`bad_design_cases.json`，故意注入 17 类违规）执行自动化检查。
- **预期结果**：
  - 测试脚本退出码 `0`；
  - 正例返回退出码 `0`、`errors=0`、`BOM 共 31 颗 (Basic=23, Extended=8)`；
  - 反例返回退出码 `1`，精准命中 `17/17` 类全部违规项（含 1S 锂电误用 `NE555`、Type-C `CC1/CC2` 缺 `5.1kΩ`、`B-` 短接 `GND`、`C99xxxxxxx` 伪编号、`330mΩ` 单位误标、`NCD0805R1` 反接、过孔焊环不足、2 层板未塞孔盘中孔、阻焊桥不足、V-Cut 边距不足、丝印压焊盘等）。

### 案例 3：555 呼吸灯板电路参数验算与引脚/极性全量审计

- **运行命令**：
  ```bash
  python tests/test_case_3_555_netlist_audit.py
  ```
- **验证内容**：读取 `tests/fixtures/555_breathing_led_spec.json`，独立验算 `TP4056` 充电电流、低压 CMOS `TLC555` 呼吸周期、`4.2V / 3.7V / 3.3V` 三种锂电电压下的达林顿负载占比与单颗 LED 电流，并核验 `NCD0805R1` 与 `KT-0805G/Y` 的不同极性引脚映射、`B-` 与 `GND` 严格隔离以及全部引脚覆盖率。
- **预期结果**：
  - 退出码 `0`；
  - `TP4056` 充电电流约 `545.5 mA`（`R_PROG=2200Ω`）；
  - `TLC555` 呼吸周期约 `3.05 s`（`R8=10000Ω, C6=220µF`）；
  - `4.2V / 3.7V / 3.3V` 三工况下达林顿基极电流占充电电流均 `< 10%`，单颗 LED 峰值电流均 `<= 20 mA`；
  - `31` 颗器件全部引脚 `100%` 完成网络或 `NC` 映射，`B-` 与 `GND` 隔离通过。

---

## 目录结构

```text
jlc-easyeda-pro-skill/
├── SKILL.md                               # 技能总入口与 S0–S6 全流程工作流
├── README.md                              # 中文说明、目标验收表与复现指南
├── LICENSE                                # Apache-2.0 许可证
├── NOTICE                                 # 开源致谢与第三方来源说明
├── .gitignore
├── scripts/
│   ├── detect-easyeda-cli.sh              # 跨平台只读检测脚本（Bash）
│   ├── detect-easyeda-cli.ps1             # Windows 只读检测脚本（PowerShell）
│   ├── detect-easyeda-cli.cmd             # Windows CMD 包装脚本
│   └── check_dfm_rules.py                 # 嘉立创 PCB/SMT/电气红线离线检查器
├── references/
│   ├── jlcpcb-pcb-specs.md                # 嘉立创 PCB 工艺能力规范
│   ├── jlcpcb-smt-and-bom-specs.md        # 嘉立创 SMT 贴片与元器件选型规范
│   ├── schematic-and-library-specs.md     # 原理图、符号库与 [PKT] 封装命名规范
│   ├── pcb-layout-routing-specs.md        # PCB P0–P7 布局布线工程法则
│   ├── cli-automation-playbook.md         # CLI 实操与防坑手册
│   └── jlcpcb-rules.json                  # 机器可读的工艺规则基准
└── tests/
    ├── run_all.py                         # 一键运行全部 3 个测试案例
    ├── test_case_1_detect_cli.py          # 案例 1：CLI 检测脚本校验
    ├── test_case_2_dfm_check.py           # 案例 2：DFM 与红线正/反例校验
    ├── test_case_3_555_netlist_audit.py   # 案例 3：555 呼吸灯板参数与极性审计
    └── fixtures/
        ├── 555_breathing_led_good.json    # 正例设计数据
        ├── bad_design_cases.json          # 反例设计数据（17 类违规）
        └── 555_breathing_led_spec.json    # 31 器件完整引脚网络与电路参数
```

---

## 开发记录

本仓库按模块保留真实、连续的 Commit 演进记录（涵盖仓库初始化、检测脚本集成、PCB/SMT/原理图/CLI 规范分层编写、离线 DFM 检查器、3 个可复现测试案例以及验收表文档）。可使用以下命令查看完整提交历史：

```bash
git log --oneline --graph
```

---

## 致谢与许可

- 本仓库整体采用 [Apache-2.0](LICENSE) 许可证，详见 [NOTICE](NOTICE)。
- `scripts/detect-easyeda-cli.{sh,ps1,cmd}` 源自 [easyeda/easyeda-cli-skill](https://github.com/easyeda/easyeda-cli-skill)（Apache-2.0）。
- 工程方法论参考了 [zhoushoujianwork/easyeda-agent](https://github.com/zhoushoujianwork/easyeda-agent)（MIT）。
- 工艺参数依据嘉立创官网（`jlc.com` / `jlc-smt.com` / `jlcpcb.com` / `prodocs.lceda.cn`）公开资料整理；实际下单制造前请以官网最新工艺页与 EDA 实时规则为准。

---

## English

A standalone, cross-platform `SKILL.md` skill for AI agents covering **EasyEDA Pro / JLCEDA Pro** built-in CLI automation (no EasyEDA extension required), **JLCPCB PCB capabilities, SMT/BOM/component rules, schematic/library naming conventions, P0–P7 layout/routing guidelines**, an offline **DFM/electrical rule checker** (`scripts/check_dfm_rules.py`), and **3 runnable verification test cases** (`python tests/run_all.py`).

Licensed under [Apache-2.0](LICENSE).
