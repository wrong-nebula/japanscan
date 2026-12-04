"""Build the national coverage ledger: one row per land `z=15` cell (~1 km²) in Japan.

The ledger is the definition of "have we scanned all of Japan": every cell gets terrain metrics and a status.

Inputs (all fetched politely from GSI tile servers, checkpointed under WORK_BASE/coverage/):
  - forest / land / sea : GSI Global Map percent-tree-cover `gmld_ptc2` @ z7 (1 pixel == 1 z15 cell)
  - elevation & relief  : GSI 10 m DEM `dem_png` @ z12 (32x32 px per cell, ~30 m/px)
  - 1 m / 5 m coverage  : `dem1a_png` / `dem5a_png` @ z11 (16x16 px per cell)
  - prefecture          : GSI reverse geocoder (muniCd prefix) per z12 tile, refined per z13 block on borders
  - pre-war map sheets  : `kjmap_index.json` sheet bboxes (z>=16 sheets = Wave-5 Stage-1 scope)
  - 0.5 m open LiDAR    : `lidar_submeter_05m.SUBMETER_05M_SOURCES` bboxes (approximate portal extent)
  - verified finds      : `data/output/historical_kyuhanzu_catalog.json`

Status logic (Wave-5 Stage-2 is reconstructed from its own gates: dem1a cov >= 0.70 and median elev 8..550 m;
its manifest was lost with the old temp work folder, so `scanned_1m_w5` is a reconstruction):
  excluded_nonforest | excluded_lowland | scanned_1m_w5 | todo_lowland_1m | todo_highland_1m | todo_05m_portal |
  todo_5m_only   (forest = gmld class >= --forest-min; Wave-5 itself only kept the densest class, see calib)

Usage:  python3 build_coverage_ledger.py [--forest-min N] [--workers 6]
Outputs: WORK_BASE/coverage/coverage_ledger.parquet, coverage_summary.json, coverage_overview.png
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import io
import json
import math
from pathlib import Path
import random
import sys
import threading
import time
import urllib.error
import urllib.request

import numpy as np
from PIL import Image

from workdir import REPO_ROOT, WORK_BASE

SHRINES = Path(__file__).resolve().parent
OUT = WORK_BASE / "coverage"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "palimpsest-coverage-ledger/1.0 (research; low-rate)"}
GSI = "https://cyberjapandata.gsi.go.jp/xyz"

ALL_47 = [
    "北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県",
    "茨城県", "栃木県", "群馬県", "埼玉県", "千葉県", "東京都", "神奈川県",
    "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県", "静岡県", "愛知県",
    "三重県", "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県",
    "鳥取県", "島根県", "岡山県", "広島県", "山口県",
    "徳島県", "香川県", "愛媛県", "高知県",
    "福岡県", "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県",
]
# gmld_ptc2 palette -> ordinal tree-cover class (calibrated against known city / paddy / forest / sea points)
PTC_CLASS = {
    (255, 255, 255): 0,  # no tree cover (cities, paddies, basins)
    (211, 255, 190): 1,
    (76, 230, 0): 2,
    (56, 168, 0): 3,
    (38, 115, 0): 4,  # densest (Shirakami, Yakushima)
}
PTC_SEA = (90, 220, 220)
BBOX = (20.0, 45.8, 122.5, 154.0)  # lat0, lat1, lon0, lon1 (incl. Ogasawara / Minamitorishima)

_lock = threading.Lock()
_last_req = [0.0]
MIN_INTERVAL = 1.0 / 12.0  # global cap ~12 req/s across threads


def _get(url: str, retries: int = 4) -> bytes | None:
    for attempt in range(retries):
        with _lock:
            wait = _last_req[0] + MIN_INTERVAL - time.time()
            if wait > 0:
                time.sleep(wait)
            _last_req[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503, 504):
                time.sleep((2**attempt) + random.random())
                continue
            return None
        except Exception:
            time.sleep((2**attempt) + random.random())
    return None


def lon2x(lon: float, z: int) -> float:
    return (lon + 180.0) / 360.0 * (2**z)


def lat2y(lat: float, z: int) -> float:
    r = math.radians(lat)
    return (1.0 - math.log(math.tan(r) + 1.0 / math.cos(r)) / math.pi) / 2.0 * (2**z)


def x2lon(x: np.ndarray, z: int) -> np.ndarray:
    return x / (2**z) * 360.0 - 180.0


def y2lat(y: np.ndarray, z: int) -> np.ndarray:
    n = np.pi - 2.0 * np.pi * y / (2**z)
    return np.degrees(np.arctan(np.sinh(n)))


def decode_gsi_dem(png: bytes, scale: float = 0.01) -> np.ndarray:
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGB"), dtype=np.int64)
    v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(v < 2**23, v, v - 2**24).astype(np.float64) * scale
    h[v == 2**23] = np.nan
    return h


class JsonlCache:
    def __init__(self, path: Path):
        self.path = path
        self.data: dict[str, object] = {}
        if path.exists():
            for line in path.read_text().splitlines():
                if line.strip():
                    rec = json.loads(line)
                    self.data[rec["k"]] = rec["v"]
        self._fh = path.open("a")
        self._lk = threading.Lock()

    def put(self, k: str, v: object) -> None:
        with self._lk:
            self.data[k] = v
            self._fh.write(json.dumps({"k": k, "v": v}, ensure_ascii=False) + "\n")
            self._fh.flush()


def run_pool(keys: list, fn, cache: JsonlCache, label: str, workers: int) -> None:
    todo = [k for k in keys if str(k) not in cache.data]
    print(f"[{label}] {len(keys) - len(todo):,} cached, {len(todo):,} to fetch", flush=True)
    t0 = time.time()
    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn, k): k for k in todo}
        for f in as_completed(futs):
            cache.put(str(futs[f]), f.result())
            done += 1
            if done % 500 == 0 or done == len(todo):
                rate = done / max(1e-6, time.time() - t0)
                print(f"[{label}] {done:,}/{len(todo):,} ({rate:.1f}/s)", flush=True)


# ---------------------------------------------------------------- stage 1: land + forest (z7 == z15 cells)
def stage_forest(workers: int) -> dict[tuple[int, int], int]:
    lat0, lat1, lon0, lon1 = BBOX
    xs = range(int(lon2x(lon0, 7)), int(lon2x(lon1, 7)) + 1)
    ys = range(int(lat2y(lat1, 7)), int(lat2y(lat0, 7)) + 1)
    keys = [f"{x}/{y}" for x in xs for y in ys]
    cache = JsonlCache(OUT / "cache_gmld_z7.jsonl")

    def fetch(k: str):
        x, y = map(int, k.split("/"))
        b = _get(f"{GSI}/gmld_ptc2/7/{x}/{y}.png")
        if b is None:
            return None
        a = np.asarray(Image.open(io.BytesIO(b)).convert("RGBA")).astype(np.int32)
        rgb = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        sea = PTC_SEA[0] * 65536 + PTC_SEA[1] * 256 + PTC_SEA[2]
        cls = np.full((256, 256), -1, np.int32)
        for col, c in PTC_CLASS.items():
            cls[rgb == col[0] * 65536 + col[1] * 256 + col[2]] = c
        keep = (a[..., 3] >= 128) & (rgb != sea)
        jj, ii = np.nonzero(keep)
        # drop obvious non-Japan land inside the bbox (Korea, Jeju, Primorye, China coast) before any DEM fetch
        clat = y2lat(y * 256 + jj + 0.5, 15)
        clon = x2lon(x * 256 + ii + 0.5, 15)
        foreign = ((clon < 130.0) & (clat > 34.75)) | ((clon < 127.5) & (clat > 33.0)) | \
                  ((clon < 139.6) & (clat > 42.3)) | (clon < 122.9)
        return [[int(i), int(j), int(cls[j, i])] for i, j, f in zip(ii, jj, foreign) if not f]

    run_pool(keys, fetch, cache, "gmld z7", workers)
    land: dict[tuple[int, int], int] = {}
    for k, cells in cache.data.items():
        if not cells:
            continue
        x, y = map(int, k.split("/"))
        for i, j, c in cells:
            land[(x * 256 + i, y * 256 + j)] = c
    print(f"[forest] land cells (incl. non-Japan): {len(land):,}", flush=True)
    return land


# ---------------------------------------------------------------- stage 2: 10 m DEM per cell (z12 tiles)
def stage_dem10(cells: dict, workers: int) -> dict[tuple[int, int], list]:
    tiles = sorted({(x >> 3, y >> 3) for x, y in cells})
    cache = JsonlCache(OUT / "cache_dem10_z12.jsonl")

    def fetch(k: str):
        tx, ty = map(int, k.split("/"))
        b = _get(f"{GSI}/dem_png/12/{tx}/{ty}.png")
        if b is None:
            return None
        h = decode_gsi_dem(b)
        out = []
        for bj in range(8):
            for bi in range(8):
                blk = h[bj * 32 : (bj + 1) * 32, bi * 32 : (bi + 1) * 32]
                fin = blk[np.isfinite(blk)]
                if fin.size < 0.05 * blk.size:
                    continue
                p15, p50, p85 = np.percentile(fin, [15, 50, 85])
                out.append([bi, bj, round(fin.size / blk.size, 3), round(float(p50), 1), round(float(p85 - p15), 1),
                            round(float(fin.max() - fin.min()), 1)])
        return out

    run_pool([f"{a}/{b}" for a, b in tiles], fetch, cache, "dem10 z12", workers)
    res: dict[tuple[int, int], list] = {}
    for k, rows in cache.data.items():
        if not rows:
            continue
        tx, ty = map(int, k.split("/"))
        for bi, bj, vf, med, rel, rng in rows:
            res[(tx * 8 + bi, ty * 8 + bj)] = [vf, med, rel, rng]
    return res


# ---------------------------------------------------------------- stage 3: 1 m / 5 m coverage (z11 tiles)
def stage_cov(cells, layer: str, workers: int) -> dict[tuple[int, int], float]:
    tiles = sorted({(x >> 4, y >> 4) for x, y in cells})
    cache = JsonlCache(OUT / f"cache_{layer}_z11.jsonl")

    def fetch(k: str):
        tx, ty = map(int, k.split("/"))
        b = _get(f"{GSI}/{layer}/11/{tx}/{ty}.png")
        if b is None:
            return []
        fin = np.isfinite(decode_gsi_dem(b))
        out = []
        for bj in range(16):
            for bi in range(16):
                f = float(fin[bj * 16 : (bj + 1) * 16, bi * 16 : (bi + 1) * 16].mean())
                if f > 0:
                    out.append([bi, bj, round(f, 3)])
        return out

    run_pool([f"{a}/{b}" for a, b in tiles], fetch, cache, f"{layer} z11", workers)
    res: dict[tuple[int, int], float] = {}
    for k, rows in cache.data.items():
        tx, ty = map(int, k.split("/"))
        for bi, bj, f in rows or []:
            res[(tx * 16 + bi, ty * 16 + bj)] = f
    return res


# ---------------------------------------------------------------- stage 4: prefecture
def _geocode(lat: float, lon: float) -> int | None:
    b = _get(f"https://mreversegeocoder.gsi.go.jp/reverse-geocoder/LonLatToAddress?lat={lat:.5f}&lon={lon:.5f}")
    if not b:
        return None
    try:
        muni = str(json.loads(b.decode("utf-8")).get("results", {}).get("muniCd", "")).strip()
    except Exception:
        return None
    if not muni.isdigit():
        return None
    code = int(muni.zfill(5)[:2])
    return code if 1 <= code <= 47 else None


def _cell_center(x: int, y: int) -> tuple[float, float]:
    return float(y2lat(np.array(y + 0.5), 15)), float(x2lon(np.array(x + 0.5), 15))


def _pick_cells(cells_in_block: list[tuple[int, int]], n: int = 3) -> list[tuple[int, int]]:
    cx = sum(c[0] for c in cells_in_block) / len(cells_in_block)
    cy = sum(c[1] for c in cells_in_block) / len(cells_in_block)
    return sorted(cells_in_block, key=lambda c: (c[0] - cx) ** 2 + (c[1] - cy) ** 2)[:n]


def stage_pref(japan_cells: list[tuple[int, int]], workers: int) -> dict[tuple[int, int], int]:
    by12: dict[tuple[int, int], list] = {}
    for x, y in japan_cells:
        by12.setdefault((x >> 3, y >> 3), []).append((x, y))
    cache12 = JsonlCache(OUT / "cache_pref_z12.jsonl")

    def fetch12(k: str):
        tx, ty = map(int, k.split("/"))
        for c in _pick_cells(by12[(tx, ty)]):
            p = _geocode(*_cell_center(*c))
            if p:
                return p
        return None

    run_pool([f"{a}/{b}" for a, b in by12], fetch12, cache12, "pref z12", max(1, min(3, workers)))
    t12 = {tuple(map(int, k.split("/"))): v for k, v in cache12.data.items()}

    # border refinement: z12 tiles whose 8-neighbourhood holds another prefecture -> geocode each z13 block
    border = []
    for (tx, ty), p in t12.items():
        nb = {t12.get((tx + dx, ty + dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - {None}
        if p is None or len(nb) > 1:
            border.append((tx, ty))
    by13: dict[tuple[int, int], list] = {}
    for tx, ty in border:
        for c in by12[(tx, ty)]:
            by13.setdefault((c[0] >> 2, c[1] >> 2), []).append(c)
    cache13 = JsonlCache(OUT / "cache_pref_z13.jsonl")

    def fetch13(k: str):
        bx, by = map(int, k.split("/"))
        for c in _pick_cells(by13[(bx, by)], 2):
            p = _geocode(*_cell_center(*c))
            if p:
                return p
        return None

    run_pool([f"{a}/{b}" for a, b in by13], fetch13, cache13, "pref z13 border", max(1, min(3, workers)))
    t13 = {tuple(map(int, k.split("/"))): v for k, v in cache13.data.items()}

    out: dict[tuple[int, int], int] = {}
    for x, y in japan_cells:
        p = t13.get((x >> 2, y >> 2)) or t12.get((x >> 3, y >> 3))
        if p:
            out[(x, y)] = p
    # fill remaining (e.g. tiny islets) from nearest assigned z12 tile
    missing = [c for c in japan_cells if c not in out]
    if missing:
        assigned = np.array([[k[0], k[1], v] for k, v in t12.items() if v], dtype=np.int64)
        for x, y in missing:
            d = (assigned[:, 0] - (x >> 3)) ** 2 + (assigned[:, 1] - (y >> 3)) ** 2
            out[(x, y)] = int(assigned[int(np.argmin(d)), 2])
    return out


# ---------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--forest-min", type=int, default=2,
                    help="min gmld_ptc2 class counted as forest for what is left to scan (2 -> ~259k km², matches Japan's ~250k km²)")
    ap.add_argument("--w5-forest-min", type=int, default=None,
                    help="forest class Wave-5 used; default: calibrated to its recorded 60,048 cells")
    ap.add_argument("--steep-m", type=float, default=150.0, help="cell relief (p85-p15, m) treated as steep")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    land = stage_forest(args.workers)
    dem = stage_dem10(land, args.workers)
    japan = sorted(c for c in land if c in dem and dem[c][0] >= 0.2)
    print(f"[japan] land cells with GSI DEM: {len(japan):,}", flush=True)
    cov1 = stage_cov(japan, "dem1a_png", args.workers)
    cov5 = stage_cov(japan, "dem5a_png", args.workers)
    pref = stage_pref(japan, args.workers)

    xs = np.array([c[0] for c in japan], dtype=np.int64)
    ys = np.array([c[1] for c in japan], dtype=np.int64)
    lat = y2lat(ys + 0.5, 15)
    lon = x2lon(xs + 0.5, 15)
    forest_cls = np.array([land[c] for c in japan], dtype=np.int8)
    valid = np.array([dem[c][0] for c in japan])
    elev = np.array([dem[c][1] for c in japan])
    relief = np.array([dem[c][2] for c in japan])
    rng = np.array([dem[c][3] for c in japan])
    c1 = np.array([cov1.get(c, 0.0) for c in japan])
    c5 = np.array([cov5.get(c, 0.0) for c in japan])
    pcode = np.array([pref.get(c, 0) for c in japan], dtype=np.int8)
    area_km2 = (40075.016686 / 2**15) ** 2 * np.cos(np.radians(lat)) ** 2

    # pre-war map sheets (z>=16 = Wave-5 Stage-1 scope) and any epoch
    kj = json.loads((SHRINES / "kjmap_index.json").read_text())
    map16 = np.zeros(len(japan), bool)
    map_any = np.zeros(len(japan), bool)
    for entries in kj.values():
        for e in entries:
            for _nm, la0, la1, lo0, lo1 in e["sheets"]:
                m = (lat >= la0) & (lat <= la1) & (lon >= lo0) & (lon <= lo1)
                map_any |= m
                if int(e.get("z", 0)) >= 16:
                    map16 |= m

    sys.path.insert(0, str(SHRINES))
    from lidar_submeter_05m import SUBMETER_05M_SOURCES

    in05 = np.zeros(len(japan), bool)
    src05 = np.array([""] * len(japan), dtype=object)
    for la0, la1, lo0, lo1, sid, _enc, _tmpl in SUBMETER_05M_SOURCES:
        m = (lat >= la0) & (lat <= la1) & (lon >= lo0) & (lon <= lo1)
        in05 |= m
        src05[m & (src05 == "")] = sid

    # verified finds per cell
    finds = np.zeros(len(japan), np.int16)
    idx = {c: i for i, c in enumerate(japan)}
    cat = json.loads((REPO_ROOT / "data/output/historical_kyuhanzu_catalog.json").read_text())
    for v in cat.get("vanished_candidates", []):
        cx, cy = int(lon2x(float(v["lon"]), 15)), int(lat2y(float(v["lat"]), 15))
        if (cx, cy) in idx:
            finds[idx[(cx, cy)]] += 1

    # calibrate the forest threshold against Wave-5's recorded 60,048 scanned cells
    w5_gate = (c1 >= 0.70) & (elev >= 8.0) & (elev <= 550.0)
    calib = {k: int(((forest_cls >= k) & w5_gate).sum()) for k in (1, 2, 3, 4)}
    w5_min = args.w5_forest_min or min(calib, key=lambda k: abs(calib[k] - 60048))
    forest_min = args.forest_min
    print(f"[calib] Wave-5 gate cells by forest class threshold: {calib} -> w5_forest_min={w5_min}, forest_min={forest_min}", flush=True)
    forest = forest_cls >= forest_min

    status = np.full(len(japan), "todo_5m_only", dtype=object)
    status[in05 & (c1 < 0.70)] = "todo_05m_portal"
    status[(c1 >= 0.70) & (elev > 550.0)] = "todo_highland_1m"
    status[w5_gate] = "todo_lowland_1m"  # 1 m LiDAR, 8..550 m, forest lighter than Wave-5 kept
    status[w5_gate & (forest_cls >= w5_min)] = "scanned_1m_w5"
    status[elev < 8.0] = "excluded_lowland"
    status[~forest] = "excluded_nonforest"
    # cells finished by Colab coverage runs (dispatch_coverage_shards.py merge -> WORK_BASE/coverage/scans/*.jsonl)
    scan_run = np.array([""] * len(japan), dtype=object)
    for sf in sorted((OUT / "scans").glob("*.jsonl")):
        for line in sf.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                i = idx.get((r["x"], r["y"]))
                if i is not None:
                    status[i] = "scanned_1m_cov"
                    scan_run[i] = r.get("run", sf.stem)
    steep = relief > args.steep_m

    import pyarrow as pa
    import pyarrow.parquet as pq

    tbl = pa.table(
        {
            "x15": xs, "y15": ys, "lat": np.round(lat, 5), "lon": np.round(lon, 5),
            "area_km2": np.round(area_km2, 4),
            "pref_code": pcode, "pref": [ALL_47[p - 1] if p else "" for p in pcode],
            "forest_cls": forest_cls, "dem10_valid": valid, "elev_median_m": elev,
            "relief_p85_p15_m": relief, "relief_range_m": rng,
            "dem1a_cov": c1, "dem5a_cov": c5, "in_05m_portal_bbox": in05, "src_05m": list(src05),
            "prewar_map_z16": map16, "prewar_map_any": map_any,
            "steep": steep, "finds": finds, "status": list(status),
            "scanned_wave": ["W5" if s == "scanned_1m_w5" else (scan_run[i] or "") for i, s in enumerate(status)],
        }
    )
    pq.write_table(tbl, OUT / "coverage_ledger.parquet", compression="zstd")

    # summary
    def agg(mask):
        return {"cells": int(mask.sum()), "km2": round(float(area_km2[mask].sum()), 1)}

    statuses = ["scanned_1m_w5", "scanned_1m_cov", "todo_lowland_1m", "todo_highland_1m", "todo_05m_portal", "todo_5m_only", "excluded_lowland", "excluded_nonforest"]
    by_pref = {}
    for code in range(1, 48):
        m = pcode == code
        if not m.any():
            continue
        fm = m & forest & (elev >= 8.0)
        by_pref[ALL_47[code - 1]] = {
            "land_km2": round(float(area_km2[m].sum()), 1),
            "forest_km2": round(float(area_km2[fm].sum()), 1),
            "scanned_forest_pct": round(100.0 * float(area_km2[m & np.isin(status, ["scanned_1m_w5", "scanned_1m_cov"])].sum()) / max(1e-9, float(area_km2[fm].sum())), 1),
            "finds": int(finds[m].sum()),
            **{s: agg(m & (status == s)) for s in statuses},
            "scanned_steep_km2": round(float(area_km2[m & (status == "scanned_1m_w5") & steep].sum()), 1),
        }
    summary = {
        "schema": "palimpsest_coverage_ledger_v1",
        "built_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "forest_min_class": int(forest_min),
        "w5_forest_min_class": int(w5_min),
        "steep_relief_m": args.steep_m,
        "forest_calibration_w5_cells": calib,
        "wave5_recorded_cells": 60048,
        "japan_land": agg(np.ones(len(japan), bool)),
        "forest": agg(forest & (elev >= 8.0)),
        "by_status": {s: agg(status == s) for s in statuses},
        "scanned_but_steep": agg((status == "scanned_1m_w5") & steep),
        "prewar_map_z16": agg(map16),
        "finds_in_ledger": int(finds.sum()),
        "finds_in_catalog": len(cat.get("vanished_candidates", [])),
        "by_prefecture": by_pref,
    }
    (OUT / "coverage_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))

    # overview PNG (main islands)
    colors = {
        "scanned_1m_w5": (46, 125, 50), "scanned_1m_cov": (20, 90, 30), "todo_lowland_1m": (60, 140, 220), "todo_highland_1m": (230, 145, 30), "todo_05m_portal": (120, 80, 200),
        "todo_5m_only": (200, 60, 50), "excluded_lowland": (205, 205, 205), "excluded_nonforest": (232, 232, 228),
    }
    x0, x1 = int(lon2x(128.0, 15)), int(lon2x(146.0, 15))
    y0, y1 = int(lat2y(45.6, 15)), int(lat2y(30.0, 15))
    img = np.full((y1 - y0, x1 - x0, 3), 250, np.uint8)
    for s, col in colors.items():
        m = (status == s) & (xs >= x0) & (xs < x1) & (ys >= y0) & (ys < y1)
        img[ys[m] - y0, xs[m] - x0] = col
    fy, fx = ys[finds > 0] - y0, xs[finds > 0] - x0
    ok = (fy >= 0) & (fy < img.shape[0]) & (fx >= 0) & (fx < img.shape[1])
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            yy, xx = np.clip(fy[ok] + dy, 0, img.shape[0] - 1), np.clip(fx[ok] + dx, 0, img.shape[1] - 1)
            img[yy, xx] = (0, 0, 0)
    from PIL import ImageDraw, ImageFont

    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 26)
    except Exception:
        font = ImageFont.load_default()
    labels = {
        "scanned_1m_w5": "Scanned (Wave 5, 1 m LiDAR, dense forest <= 550 m)",
        "scanned_1m_cov": "Scanned (Colab coverage runs)",
        "todo_lowland_1m": "To scan: lighter forest with 1 m LiDAR (<= 550 m)",
        "todo_highland_1m": "To scan: highland > 550 m with 1 m LiDAR",
        "todo_05m_portal": "To scan: 0.5 m open-LiDAR portal area",
        "todo_5m_only": "To scan: forest with only 5 m DEM",
        "excluded_nonforest": "Not forest (towns, fields, paddies)",
    }
    x_l, y_l = 40, 40
    d.rectangle([x_l - 16, y_l - 16, x_l + 760, y_l + 16 + 44 * (len(labels) + 1)], fill=(255, 255, 255), outline=(200, 200, 200))
    for k, (s, txt) in enumerate(labels.items()):
        yy = y_l + 44 * k
        d.rectangle([x_l, yy, x_l + 30, yy + 30], fill=colors[s], outline=(120, 120, 120))
        d.text((x_l + 44, yy), txt, fill=(30, 30, 30), font=font)
    yy = y_l + 44 * len(labels)
    d.rectangle([x_l + 10, yy + 10, x_l + 20, yy + 20], fill=(0, 0, 0))
    d.text((x_l + 44, yy), f"Verified find ({int(finds.sum())} of {len(cat.get('vanished_candidates', []))} fall on land cells)", fill=(30, 30, 30), font=font)
    im.save(OUT / "coverage_overview.png")
    print(json.dumps({k: summary[k] for k in ("japan_land", "forest", "by_status", "scanned_but_steep")}, indent=1), flush=True)
    print(f"[done] {OUT}", flush=True)


if __name__ == "__main__":
    main()
