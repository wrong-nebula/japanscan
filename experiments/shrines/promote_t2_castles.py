"""Promote human-verified Track T2 steep-ridge mountain castles into the verified catalog
and export rejected items into an R12-ready hard-negative bank.

Idempotent: re-running updates existing T2-* entries in place without duplicating.
"""
from __future__ import annotations

import json
import shutil
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CROSSCHECK_PATH = ROOT / "data" / "output" / "t2_steep_yamajiro_crosscheck.json"
CAT_PATH = ROOT / "data" / "output" / "historical_kyuhanzu_catalog.json"
DIST_CAT_PATH = ROOT / "viewer" / "dist" / "data" / "historical_kyuhanzu_catalog.json"
VOTES_PATH = ROOT / "experiments" / "shrines" / "t2_steep_yamajiro_human_votes.json"
HN_OUT_PATH = ROOT / "experiments" / "shrines" / "t2_human_hard_negatives.json"

HUMAN_DECISIONS = {
    "T2-P1-01": "YES",
    "T2-P1-02": "YES",
    "T2-P1-03": "YES",
    "T2-P1-04": "YES",
    "T2-P1-05": "NO",
    "T2-P1-06": "YES",
    "T2-P1-07": "YES",
    "T2-P1-08": "YES",
    "T2-P1-09": "YES",
    "T2-P1-10": "YES",
    "T2-P1-11": "YES",
    "T2-P1-12": "NO",
    "T2-P1-13": "YES",
    "T2-P2-01": "NO",
    "T2-P2-02": "YES",
    "T2-P2-03": "YES",
    "T2-P2-04": "YES",
    "T2-P2-05": "YES",
    "T2-P2-06": "YES",
    "T2-P2-07": "YES",
    "T2-P2-08": "YES",
}


def main() -> None:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cc = json.loads(CROSSCHECK_PATH.read_text())
    cands = cc["candidates"]

    # 1. Persist explicit human votes log
    votes_payload = {
        "schema": "palimpsest_t2_human_votes_v1",
        "reviewed_at_utc": now_iso,
        "source_deck": "viewer/public/t2_castle_review.html",
        "total_reviewed": len(HUMAN_DECISIONS),
        "promoted_count": sum(1 for v in HUMAN_DECISIONS.values() if v == "YES"),
        "rejected_count": sum(1 for v in HUMAN_DECISIONS.values() if v == "NO"),
        "decisions": HUMAN_DECISIONS,
    }
    VOTES_PATH.write_text(json.dumps(votes_payload, ensure_ascii=False, indent=2) + "\n")

    # 2. Export human-rejected sites into R12 hard-negative bank
    hard_negs = []
    promoted_entries = []
    for c in cands:
        code = c["code"]
        dec = HUMAN_DECISIONS.get(code, "HOLD")
        c["human_decision"] = dec
        if dec == "NO":
            hard_negs.append({
                "id": f"T2HN-{code}",
                "code": code,
                "source": "track_t2_human_review",
                "false_positive_class": "castle_ruin",
                "confirmed_class": "negative",
                "is_positive": False,
                "lat": float(c["lat"]),
                "lon": float(c["lon"]),
                "prefecture": c.get("prefecture_verified", c["prefecture"]),
                "place_ja": c.get("place_ja", ""),
                "reason": c.get("audit_note", "Human rejected in Track T2 review deck"),
                "metrics": {
                    "elev_m": c["elev_m"],
                    "pad_slope_deg": c["pad_slope_deg"],
                    "ring_slope_p90_deg": c["ring_slope_p90_deg"],
                    "prominence_m": c["prominence_m"],
                    "vlm_confidence": c["vlm_confidence"],
                },
            })
        elif dec == "YES":
            is_known = c.get("registry_status") == "KNOWN_REGISTRY_BLIND_HIT"
            reg_badge = "KNOWN CASTLE · BLIND HIT" if is_known else "UNRECORDED CANDIDATE"
            promoted_entries.append({
                "discovery_id": code,
                "model_source": f"TrackT2-SteepYamajiro ({c['run']} + Stage1.5 VLM)",
                "corridor_id": c["run"],
                "region_folder": "track_t2",
                "in100km2": False,
                "kind": "castle_ruin",
                "secondary_classes": [],
                "human_verified": True,
                "human_code": code,
                "human_confirmed_label": "Castle / Fortification (⛫)",
                "registry_status": c.get("registry_status", "UNRECORDED_CANDIDATE"),
                "lat": float(c["lat"]),
                "lon": float(c["lon"]),
                "epochs_present": ["dem1a_1m"],
                "consensus_score": round(float(c["vlm_confidence"]), 4),
                "branch_a_prob": 0.0,
                "branch_b_prob": round(float(c["vlm_confidence"]), 4),
                "dist_nearest_modern_shrine_m": 999.0,
                "dist_nearest_modern_temple_m": 999.0,
                "dist_gsi_bldg_m": 120.0,
                "wikidata_name": f"{c['place_ja']} · {c['matched_castle_ja']}",
                "title_en": c.get("matched_castle_en", ""),
                "ocr_kanji_nearby": [],
                "qa_note": (
                    f"[HUMAN VERIFIED · {reg_badge}] {c['audit_note']} · "
                    f"1mLiDAR elev={c['elev_m']}m pad={c['pad_slope_deg']}° "
                    f"scarp={c['ring_slope_p90_deg']}° prom={c['prominence_m']}m vlm={c['vlm_confidence']}"
                ),
                "prefecture": c.get("prefecture_verified", c["prefecture"]),
            })

    HN_OUT_PATH.write_text(json.dumps({
        "schema": "palimpsest_t2_human_hard_negatives_v1",
        "created_at_utc": now_iso,
        "count": len(hard_negs),
        "hard_negatives": hard_negs,
    }, ensure_ascii=False, indent=2) + "\n")

    # Update crosscheck file with human_decision field
    cc["human_review_completed_utc"] = now_iso
    cc["human_promoted_count"] = len(promoted_entries)
    cc["human_rejected_count"] = len(hard_negs)
    CROSSCHECK_PATH.write_text(json.dumps(cc, ensure_ascii=False, indent=2) + "\n")

    # 3. Promote idempotently into historical_kyuhanzu_catalog.json
    cat = json.loads(CAT_PATH.read_text())
    existing = [x for x in cat.get("vanished_candidates", []) if not str(x.get("discovery_id", "")).startswith("T2-")]
    merged = existing + promoted_entries
    cat["vanished_candidates"] = merged

    # Recompute prefecture_coverage_summary cleanly
    pcnt = Counter(x.get("prefecture", "Unknown") for x in merged if x.get("prefecture"))
    cat["prefecture_coverage_summary"] = {
        "covered_prefectures_count": len(pcnt),
        "total_prefectures": 47,
        "counts_by_prefecture": dict(pcnt.most_common()),
    }
    cat["track_t2_promotion_summary"] = {
        "promoted_at_utc": now_iso,
        "cells_scanned": cc.get("cells_scanned", 1000),
        "stage15_candidates_reviewed": len(HUMAN_DECISIONS),
        "human_promoted_count": len(promoted_entries),
        "human_rejected_count": len(hard_negs),
        "known_registry_blind_hits": sum(1 for x in promoted_entries if x["registry_status"] == "KNOWN_REGISTRY_BLIND_HIT"),
        "unrecorded_candidates": sum(1 for x in promoted_entries if x["registry_status"] != "KNOWN_REGISTRY_BLIND_HIT"),
        "prefectures_unlocked": sorted({x["prefecture"] for x in promoted_entries}),
    }

    CAT_PATH.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
    if DIST_CAT_PATH.parent.exists():
        shutil.copy2(CAT_PATH, DIST_CAT_PATH)

    cls_counts = Counter(x.get("kind") for x in merged)
    print(f"Promoted {len(promoted_entries)} Track T2 castles, rejected {len(hard_negs)} hard negatives.")
    print(f"Catalog total vanished_candidates: {len(existing)} -> {len(merged)}")
    print(f"Prefectures covered: {cat['prefecture_coverage_summary']['covered_prefectures_count']} / 47")
    print(f"Class counts: {dict(cls_counts.most_common())}")


if __name__ == "__main__":
    main()
