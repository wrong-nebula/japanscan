"""Scan one shard of coverage-ledger cells with the Wave-5 Stage-2 1 m LiDAR detector (runs on a Colab VM or locally).

Reuses the real detector from `sweep_wave5_exhaustive_japan.py`:
  1. `scan_z15_cell`          - coarse mound / flat-top bailey peaks per z=15 cell
  2. score window + NMS       - the same 2.0..7.2 m window and Gaussian re-weighting as Wave 5
  3. `pure_unbuilt_forest_ok` - forest gate
  4. `vet_candidates_gsi_mvt_wave5` - modern-map veto (buildings, roads, orchards, existing shrines...)
  5. `verify_mound_candidate` - 1 m 8-octant / shape / canopy verification, then a second map veto

Output: one JSON object per line on stdout AND appended to --out, so a dropped connection or a VM reset loses
nothing already printed. Re-running with the same --out skips cells already recorded (resumable).
Line types: {"t":"cell"} per scanned cell, {"t":"stage"} per verification stage, {"t":"verified"} per candidate,
{"t":"done"} with run stats. Settings come from env vars (Colab `exec --env`) or CLI flags:
  COV_CELLS (json list of [x15, y15]), COV_OUT (jsonl path), COV_THREADS (default 12)
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from sweep_wave5_exhaustive_japan import (  # noqa: E402
    COLAB_OUT,
    RAMTileStore,
    scan_z15_cell,
    verify_mound_candidate,
    vet_candidates_gsi_mvt_wave5,
)
from sweep_wave2_blind import load_exclusion_sets, spatial_nms  # noqa: E402
from sweep_wave3_japan import pure_unbuilt_forest_ok  # noqa: E402
from workdir import WORK_BASE  # noqa: E402

DETECTOR = "w5s2_mound_bailey_v1"
_OUT_FH = None


def emit(rec: dict) -> None:
    line = json.dumps(rec, ensure_ascii=False)
    print(line, flush=True)
    if _OUT_FH is not None:
        _OUT_FH.write(line + "\n")
        _OUT_FH.flush()


def build_exclusions() -> tuple[list, list]:
    """Known sites (skip within 95 m) and QA-failed points (veto within 65-75 m), as Wave 5 did, plus later waves."""
    known, veto = load_exclusion_sets()
    veto.extend([
        (39.295951, 140.197542), (40.061817, 140.290196), (35.217830, 139.961797), (37.316463, 138.751220),
    ])
    for fn in sorted(COLAB_OUT.glob("wave*_detections.json")):
        for c in json.loads(fn.read_text()).get("candidates", []):
            pt = (float(c["lat"]), float(c["lon"]))
            (veto if c.get("qa_status") == "FAIL" else known).append(pt)
    hn = COLAB_OUT / "wave9_hard_negatives_r1.json"
    if hn.exists():
        for c in json.loads(hn.read_text()).get("hard_negatives", []):
            veto.append((float(c["lat"]), float(c["lon"])))
    return known, veto


def main() -> None:
    global _OUT_FH
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", default=os.environ.get("COV_CELLS", ""))
    ap.add_argument("--out", default=os.environ.get("COV_OUT", ""))
    ap.add_argument("--threads", type=int, default=int(os.environ.get("COV_THREADS", "12")))
    ap.add_argument("--detector", default=os.environ.get("COV_DETECTOR", DETECTOR))
    ap.add_argument("--no-precision-vetoes", action="store_true", help="Disable deterministic precision_vetoes stage")
    args = ap.parse_args([] if "ipykernel" in sys.modules else None)
    if not args.cells or not args.out:
        raise SystemExit("need --cells and --out (or COV_CELLS / COV_OUT)")

    active_detector = args.detector or DETECTOR
    is_t2_t3 = active_detector in ("t2_steep_yamajiro_v1", "t3_highland_haison_v1")
    if is_t2_t3:
        from t2_t3_detectors import scan_z15_cell_t2_t3, verify_t2_t3_candidate

    t0 = time.time()
    cells = [tuple(c) for c in json.loads(Path(args.cells).read_text())]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done: set[tuple[int, int]] = set()
    prior_peaks: list[dict] = []
    if out.exists():
        for line in out.read_text().splitlines():
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("t") == "cell":
                done.add((r["x"], r["y"]))
                prior_peaks.extend(r.get("peaks", []))
    _OUT_FH = out.open("a")

    store = RAMTileStore(max_mem_items=1600)
    known, veto = build_exclusions()
    kj_index = json.loads((HERE / "kjmap_index.json").read_text())
    todo = [c for c in cells if c not in done]
    emit({"t": "start", "detector": active_detector, "cells": len(cells), "resumed": len(done), "todo": len(todo),
          "known_pts": len(known), "veto_pts": len(veto), "work_base": str(WORK_BASE)})

    peaks = list(prior_peaks)

    def _scan(xy):
        try:
            if is_t2_t3:
                return xy, scan_z15_cell_t2_t3(store, list(xy), known, veto, mode=active_detector), None
            return xy, scan_z15_cell(store, list(xy), known, veto), None
        except Exception as e:  # one bad tile must not kill the shard
            return xy, [], f"{type(e).__name__}: {e}"

    n = 0
    with ThreadPoolExecutor(max_workers=args.threads) as ex:
        for xy, hits, err in ex.map(_scan, todo):
            rec = {"t": "cell", "x": xy[0], "y": xy[1], "peaks": hits}
            if err:
                rec["err"] = err[:200]
            emit(rec)
            peaks.extend(hits)
            n += 1
            if n % 200 == 0:
                store.flush_ram()
                emit({"t": "progress", "scanned": n, "of": len(todo), "peaks": len(peaks),
                      "http": store.http_requests, "elapsed_s": round(time.time() - t0, 1)})

    if is_t2_t3:
        ranked = sorted(peaks, key=lambda p: -float(p["score"]))
        shortlist = spatial_nms(ranked, 240.0)[:300]
    else:
        # Same re-ranking as Wave 5 Stage 2 (scale window 2.0..7.2 m, Gaussian centred on 4.0 m), local NMS only
        ranked = []
        for p in peaks:
            raw_s = float(p["score"])
            if not (2.00 <= raw_s <= 7.20):
                continue
            pk = dict(p)
            pk["score"] = round(raw_s * math.exp(-(((raw_s - 4.00) / 2.40) ** 2)), 4)
            ranked.append(pk)
        shortlist = spatial_nms(ranked, 240.0)
    emit({"t": "stage", "name": "shortlist", "count": len(shortlist), "from_peaks": len(peaks)})

    def _forest(p):
        try:
            ok, p90 = pure_unbuilt_forest_ok(store, p["lat"], p["lon"])
        except Exception:
            return None
        if ok:
            p["forest_p90"] = round(float(p90), 1)
            return p
        return None

    with ThreadPoolExecutor(max_workers=args.threads) as ex:
        f_kept = [p for p in ex.map(_forest, shortlist) if p is not None]
    emit({"t": "stage", "name": "forest", "count": len(f_kept)})
    mvt_kept = vet_candidates_gsi_mvt_wave5(f_kept, store) if f_kept else []
    emit({"t": "stage", "name": "map_veto", "count": len(mvt_kept)})

    def _verify(p):
        try:
            if is_t2_t3:
                return verify_t2_t3_candidate(store, p, kj_index, mode=active_detector)
            return verify_mound_candidate(store, p, kj_index)
        except Exception:
            return None

    with ThreadPoolExecutor(max_workers=args.threads) as ex:
        verified = [r for r in ex.map(_verify, mvt_kept) if r is not None]
    verified = vet_candidates_gsi_mvt_wave5(verified, store) if verified else []
    pv_rejected = 0
    if verified and not args.no_precision_vetoes:
        from precision_vetoes import run_live_precision_vetoes

        def _pveto(v):
            cls = str(v.get("prior_cls") or "burial_mound")
            res = run_live_precision_vetoes(store, float(v["lat"]), float(v["lon"]), cls)
            return v, res

        kept_pv = []
        with ThreadPoolExecutor(max_workers=args.threads) as ex:
            for v, res in ex.map(_pveto, verified):
                if res.passed:
                    v["precision_veto_metrics"] = res.metrics
                    kept_pv.append(v)
                else:
                    pv_rejected += 1
        verified = kept_pv
        emit({"t": "stage", "name": "precision_veto", "count": len(verified), "rejected": pv_rejected})
    for v in verified:
        emit({"t": "verified", "detector": active_detector, **v})
    emit({"t": "done", "detector": active_detector, "cells": len(cells), "scanned_now": n, "peaks": len(peaks),
          "shortlist": len(shortlist), "forest": len(f_kept), "map_veto": len(mvt_kept),
          "precision_veto_rejected": pv_rejected, "verified": len(verified),
          "http": store.http_requests, "elapsed_s": round(time.time() - t0, 1)})
    _OUT_FH.close()


if __name__ == "__main__":
    main()
