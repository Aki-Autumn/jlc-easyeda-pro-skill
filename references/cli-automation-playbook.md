# 嘉立创EDA专业版 CLI 自动化实操手册

> 融合官方 `easyeda-cli-skill`（v4.1.70+，Source API v4.1.83+，落盘等待 v4.1.106+，画布一致性等待 v4.1.118+）与 **Windows + JLCEDA Pro v4.1.128 实测踩坑结论**。

---

## 1. 环境检测与命令发现（每次会话必做）

1. 运行本技能自带的只读检测脚本定位 `lceda-pro`（国内版）或 `easyeda-pro`（国际版）：
   ```bash
   # macOS / Linux / Windows Git Bash / WSL（推荐）
   bash <skill-dir>/scripts/detect-easyeda-cli.sh --doctor
   ```
   ```powershell
   # Windows 原生 PowerShell
   powershell -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>\scripts\detect-easyeda-cli.ps1" --doctor
   ```
   其中 `<skill-dir>` 为本技能 `SKILL.md` 所在目录。
2. **Windows 沙箱与平台提示**：在受限沙箱环境下，`lceda-pro.exe` 因需访问 `%USERPROFILE%\Documents\LCEDA-Pro` 和本地 IPC 桥接可能报 `exit 1` / `Access denied`，需在有正常用户权限的终端中运行；macOS 需通过检测脚本返回的 `.app` 内绝对路径调用。
3. **PowerShell stdout 捕获坑**：直接 `$x = & lceda-pro --help` 或 `> out.txt` 会得到空输出！必须使用管道 **`| Out-String`** 或 **`| Out-File -Encoding utf8 <file>`**。
4. **避免命令行转义与长度限制**：大段 JS 一律写入临时 `.js` 文件，通过 **`--code-file <path>`** 传入；路径一律用正斜杠 `C:/...`。
5. **渐进式查询文档（禁止裸跑全量 dump）**：
   ```powershell
   & $CLI --help | Out-String
   & $CLI doc api --search <Keyword> | Out-String
   & $CLI doc api --class-name <ClassName> | Out-String
   & $CLI doc api --class-name <ClassName> --method-name <Method> | Out-String
   & $CLI doc format --class-name <TypeName> | Out-String
   ```

---

## 2. 运行模式差异（ONLINE vs HALF_OFFLINE / OFFLINE）

先运行 `doctor`、`mode query`、`session list` 确认状态：

| 项目 | `ONLINE`（在线云端） | `HALF_OFFLINE` / `OFFLINE`（本地 `.eprj3`） |
| --- | --- | --- |
| 切换模式 | 固定不可切换 | 可用 `mode switch --target offline\|half_offline` |
| `sys_FileSystem.getProjectsPaths()` | **抛错**（仅半/全离线可用） | 正常返回允许根目录 |
| `dmt_Project.createProject(...)` | **`teamUuid` 传 `undefined`** 默认落入 Personal 个人空间；传无效 UUID 会静默返回 `undefined` | 创建本地 `.eprj3` 工程 |
| `SCH_SourceDocument.waitForPersistReady` | 返回 `{ notApplicable: true }`（视为成功） | 真正等待落盘到 `.eprj3` |
| 工程文件交付 | 需通过 `ManufactureData` / `FileManager` 导出 | 双向同步直接落地磁盘 |

---

## 3. 实测高频防坑清单（JLCEDA Pro v4.1.128）

1. **防重复 `Board1`**：`createProject` 有时会初始化默认 `Board1`。调用 `dmt_Board.createBoard()` 前**先查 `getAllBoardsInfo()`**，已有则直接复用；若产生重复，记得同时删除多余的游离 `Schematic` 和 `PCB`。
2. **`batchSearchDevices` 返回字段**：真实字段是 `displayTitle`、`uuid`、`symbol.uuid`、`footprint.displayTitle`、`attributes['Supplier Part']`、`attributes['JLCPCB Part Class']`（不是 `supplierId` 或 `mpn`）。
3. **`getByLcscIds` 返回字段**：含 `name`、`uuid`、`libraryUuid`、`symbolUuid`、`footprintUuid`、`footprintName`、`description`；比模糊搜索更稳，适合精确选型后回读。
4. **先查 `LIB_Symbol.getGeometry` / `SCH_SourcePin.getGeometry`**：
   - `pins` 数组每项字段为 `pinId`、`pinNumber`、`pinName`、`x`、`y`、`rotation`、`side`、`length`、`direction`。
   - **不同 LED 型号的 1/2 脚极性可能相反**（实测 `NCD0805R1`: `1=-, 2=+`；`KT-0805G/Y`: `1=A/+, 2=K/-`）。
   - **电解电容极性**若 `getGeometry` 未写 `+`/`-`，可调 `lib_Symbol.getDocumentSource(symUuid, sysLib)` 检查绘制 `+` 号十字线的所在侧（实测 `RVT1A221M0605`：`1` 脚为 `+`）。
   - 调用 `sch_SourcePin.getGeometry` 之前，确认其返回结构是数组本身还是 `{ pins: [...] }`（运行时防御：`Array.isArray(val) ? val : (val.pins || [])`）。
5. **Source API 必须逐项校验内部 `ok`**：
   - 外层 `invoke` 返回 `ok:true` 只代表 JS 执行无未捕获异常。
   - 每个 `sch_Source*` 调用必须检查 `if (!res.ok) throw new Error(...)`。
   - `properties` 中**禁止**包含保留键：`Symbol`、`SymbolName`、`Device`、`DeviceName`、`Devices`、`Footprint`、`FootprintName`、`Footprints`、`Unique ID`。
6. **等待屏障正确选用**：
   - 读网表 / 跑 DRC / 画布查询 → `await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 })`（需原理图编辑器已激活）
   - 磁盘读写 / 切换会话 → `await eda.sch_SourceDocument.waitForPersistReady({ projectId })`
   - 工程树变动（建/删/改名）→ `await eda.dmt_Project.waitForReady(projectUuid, 30000)`
   - 打开文档后 → `await eda.dmt_EditorControl.waitForDocumentReady(tabId, 30000)`
7. **无头 DRC 与导入**：
   - `sch_Drc.check(true, false, true)` 返回详细数组（不要用布尔模式，因为 warning 也会返回 `false`）。
   - `pcb_Document.importChanges(undefined, true)` **必须传 `force=true`** 跳过确认弹窗并等待完成；导入后必回读器件与网表。
8. **PCB 自动布线作业模型**：
   - 禁用同步阻塞的 `PCB_Document.autoRouting()`（固定 900s 上限无法被 `--timeout` 覆盖）。
   - 改用 **`PCB_Document.startAutoRouting({ optimization: EPCB_AutoRoutingOptimization.ULTRA_FAST, existingPrimitiveMode: ..., engineConfig: { layers: [...], classes: [...] } })`**，轮询 `getAutoJobStatus(jobId)` 到终态。
   - 启动前必须先打开并激活目标 PCB 文档，否则报 `DOCUMENT_NOT_ACTIVE`。
9. **文件/图片返回**：通过 `FileReader.readAsDataURL(blob)` 转 base64 落盘到本地目录（切勿在 JSON 里直接返回 `Blob`/`File`）。
10. **会话收尾**：用 `session close --session <id> --destroy` 关闭自己打开的窗口；绝不 `abort` / `close` 用户的 `origin:user` 窗口，绝不随意运行 `stop`。
11. **`sch_SourcePrimitiveText.add` 参数名是 `text`（不是 `content`）**：传 `content` 会静默失败或报错，必须传 `{ projectId, schematicName, pageName, text, x, y }`。
12. **警惕 `sch_SourcePrimitiveComponent.update` 丢失器件绑定**：在 v4.1.128 上仅传 `{ primitiveId, x, y }` 调用 `update` 后，DRC 曾报出 `MISSDEVICE` + `MISSFOOTPRINT`。如需移动已放置器件，优先通过画布 API 移动，或在重绘脚本中删除并重新 `add`。
13. **`SHOWDANDLING` 警告不容忽视**：实测曾成功揪出 `Q1.E (Q2_B)` 与 `Q2.C (Q_COLL)` 的垂直短桩恰好在末端 `y=375` 相触并网的隐蔽短路！**每一条 `SHOWDANDLING` 都必须追查到底**。
14. **ONLINE 模式下 `getByLcscIds` 与 `Board1` 冷启动**：刚 `openProject` 后 `getByLcscIds(cid)` 可能短暂为空，传入 `sysLib` 更稳（且单 ID 返回单个对象而非数组）；云端新建工程后 `getAllBoardsInfo()` 可能尚未同步出默认 `Board1`，建完后务必查重并清理游离图页。
15. **`ULTRA_FAST` 自动布线与缝合孔时序**：
    - `startAutoRouting` 即使 31 颗器件也会跑满迭代（实测 ~120s），轮询超时不要提前铺铜！必须等到 `state === 'completed'`（`progress === 100`）后再继续。
    - **GND 缝合过孔必须在自动布线完成后再补放**（且检查与既有走线的间距），提前盲放容易撞上布线引擎后续提交的走线，引发 `Safe Spacing` 违规。
    - 修复零星 `No Connection` 时，先查 `getRatlines()` 与断开坐标（有时两段同网 `GND` 线只差亚 mil），补短线+过孔后务必重建双面 `GND` 铺铜并重跑 `PCB_Drc.checkDetailed()` 直到 `totalCount === 0`。
