#!/usr/bin/env python3
"""
嘉立创 PCB / SMT / 电气红线离线检查器（零第三方依赖）

依据 references/jlcpcb-rules.json 中的工艺规则基准，对设计参数 JSON 执行自动校验：
1. PCB 物理工艺：层数、线宽、线距、过孔钻孔/焊盘/焊环、阻焊桥、铜到板边、丝印、盘中孔
2. SMT / BOM 选型：禁用 C99xxxxxxx 伪编号、统计 Basic/Extended、电阻 SI 单位大小写警告
3. 典型电路电气红线：1S 锂电误用 NE555、Type-C CC 缺 5.1kΩ 下拉、DW01A/FS8205A B- 与 GND 短接、LED 极性反转

用法：
    python scripts/check_dfm_rules.py <design.json> [--rules references/jlcpcb-rules.json] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def check_design(design: dict[str, Any], rules: dict[str, Any]) -> dict[str, Any]:
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    def err(rule: str, msg: str) -> None:
        errors.append({"rule": rule, "message": msg})

    def warn(rule: str, msg: str) -> None:
        warnings.append({"rule": rule, "message": msg})

    pcb_min = rules["pcbManufacturingMin"]
    smt_rules = rules["smtAssembly"]
    layers = int(design.get("layers", 2))
    copper_oz = float(design.get("copperOz", 1))
    oil_color = str(design.get("solderMaskColor", "green")).lower()

    # 1. PCB 线宽与线距校验
    pcb = design.get("pcb", {})
    if copper_oz >= 2:
        min_tw = pcb_min["traceWidthMm"]["copper_2oz"]
        min_ts = pcb_min["traceSpacingMm"]["copper_2oz"]
    elif layers >= 4:
        min_tw = pcb_min["traceWidthMm"]["multilayer_1oz"]
        min_ts = pcb_min["traceSpacingMm"]["multilayer_1oz"]
    else:
        min_tw = pcb_min["traceWidthMm"]["doubleLayer_1oz"]
        min_ts = pcb_min["traceSpacingMm"]["doubleLayer_1oz"]

    rec_tw = pcb_min["traceWidthMm"]["doubleLayer_1oz_recommendedMin"]

    trace_w = pcb.get("minTraceWidthMm")
    if trace_w is not None:
        if trace_w < min_tw:
            err("PCB_TRACE_WIDTH", f"最小线宽 {trace_w}mm 低于嘉立创 {layers}层/{copper_oz}oz 工艺极限 {min_tw}mm")
        elif trace_w < rec_tw and layers <= 2:
            warn("PCB_TRACE_WIDTH_REC", f"最小线宽 {trace_w}mm 接近极限，推荐 ≥{rec_tw}mm")

    trace_s = pcb.get("minTraceSpacingMm")
    if trace_s is not None and trace_s < min_ts:
        err("PCB_TRACE_SPACING", f"最小线距 {trace_s}mm 低于嘉立创 {layers}层/{copper_oz}oz 工艺极限 {min_ts}mm")

    # 2. 过孔、焊环与盘中孔校验
    via = pcb_min["via"]
    via_drill = pcb.get("minViaDrillMm")
    via_pad = pcb.get("minViaPadMm")
    min_drill = via["minDrillMm_2plusLayer"] if layers >= 2 else via["minDrillMm_1Layer"]
    if via_drill is not None and via_drill < min_drill:
        err("PCB_VIA_DRILL", f"过孔钻孔 {via_drill}mm 小于工艺极限 {min_drill}mm")
    if via_pad is not None and via_pad < via["minPadMm"]:
        err("PCB_VIA_PAD", f"过孔外径 {via_pad}mm 小于工艺极限 {via['minPadMm']}mm")
    if via_drill is not None and via_pad is not None:
        ring = (via_pad - via_drill) / 2.0
        if ring < via["minAnnularRingMm"]:
            err("PCB_ANNULAR_RING", f"过孔单边焊环 {ring:.3f}mm 小于极限 {via['minAnnularRingMm']}mm")

    if pcb.get("unpluggedViaInNormalSmdPad", False) and layers < via["freeViaInPadMinLayers"]:
        err(
            "PCB_VIA_IN_PAD",
            f"{layers} 层板常规 SMD 焊盘存在未塞孔盘中孔（容易漏锡空焊；嘉立创仅 6 层及以上免费树脂塞孔盘中孔）",
        )

    # 3. 阻焊桥与板边间距校验
    dam_map = pcb_min["solderMaskDamMm"]
    if copper_oz >= 2:
        min_dam = dam_map["copper_2oz"]
    elif oil_color in ("black", "white"):
        min_dam = dam_map["blackOrWhite_1oz"]
    else:
        min_dam = dam_map["green_1oz"]

    dam = pcb.get("minSolderMaskDamMm")
    if dam is not None and dam < min_dam:
        err("PCB_SOLDER_MASK_DAM", f"{oil_color} 油墨 {copper_oz}oz 下阻焊桥 {dam}mm 小于要求 {min_dam}mm")

    edge_cfg = pcb_min["edgeClearanceMm"]
    edge_mode = str(pcb.get("edgeMode", "cnc")).lower()
    edge_floor = edge_cfg["vcutCopper"] if edge_mode == "vcut" else edge_cfg["cncRoutedCopperFloor"]
    copper_to_edge = pcb.get("copperToEdgeMm")
    if copper_to_edge is not None and copper_to_edge < edge_floor:
        err("PCB_COPPER_TO_EDGE", f"铜到板边 {copper_to_edge}mm 小于 {edge_mode} 要求 {edge_floor}mm")

    # 4. 丝印校验
    silk_cfg = pcb_min["silkscreen"]
    silk_w = pcb.get("silkLineWidthMm")
    silk_h = pcb.get("silkTextHeightMm")
    silk_pad = pcb.get("padToSilkMm")
    if silk_w is not None and silk_w < silk_cfg["minLineWidthMm"]:
        err("PCB_SILK_WIDTH", f"丝印线宽 {silk_w}mm 小于最小要求 {silk_cfg['minLineWidthMm']}mm")
    if silk_h is not None and silk_h < silk_cfg["minTextHeightFloorMm"]:
        err("PCB_SILK_HEIGHT", f"丝印字高 {silk_h}mm 小于最小可读高度 {silk_cfg['minTextHeightFloorMm']}mm")
    if silk_pad is not None and silk_pad < silk_cfg["padToSilkMinMm"]:
        err("PCB_SILK_ON_PAD", f"丝印距焊盘 {silk_pad}mm 小于最小安全距离 {silk_cfg['padToSilkMinMm']}mm（严禁压焊盘）")

    # 5. SMT & BOM 选型校验
    bom = design.get("bom", [])
    bad_prefix = smt_rules["rejectPseudoLcscPrefix"]
    basic_count = 0
    extended_count = 0
    for item in bom:
        ref = item.get("designator", "?")
        lcsc = str(item.get("lcsc", "")).strip()
        part_class = str(item.get("partClass", "")).lower()
        if lcsc.startswith(bad_prefix):
            err("BOM_PSEUDO_LCSC", f"{ref} 使用了社区伪编号 {lcsc}，无法直接用于嘉立创 SMT 下单")
        if "basic" in part_class:
            basic_count += 1
        elif "extended" in part_class:
            extended_count += 1
        # 检查电阻 SI 单位混淆提示（如值字段存在无单位歧义或 mΩ）
        val = str(item.get("value", ""))
        if ref.startswith("R") and "mΩ" in val and float(item.get("ohms", -1)) >= 1:
            err("BOM_UNIT_MISMATCH", f"{ref} 标注为 {val}（毫欧）但换算阻值 {item.get('ohms')}Ω >= 1Ω")

    # 6. 典型电路电气红线校验
    power = design.get("power", {})
    if power.get("type") == "1S_LiIon":
        v_min = float(power.get("vMin", 3.0))
        if v_min < 4.5:
            for item in bom:
                mpn = str(item.get("mpn", "")).upper()
                if any(bad in mpn for bad in ("NE555", "SA555")) and "TLC" not in mpn and "LMC" not in mpn:
                    err(
                        "ELEC_555_LOW_VOLTAGE",
                        f"{item.get('designator')} 选用 {mpn}（双极性最低 4.5V），无法在 1S 锂电 {v_min}V 下可靠工作；请改用 CMOS TLC555/LMC555",
                    )

    usb = design.get("usbTypeC")
    if usb and usb.get("present"):
        cc1 = usb.get("cc1PullDownKOhm")
        cc2 = usb.get("cc2PullDownKOhm")
        if cc1 != 5.1 or cc2 != 5.1:
            err("ELEC_TYPEC_CC", f"Type-C CC1={cc1}kΩ / CC2={cc2}kΩ，必须各接一颗独立 5.1kΩ 下拉到 GND")

    prot = design.get("batteryProtection")
    if prot and prot.get("present"):
        if prot.get("bNegShortedToGnd", False):
            err("ELEC_BNEG_SHORT_GND", "DW01A+FS8205A 锂电保护回路中 B- 与系统 GND 被短接，保护功能将完全失效")

    # 7. LED 极性校验
    expected_led_polarity = {
        "NCD0805R1": {"anodePin": "2", "cathodePin": "1"},
        "KT-0805G": {"anodePin": "1", "cathodePin": "2"},
        "KT-0805Y": {"anodePin": "1", "cathodePin": "2"},
        "KT-0805W": {"anodePin": "1", "cathodePin": "2"},
    }
    for item in bom:
        mpn = str(item.get("mpn", ""))
        if mpn in expected_led_polarity and "anodePin" in item and "cathodePin" in item:
            exp = expected_led_polarity[mpn]
            if str(item["anodePin"]) != exp["anodePin"] or str(item["cathodePin"]) != exp["cathodePin"]:
                err(
                    "ELEC_LED_POLARITY",
                    f"{item.get('designator')} ({mpn}) 极性脚位错误：当前 A={item['anodePin']}/K={item['cathodePin']}，应为 A={exp['anodePin']}/K={exp['cathodePin']}",
                )

    return {
        "designName": design.get("name", "unnamed"),
        "passed": len(errors) == 0,
        "errorCount": len(errors),
        "warningCount": len(warnings),
        "bomSummary": {"total": len(bom), "basic": basic_count, "extended": extended_count},
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="嘉立创 PCB/SMT/电气红线离线检查器")
    parser.add_argument("design", type=Path, help="待检设计 JSON 路径")
    parser.add_argument(
        "--rules",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "references" / "jlcpcb-rules.json",
        help="嘉立创规则基准 JSON 路径",
    )
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式结果")
    args = parser.parse_args()

    result = check_design(load_json(args.design), load_json(args.rules))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(
            f"[{status}] {result['designName']} | errors={result['errorCount']} "
            f"warnings={result['warningCount']} | BOM={result['bomSummary']}"
        )
        for e in result["errors"]:
            print(f"  ERROR [{e['rule']}] {e['message']}")
        for w in result["warnings"]:
            print(f"  WARN  [{w['rule']}] {w['message']}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
