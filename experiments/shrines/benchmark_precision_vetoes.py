#!/usr/bin/env python3
"""Benchmark deterministic precision vetoes on real verified positives, hard negatives, and pilot1.

Evaluates:
  - Recall preservation on verified positives (`data/output/historical_kyuhanzu_catalog.json`)
  - False-positive rejection rate on Wave-9 hard negatives (`wave9_hard_negatives_r1.json`),
    R10 wide-area hard negatives (`r10_augmented_training_bank.json`), and `pilot1` candidates.

Modes:
  --offline  : Fast zero-network evaluation (geographic priors only)
  --live     : Fetches live GSI 1 m DEM (`dem1a_png@z17`), `experimental_bvmap` polyline segments,
               and `ort_old10` 1961-69 aerials for stratified samples (or full sets) to measure
               real end-to-end recall preservation and precision multiplier.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import time
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from precision_vetoes import check_geographic_prior, run_live_precision_vetoes  # noqa: E402


def load_benchmark_sets() -> dict[str, list[dict[str, Any]]]:
    cat = json.loads((REPO_ROOT / "data/output/historical_kyuhanzu_catalog.json").read_text(encoding="utf-8"))
    positives = [
        {
            "code": str(x.get("human_code") or f"POS-{i:03d}"),
            "lat": float(x["lat"]),
            "lon": float(x["lon"]),
            "cls": str(x.get("kind") or "burial_mound"),
            "pref": x.get("prefecture"),
        }
        for i, x in enumerate(cat.get("vanished_candidates", []), 1)
    ]

    w9_raw = json.loads((HERE / "colab_outputs/wave9_hard_negatives_r1.json").read_text(encoding="utf-8"))
    w9_list = w9_raw if isinstance(w9_raw, list) else next(v for v in w9_raw.values() if isinstance(v, list))
    w9_hns = [
        {
            "code": str(x.get("code") or f"W9-{i:03d}"),
            "lat": float(x["lat"]),
            "lon": float(x["lon"]),
            "cls": str(x.get("predicted_class") or x.get("target_kind") or "burial_mound"),
            "pref": x.get("prefecture"),
            "qa_note": str(x.get("qa_note") or x.get("qa_reason") or ""),
        }
        for i, x in enumerate(w9_list, 1)
    ]

    r10_raw = json.loads((HERE / "r10_augmented_training_bank.json").read_text(encoding="utf-8"))
    r10_hns = [
        {
            "code": str(x.get("code") or x.get("id") or f"R10-{i:03d}"),
            "lat": float(x["lat"]),
            "lon": float(x["lon"]),
            "cls": str(x.get("false_positive_class") or "burial_mound"),
            "pref": x.get("prefecture"),
            "qa_note": str(x.get("qa_note") or ""),
        }
        for i, x in enumerate(r10_raw.get("wide_area_hard_negatives", []), 1)
    ]

    p1_path = REPO_ROOT / "data/work/coverage/runs/pilot1/verified.json"
    pilot1 = []
    if p1_path.exists():
        p1_raw = json.loads(p1_path.read_text(encoding="utf-8"))
        pilot1 = [
            {
                "code": f"P1-{i:02d}",
                "lat": float(x["lat"]),
                "lon": float(x["lon"]),
                "cls": str(x.get("prior_cls") or "burial_mound"),
                "pref": x.get("pref") or x.get("prefecture"),
            }
            for i, x in enumerate(p1_raw, 1)
        ]

    return {
        "verified_positives": positives,
        "wave9_hard_negatives": w9_hns,
        "r10_hard_negatives": r10_hns,
        "pilot1_candidates": pilot1,
    }


def eval_set(
    items: list[dict[str, Any]],
    *,
    live: bool,
    store: Any = None,
    threads: int = 8,
) -> dict[str, Any]:
    def _one(it: dict[str, Any]):
        if live:
            res = run_live_precision_vetoes(
                store,
                it["lat"],
                it["lon"],
                it["cls"],
                prefecture=it.get("pref"),
            )
        else:
            res = check_geographic_prior(it["lat"], it["lon"], it["cls"], prefecture=it.get("pref"))
        return it, res

    if live and threads > 1:
        with ThreadPoolExecutor(max_workers=threads) as ex:
            results = list(ex.map(_one, items))
    else:
        results = [_one(it) for it in items]

    n_pass = sum(1 for _, r in results if r.passed)
    n_veto = len(results) - n_pass
    reason_counts: Counter[str] = Counter()
    vetoed_examples = []
    for it, r in results:
        if not r.passed:
            for rsn in r.reasons:
                reason_counts[rsn.split("(")[0]] += 1
            vetoed_examples.append({"code": it["code"], "cls": it["cls"], "reasons": r.reasons})

    return {
        "total": len(results),
        "passed": n_pass,
        "vetoed": n_veto,
        "pass_rate": round(n_pass / max(1, len(results)), 4),
        "veto_rate": round(n_veto / max(1, len(results)), 4),
        "reasons_breakdown": dict(reason_counts.most_common()),
        "vetoed_sample": vetoed_examples[:15],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Benchmark deterministic precision vetoes")
    ap.add_argument("--live", action="store_true", help="Fetch live GSI 1m DEM, bvmap segments, and ort_old10")
    ap.add_argument("--terrain-only", action="store_true", help="Evaluate terrain-bearing classes only (mound/castle/linear/haison/iwakura)")
    ap.add_argument("--max-r10", type=int, default=60, help="Cap R10 HN count in --live mode (0 = all)")
    ap.add_argument("--max-pos", type=int, default=50, help="Cap positives in --live mode (0 = all)")
    ap.add_argument("--threads", type=int, default=10)
    ap.add_argument("--out", type=Path, default=None, help="Optional JSON report path")
    args = ap.parse_args()

    t0 = time.time()
    sets = load_benchmark_sets()
    terrain_classes = {"burial_mound", "castle_ruin", "linear_earthwork", "haison_industrial", "megalith_iwakura"}

    if args.terrain_only:
        for k in list(sets.keys()):
            sets[k] = [x for x in sets[k] if x["cls"] in terrain_classes]

    store = None
    if args.live:
        from precision_vetoes import LightTileStore
        store = LightTileStore(max_items=3000)
        if args.max_pos > 0 and len(sets["verified_positives"]) > args.max_pos:
            # Take evenly spaced slice across prefectures/classes
            step = len(sets["verified_positives"]) / args.max_pos
            sets["verified_positives"] = [sets["verified_positives"][int(i * step)] for i in range(args.max_pos)]
        if args.max_r10 > 0 and len(sets["r10_hard_negatives"]) > args.max_r10:
            step = len(sets["r10_hard_negatives"]) / args.max_r10
            sets["r10_hard_negatives"] = [sets["r10_hard_negatives"][int(i * step)] for i in range(args.max_r10)]

    report: dict[str, Any] = {"mode": "live" if args.live else "offline", "terrain_only": bool(args.terrain_only)}
    for name, items in sets.items():
        report[name] = eval_set(items, live=args.live, store=store, threads=args.threads)

    # Compute effective precision multiplier on terrain FPs if both positives and HNs were evaluated
    pos_rec = report["verified_positives"]["pass_rate"]
    hn_total = report["wave9_hard_negatives"]["total"] + report["r10_hard_negatives"]["total"]
    hn_pass = report["wave9_hard_negatives"]["passed"] + report["r10_hard_negatives"]["passed"]
    fp_survival = hn_pass / max(1, hn_total)
    report["summary"] = {
        "positive_recall_preserved": round(pos_rec, 4),
        "combined_hn_veto_rate": round(1.0 - fp_survival, 4),
        "fp_survival_rate": round(fp_survival, 4),
        "estimated_precision_multiplier_at_low_base_rate": round(pos_rec / max(0.01, fp_survival), 2),
        "elapsed_s": round(time.time() - t0, 1),
    }

    txt = json.dumps(report, ensure_ascii=False, indent=2)
    print(txt)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
