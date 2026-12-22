#!/usr/bin/env python3
"""
测试案例 2：嘉立创 PCB / SMT 工艺与电气红线 DFM 自动校验

运行命令：
    python tests/test_case_2_dfm_check.py

预期结果：
    - 正例 (555_breathing_led_good.json)：退出码 0，errorCount = 0，PASS
    - 反例 (bad_design_cases.json)：退出码 1，精准命中全部 17 项预设违规规则
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "scripts" / "check_dfm_rules.py"
GOOD_FIXTURE = ROOT / "tests" / "fixtures" / "555_breathing_led_good.json"
BAD_FIXTURE = ROOT / "tests" / "fixtures" / "bad_design_cases.json"

EXPECTED_BAD_RULES = {
    "PCB_TRACE_WIDTH",
    "PCB_TRACE_SPACING",
    "PCB_VIA_DRILL",
    "PCB_VIA_PAD",
    "PCB_ANNULAR_RING",
    "PCB_VIA_IN_PAD",
    "PCB_SOLDER_MASK_DAM",
    "PCB_COPPER_TO_EDGE",
    "PCB_SILK_WIDTH",
    "PCB_SILK_HEIGHT",
    "PCB_SILK_ON_PAD",
    "BOM_PSEUDO_LCSC",
    "BOM_UNIT_MISMATCH",
    "ELEC_555_LOW_VOLTAGE",
    "ELEC_TYPEC_CC",
    "ELEC_BNEG_SHORT_GND",
    "ELEC_LED_POLARITY",
}


def run_checker(fixture: Path) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(CHECKER), str(fixture), "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return proc.returncode, json.loads(proc.stdout)


def main() -> int:
    print("=== 测试案例 2: 嘉立创 PCB / SMT / 电气红线 DFM 自动校验 ===")

    rc_good, res_good = run_checker(GOOD_FIXTURE)
    assert rc_good == 0, f"正例应返回 0，实际 {rc_good}: {res_good}"
    assert res_good["passed"] is True and res_good["errorCount"] == 0
    print(
        f"[PASS] 正例通过: {res_good['designName']} | "
        f"errors=0 | BOM 共 {res_good['bomSummary']['total']} 颗 "
        f"(Basic={res_good['bomSummary']['basic']}, Extended={res_good['bomSummary']['extended']})"
    )

    rc_bad, res_bad = run_checker(BAD_FIXTURE)
    assert rc_bad == 1, f"反例应返回 1，实际 {rc_bad}"
    hit_rules = {e["rule"] for e in res_bad["errors"]}
    missed = sorted(EXPECTED_BAD_RULES - hit_rules)
    assert not missed, f"反例漏检以下规则: {missed}"
    print(
        f"[PASS] 反例精准拦截: 命中 {len(hit_rules)}/{len(EXPECTED_BAD_RULES)} 类全部违规项 "
        f"(含 NE555 低压、Type-C CC、B- 短接 GND、C99 伪编号、毫欧单位误标、LED 反接、盘中孔与丝印压焊盘)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
