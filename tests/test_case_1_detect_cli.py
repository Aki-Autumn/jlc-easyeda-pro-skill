#!/usr/bin/env python3
"""
测试案例 1：跨平台嘉立创EDA专业版 CLI 检测脚本结构与运行校验

运行命令：
    python tests/test_case_1_detect_cli.py

预期结果：
    - 脚本能够成功执行并返回合法 JSON
    - 包含必需字段：ok, skill, os, arch, distribution, edition, product, executable, onPath, warnings
    - 若本机已安装客户端，输出其发行版/目录/构建号；若未安装，验证脚本按规范返回 ok=false 而非崩溃
"""

from __future__ import annotations

import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_KEYS = {
    "ok",
    "skill",
    "os",
    "arch",
    "distribution",
    "edition",
    "product",
    "executable",
    "onPath",
    "warnings",
}


def run_detector() -> dict:
    if platform.system() == "Windows" and shutil.which("powershell"):
        script = ROOT / "scripts" / "detect-easyeda-cli.ps1"
        cmd = [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(script),
            "-NoProbe",
        ]
    else:
        script = ROOT / "scripts" / "detect-easyeda-cli.sh"
        cmd = ["bash", str(script), "--no-probe"]

    assert script.exists(), f"缺少检测脚本: {script}"
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert proc.stdout.strip(), f"检测脚本无输出, stderr={proc.stderr}"
    data = json.loads(proc.stdout)
    assert isinstance(data, dict), "输出必须是 JSON 对象"
    return data


def main() -> int:
    print("=== 测试案例 1: EasyEDA Pro CLI 跨平台检测脚本校验 ===")
    data = run_detector()
    missing = sorted(REQUIRED_KEYS - set(data.keys()))
    assert not missing, f"JSON 缺少必需字段: {missing}"
    assert data["skill"] == "easyeda-cli", f"意外的 skill 字段: {data['skill']}"

    if data["ok"]:
        print(
            f"[PASS] 已检测到客户端: {data['product']} ({data['distribution']}) | "
            f"路径={data['executable']} | buildId={data.get('buildId', '')} | onPath={data['onPath']}"
        )
    else:
        print(
            "[PASS] 本机未检测到客户端，检测脚本已按规范安全返回 ok=false（结构校验通过）"
        )
    print(f"       JSON 字段完整度: {len(REQUIRED_KEYS)}/{len(REQUIRED_KEYS)} 项齐全")
    return 0


if __name__ == "__main__":
    sys.exit(main())
