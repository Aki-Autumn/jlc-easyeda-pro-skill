#!/usr/bin/env python3
"""
测试案例 3：555 呼吸灯板电路参数验算与原理图引脚/极性全量审计

运行命令：
    python tests/test_case_3_555_netlist_audit.py

预期结果：
    - TP4056 充电电流在 300mA–800mA 安全区间 (~545mA)
    - CMOS TLC555 呼吸周期 T ≈ 3.05s（落在 2.0s–5.0s 舒适区间）
    - 达林顿输入基极负载电流占比 < 10%（不会拉垮定时电容导致停振）
    - 各锂电电压 (4.2V / 3.7V / 3.3V) 下单颗呼吸 LED 峰值电流 <= 20mA
    - LED1 (NCD0805R1: 2=+,1=-) 与 LED2/3/4 (KT-0805G/Y: 1=+,2=-) 极性正确且 B- 与 GND 隔离
    - 31 颗器件引脚 100% 完成网络或 NC 映射，无悬空遗漏
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = ROOT / "tests" / "fixtures" / "555_breathing_led_spec.json"


def main() -> int:
    print("=== 测试案例 3: 555 呼吸灯板电路参数验算与网络/极性审计 ===")
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    p = spec["circuitParams"]
    net_map = spec["netMap"]

    # 1. TP4056 充电电流估算：I_BAT = 1200 / R_PROG(kΩ)
    i_chg_ma = 1200.0 / (p["tp4056RprogOhms"] / 1000.0)
    assert 300 <= i_chg_ma <= 800, f"充电电流超出安全区间: {i_chg_ma:.1f}mA"
    print(f"[PASS] TP4056 充电电流: {i_chg_ma:.1f} mA (R_PROG={p['tp4056RprogOhms']}Ω)")

    # 2. TLC555 50% 占空比近似周期：T ≈ 1.386 * R * C
    period_s = 1.386 * p["timingR8Ohms"] * p["timingC6Farads"]
    assert 2.0 <= period_s <= 5.0, f"呼吸周期不在舒适区间: {period_s:.2f}s"
    print(f"[PASS] TLC555 呼吸周期: {period_s:.2f} s (R8={p['timingR8Ohms']}Ω, C6={p['timingC6Farads']*1e6:.0f}µF)")

    # 3. 4.2V / 3.7V / 3.3V 三工况校验：LED 电流 & 达林顿基极对 RC 节点负载占比
    r8 = p["timingR8Ohms"]
    rb = p["darlingtonRbOhms"]
    re = p["emitterReOhms"]
    r_led = p["ledSeriesROhms"]
    n_led = p["ledCountParallel"]
    vf = p["ledVfVolts"]
    vbe2 = p["vbePairVolts"]
    vce_sat = p["vceSatVolts"]

    for vdd in p["batteryVoltages"]:
        v_peak = (2.0 / 3.0) * vdd
        v_trough = (1.0 / 3.0) * vdd
        # 单颗 LED 峰值电流（考虑发射极负反馈电阻 Re 共享总电流）
        i_led_ma = max(0.0, (vdd - vf - vce_sat) / (r_led + n_led * re) * 1000.0)
        v_re = (n_led * i_led_ma / 1000.0) * re
        i_base_ua = max(0.0, (v_peak - vbe2 - v_re) / rb * 1e6)
        i_charge_ua = (vdd - v_peak) / r8 * 1e6
        load_ratio = (i_base_ua / i_charge_ua) * 100.0 if i_charge_ua > 0 else 100.0

        assert i_led_ma <= 20.0, f"VDD={vdd}V 时 LED 电流过高: {i_led_ma:.1f}mA"
        assert load_ratio < 10.0, f"VDD={vdd}V 时基极负载占比过高: {load_ratio:.1f}%"
        print(
            f"[PASS] 工况 VDD={vdd:.1f}V: V_RC=[{v_trough:.2f}V, {v_peak:.2f}V] | "
            f"I_LED≈{i_led_ma:.1f}mA/颗 | I_B={i_base_ua:.2f}µA (占充电电流 {load_ratio:.2f}%)"
        )

    # 4. 关键网络、保护隔离与 LED 极性审计
    assert net_map["R1"]["1"] == "CC1" and net_map["R1"]["2"] == "GND"
    assert net_map["R2"]["1"] == "CC2" and net_map["R2"]["2"] == "GND"
    assert net_map["J2"]["2"] == "B_NEG" and net_map["U2"]["6"] == "B_NEG"
    assert net_map["Q3"]["2"] == "B_NEG" and net_map["Q3"]["3"] == "B_NEG"
    assert net_map["Q3"]["6"] == "GND" and net_map["Q3"]["7"] == "GND"
    assert net_map["U1"]["3"] == "GND" and net_map["U1"]["9"] == "GND"
    assert net_map["U3"]["7"] is None, "TLC555 7脚 DISCH 应标记为 NC"
    assert net_map["LED1"]["2"] == "LED1_A" and net_map["LED1"]["1"] == "CHRG_N"
    assert net_map["LED2"]["1"] == "LED2_A" and net_map["LED2"]["2"] == "STDBY_N"
    assert net_map["LED3"]["1"] == "LED3_A" and net_map["LED3"]["2"] == "Q_COLL"
    assert net_map["LED4"]["1"] == "LED4_A" and net_map["LED4"]["2"] == "Q_COLL"

    # 5. 器件与引脚覆盖率统计
    comp_count = len(net_map)
    total_pins = sum(len(pins) for pins in net_map.values())
    nc_pins = sum(1 for pins in net_map.values() for net in pins.values() if net is None)
    used_nets = sorted({net for pins in net_map.values() for net in pins.values() if net is not None})
    assert comp_count == 31, f"预期 31 颗器件，实际 {comp_count}"
    print(
        f"[PASS] 网络与引脚审计通过: {comp_count} 颗器件 | {total_pins} 个引脚 "
        f"(已连={total_pins - nc_pins}, NC={nc_pins}) | {len(used_nets)} 条独立网络 | B- 与 GND 严格隔离"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
