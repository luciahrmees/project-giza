# SPDX-License-Identifier: Apache-2.0
"""Headline numbers that the published Python commands do not print.

Usage, from the repository root: python3 experiments/reproduction-audit/probes.py NAME
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "sprint"), str(ROOT / "experiments/return-traffic"),
                str(ROOT / "experiments/vibration-stick-slip")]


def sprint():
    """The reference synthesis of sprint/report.py, which writes a private page."""
    from schedule import estimate
    return {f"years_{m}": estimate([8, m, math.sqrt(101), .20, 300000, 10, 2],
                                   8, "base", True, "phased", False)["years"]
            for m in (8, 15)}


def phase():
    """Mean return time for every whole-minute turnaround, 15 min and 200 m bays."""
    from return_traffic import simulate
    means = [simulate(73.3, 15, "shared", 200, turnaround_min=float(m)).mean_return_min
             for m in range(15)]
    return {"low": min(means), "high": max(means), "high_at_min": means.index(max(means)),
            "high_even_minutes": max(means[::2])}


def vibration():
    """Cases named in the report that the script does not print."""
    from vibration_stick_slip import row
    return {"v0_25": row({"v0": .025})["eta"], "v0_50": row({"v0": .05})["eta"],
            "grade_20_speed": row({"grade": .20})["v"], "mu_011_speed": row({"mu": .11})["v"]}


if __name__ == "__main__":
    print(json.dumps(globals()[sys.argv[1]](), indent=1))
