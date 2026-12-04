#!/usr/bin/env python3
"""Export a compact web-ready scan coverage overlay JSON from `coverage_ledger.parquet`.

Aggregates the 399,422 z=15 cells onto a crisp 0.05 deg (~5 km) grid so `japan_map.html`
can render an interactive toggleable national scan coverage overlay in < 150 KB.
"""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
COV_DIR = REPO_ROOT / "data" / "work" / "coverage"
OUT_PATH = REPO_ROOT / "data" / "output" / "japan_coverage_overlay.json"

STATUS_CODE = {
    "scanned_1m_w5": 1,
    "scanned_1m_cov": 1,
    "todo_lowland_1m": 2,
    "todo_highland_1m": 3,
    "todo_05m_portal": 4,
    "todo_5m_only": 5,
}


def main() -> None:
    tbl = pq.read_table(COV_DIR / "coverage_ledger.parquet", columns=["x15", "y15", "status", "pref"])
    x15 = tbl["x15"].to_numpy()
    y15 = tbl["y15"].to_numpy()
    statuses = tbl["status"].to_pylist()
    prefs = tbl["pref"].to_pylist()

    n = float(1 << 15)
    lon = (x15 + 0.5) / n * 360.0 - 180.0
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1.0 - 2.0 * (y15 + 0.5) / n))))

    step = 0.06  # ~6 km coarse display bin
    bins: dict[tuple[int, int], Counter[int]] = defaultdict(Counter)
    for la, lo, st in zip(lat.tolist(), lon.tolist(), statuses):
        c = STATUS_CODE.get(st)
        if c is None:
            continue
        by = int(math.floor(la / step))
        bx = int(math.floor(lo / step))
        bins[(by, bx)][c] += 1

    # Compact array: [lat_center, lon_center, dominant_code, scanned_pct]
    cells = []
    for (by, bx), cnt in sorted(bins.items()):
        tot = sum(cnt.values())
        if tot < 2:
            continue
        sc = cnt.get(1, 0)
        dom = 1 if sc / tot >= 0.35 else cnt.most_common(1)[0][0]
        cells.append([
            round((by + 0.5) * step, 3),
            round((bx + 0.5) * step, 3),
            int(dom),
            round(sc / tot * 100.0, 1),
        ])

    summary = json.loads((COV_DIR / "coverage_summary.json").read_text(encoding="utf-8"))
    out = {
        "schema": "japan_coverage_overlay_v1",
        "built_at": summary.get("built_at"),
        "step_deg": step,
        "legend": {
            "1": "Scanned 1 m LiDAR",
            "2": "Todo: Lighter Forest 1 m (T0)",
            "3": "Todo: Highland >550 m 1 m (T3)",
            "4": "Todo: 0.5 m Open Portal (T4)",
            "5": "Todo: 5 m DEM Only (T5)",
        },
        "totals": {
            "forest_km2": summary["forest"]["km2"],
            "scanned_km2": round(
                summary["by_status"].get("scanned_1m_w5", {}).get("km2", 0.0)
                + summary["by_status"].get("scanned_1m_cov", {}).get("km2", 0.0),
                1,
            ),
        },
        "cells": cells,
    }
    OUT_PATH.write_text(json.dumps(out, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size / 1e3:.1f} KB, {len(cells)} coarse bins)")


if __name__ == "__main__":
    main()
