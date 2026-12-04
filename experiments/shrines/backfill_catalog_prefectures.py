"""Backfill `prefecture` on every catalog `vanished_candidate` from the coverage ledger.

Each site's exact point is reverse-geocoded with GSI (muniCd prefix -> prefecture; ~1 request per site, cached in
WORK_BASE/coverage/cache_site_pref.json). Only if that fails does it fall back to the coverage ledger's per-cell
prefecture, which is assigned per 4 km block and can be wrong right on a prefecture border.
Writes the catalog in place (data/output, which viewer/public/data links to) and mirrors it to viewer/dist/data,
and adds `prefecture_coverage_summary` in the same shape `publish_multitier_todo_atlas.py` writes.
Every site is re-geocoded by default (cached), so a wrong earlier value is corrected.
"""
from __future__ import annotations

from collections import Counter
import json
import math
import shutil
import time
import urllib.request

import numpy as np
import pyarrow.parquet as pq

from workdir import REPO_ROOT, WORK_BASE

CAT = REPO_ROOT / "data" / "output" / "historical_kyuhanzu_catalog.json"
DIST = REPO_ROOT / "viewer" / "dist" / "data" / "historical_kyuhanzu_catalog.json"


def lon2x(lon: float) -> int:
    return int((lon + 180.0) / 360.0 * 2**15)


def lat2y(lat: float) -> int:
    r = math.radians(lat)
    return int((1.0 - math.log(math.tan(r) + 1.0 / math.cos(r)) / math.pi) / 2.0 * 2**15)


ALL_47 = [
    "北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県", "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県",
    "東京都", "神奈川県", "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県", "静岡県", "愛知県", "三重県",
    "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県", "鳥取県", "島根県", "岡山県", "広島県", "山口県", "徳島県",
    "香川県", "愛媛県", "高知県", "福岡県", "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県",
]


def geocode_pref(lat: float, lon: float, cache: dict) -> str:
    key = f"{lat:.5f},{lon:.5f}"
    if key not in cache:
        url = f"https://mreversegeocoder.gsi.go.jp/reverse-geocoder/LonLatToAddress?lat={lat:.6f}&lon={lon:.6f}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "palimpsest-coverage-ledger/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                muni = str(json.loads(r.read().decode("utf-8")).get("results", {}).get("muniCd", "")).strip()
            code = int(muni.zfill(5)[:2]) if muni.isdigit() else 0
            cache[key] = ALL_47[code - 1] if 1 <= code <= 47 else ""
        except Exception:
            return ""
        time.sleep(0.15)
    return cache[key]


def main(refresh: bool = True) -> None:
    t = pq.read_table(WORK_BASE / "coverage" / "coverage_ledger.parquet", columns=["x15", "y15", "pref"]).to_pydict()
    cell_pref = {(x, y): p for x, y, p in zip(t["x15"], t["y15"], t["pref"]) if p}
    xs = np.array(t["x15"])
    ys = np.array(t["y15"])
    prefs = np.array(t["pref"], dtype=object)

    site_cache_p = WORK_BASE / "coverage" / "cache_site_pref.json"
    site_cache = json.loads(site_cache_p.read_text()) if site_cache_p.exists() else {}
    geocoded = 0

    raw = CAT.read_text()
    cat = json.loads(raw)
    filled = kept = fallback = unresolved = 0
    for v in cat["vanished_candidates"]:
        if v.get("prefecture") and not refresh:
            kept += 1
            continue
        p = geocode_pref(float(v["lat"]), float(v["lon"]), site_cache)
        if p:
            v["prefecture"], filled, geocoded = p, filled + 1, geocoded + 1
            continue
        cx, cy = lon2x(float(v["lon"])), lat2y(float(v["lat"]))
        p = cell_pref.get((cx, cy))
        if not p:
            d = (xs - cx) ** 2 + (ys - cy) ** 2
            i = int(np.argmin(d))
            if d[i] <= 9 and prefs[i]:
                p, fallback = prefs[i], fallback + 1
        if p:
            v["prefecture"] = p
            filled += 1
        else:
            unresolved += 1

    site_cache_p.write_text(json.dumps(site_cache, ensure_ascii=False))
    counts = Counter(v["prefecture"] for v in cat["vanished_candidates"] if v.get("prefecture"))
    cat["prefecture_coverage_summary"] = {
        "covered_prefectures_count": len(counts),
        "total_prefectures": 47,
        "counts_by_prefecture": dict(counts.most_common()),
    }
    out = json.dumps(cat, ensure_ascii=False, indent=2, allow_nan=False) + ("\n" if raw.endswith("\n") else "")
    CAT.write_text(out)
    if DIST.parent.exists():
        shutil.copy2(CAT, DIST)
    print(
        f"[backfill] filled={filled} (exact geocode={geocoded}, ledger nearest-cell fallback={fallback}) kept={kept} unresolved={unresolved} | "
        f"{len(counts)}/47 prefectures: {dict(counts.most_common())}"
    )


if __name__ == "__main__":
    main()
