#!/usr/bin/env python3
"""一键运行全部 3 个可复现测试案例。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
CASES = [
    "test_case_1_detect_cli.py",
    "test_case_2_dfm_check.py",
    "test_case_3_555_netlist_audit.py",
]


def main() -> int:
    passed = 0
    for name in CASES:
        path = TESTS_DIR / name
        proc = subprocess.run([sys.executable, str(path)], text=True, encoding="utf-8", errors="replace")
        print(proc.stdout or "", end="")
        if proc.returncode == 0:
            passed += 1
        else:
            print(f"[FAIL] {name} 退出码={proc.returncode}")
            if proc.stderr:
                print(proc.stderr)
        print()
    print(f"=== 汇总: {passed}/{len(CASES)} 个测试案例通过 ===")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
