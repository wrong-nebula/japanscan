"""Build `experiments/shrines/r12_augmented_training_bank.json` for Round-12 training.

Combines:
  1. Existing `r11_augmented_training_bank.json` (`96` aux positives + `302` hard negatives)
  2. All 37 human-verified Track T2 mountain castles (`T2-*`) from `data/output/historical_kyuhanzu_catalog.json`
  3. All new Stage-1.5 VLM & human-audited hard negatives from:
     - `data/work/stage15_t2_steep/stage15_hard_negatives.json`
     - `data/work/stage15_t2_steep_p2/stage15_hard_negatives.json`
     - `data/work/stage15_t2_zero15/stage15_hard_negatives.json`
     - `data/work/stage15_t2_zero12/stage15_hard_negatives.json`
     - `data/work/stage15_t2_zero9/stage15_hard_negatives.json`
     - `data/work/stage15_zero10_t0/stage15_hard_negatives.json`
     - `data/work/stage15_t3_highland/stage15_hard_negatives.json`
     - `experiments/shrines/t2*_human_hard_negatives.json`

Strict safety guarantees:
  - `confirmed_human_dataset.json` (`863` pure human votes) is NEVER modified.
  - Every hard negative is guaranteed `>= 45 m` away from ALL positive sites (human, aux, and T2-promoted,
    including visually rescued T2 sites) and deduplicated (`>= 45 m` from other hard negatives).
"""
from __future__ import annotations

import glob
import json
import math
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SHRINES_DIR = REPO_ROOT / "experiments" / "shrines"
R11_PATH = SHRINES_DIR / "r11_augmented_training_bank.json"
R12_PATH = SHRINES_DIR / "r12_augmented_training_bank.json"
HUMAN_PATH = SHRINES_DIR / "confirmed_human_dataset.json"
CAT_PATH = REPO_ROOT / "data" / "output" / "historical_kyuhanzu_catalog.json"

ALL_9_CLASSES = {
    "shrine_torii", "temple_manji", "school_bun", "mine_quarry",
    "castle_ruin", "burial_mound", "linear_earthwork", "megalith_iwakura", "haison_industrial",
}


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def main() -> None:
    r11 = json.loads(R11_PATH.read_text())
    ds_human = json.loads(HUMAN_PATH.read_text())
    cat = json.loads(CAT_PATH.read_text())

    human_records = ds_human["confirmed_sites"] + ds_human["rejected_sites"]
    human_pts = [(float(r["lat"]), float(r["lon"])) for r in human_records]

    aux_pos: list[dict] = list(r11["verified_aux_positives"])
    hard_negs: list[dict] = list(r11["wide_area_hard_negatives"])

    pos_pts = list(human_pts) + [(float(r["lat"]), float(r["lon"])) for r in aux_pos]

    # 1. Add all 37 newly human-verified Track T2 mountain castles from catalog
    added_t2_pos = 0
    for c in cat.get("vanished_candidates", []):
        did = str(c.get("discovery_id", ""))
        if not did.startswith("T2-"):
            continue
        la, lo = float(c["lat"]), float(c["lon"])
        if any(haversine_m(la, lo, pla, plo) <= 45.0 for pla, plo in pos_pts):
            continue
        aux_pos.append({
            "id": f"R12-{did}",
            "code": did,
            "lat": la,
            "lon": lo,
            "region_folder": "",
            "epoch": "none",
            "site_name": c.get("wikidata_name", did),
            "qa_note": c.get("qa_note", ""),
            "is_positive": True,
            "confirmed_class": "castle_ruin",
            "confirmed_label": "castle_ruin",
            "secondary_classes": [],
            "evidence_modality": "lidar_relief",
            "prefecture": c.get("prefecture", ""),
        })
        pos_pts.append((la, lo))
        added_t2_pos += 1

    # Also remove any existing hard negative that happens to sit within 45 m of a newly promoted T2 castle
    hard_negs = [
        r for r in hard_negs
        if not any(haversine_m(float(r["lat"]), float(r["lon"]), pla, plo) <= 45.0 for pla, plo in pos_pts)
    ]
    all_pts = list(pos_pts) + [(float(r["lat"]), float(r["lon"])) for r in hard_negs]

    # 2. Add all new Stage-1.5 & T2 human hard negatives
    hn_files = sorted(
        glob.glob(str(REPO_ROOT / "data/work/stage15_*/stage15_hard_negatives.json"))
        + glob.glob(str(SHRINES_DIR / "t2*_human_hard_negatives.json"))
    )
    added_hn = 0
    skipped_near_pos = 0
    for fpath in hn_files:
        p = Path(fpath)
        src_tag = p.parent.name if p.name == "stage15_hard_negatives.json" else p.stem
        raw = json.loads(p.read_text())
        for idx, c in enumerate(raw.get("hard_negatives", []), 1):
            la, lo = float(c["lat"]), float(c["lon"])
            if any(haversine_m(la, lo, pla, plo) <= 45.0 for pla, plo in pos_pts):
                skipped_near_pos += 1
                continue
            if any(haversine_m(la, lo, pla, plo) <= 45.0 for pla, plo in all_pts):
                continue
            cls_nm = str(
                c.get("false_positive_class")
                or c.get("predicted_class")
                or c.get("prior_cls")
                or c.get("kind")
                or "castle_ruin"
            ).lower()
            if cls_nm not in ALL_9_CLASSES:
                cls_nm = "castle_ruin"
            code = str(c.get("code") or f"{src_tag}-{idx:03d}")
            hard_negs.append({
                "id": f"R12HN-{src_tag}-{code}",
                "code": code,
                "lat": la,
                "lon": lo,
                "region_folder": "",
                "epoch": "none",
                "site_name": c.get("place_ja") or c.get("prefecture") or code,
                "qa_note": c.get("qa_note") or c.get("reason") or f"Stage-1.5 / human reject ({src_tag})",
                "is_positive": False,
                "confirmed_class": "negative",
                "confirmed_label": "Hard Negative (Stage-1.5 / T2)",
                "false_positive_class": cls_nm,
                "evidence_modality": "hard_negative",
                "source_batch": src_tag,
            })
            all_pts.append((la, lo))
            added_hn += 1

    out = {
        "schema": "palimpsest_r12_augmented_training_bank_v1",
        "note": "Strictly separated from pure human votes in confirmed_human_dataset.json. Includes 37 nationwide Track T2 verified castles + Stage-1.5/human hard negatives.",
        "summary": {
            "verified_aux_positives": len(aux_pos),
            "added_t2_castles": added_t2_pos,
            "wide_area_hard_negatives": len(hard_negs),
            "added_stage15_hard_negatives": added_hn,
            "skipped_near_positive": skipped_near_pos,
            "aux_positives_by_class": dict(Counter(r["confirmed_class"] for r in aux_pos).most_common()),
            "hard_negatives_by_fp_class": dict(Counter(r.get("false_positive_class", "?") for r in hard_negs).most_common()),
        },
        "verified_aux_positives": aux_pos,
        "wide_area_hard_negatives": hard_negs,
    }
    R12_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(f"Wrote {R12_PATH}")
    print(json.dumps(out["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
