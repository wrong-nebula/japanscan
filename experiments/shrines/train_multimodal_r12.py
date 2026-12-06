"""Round-12 Unified 9-Class Nationwide Multimodal Detector (`train_multimodal_r12.py`).

Upgrades `train_multimodal_r11.py` with:
  1. `r12_augmented_training_bank.json`:
     - Keeps `confirmed_human_dataset.json` (`863` pure human votes, `658` non-unsure) 100% untouched.
     - Adds all `37` human-verified nationwide Track T2 mountain castles across `23` newly unlocked prefectures
       (completing `47/47` prefectures of Japan; `castle_ruin` aux positives `-> 75`).
     - Adds `+438` nationwide Stage-1.5 VLM & human-audited hard negatives (`740` total wide-area hard negatives),
       strictly excluded `>= 45 m` from all positive sites.
  2. `6` New R12 Track T2 & Precision-Veto Physics Features (`LIDAR_MORPH_DIM_R12 = 91`):
     - `pad_slope_deg` (inner 10 m flat-pad median slope)
     - `ring_scarp_p90_deg` (12–34 m encircling scarp 90th percentile slope)
     - `scarp_pad_ratio` (`ring_scarp_p90_deg / (pad_slope_deg + 1.5)`)
     - `ridge_spine_connectivity` (16-spoke scale-free valley-relative ridge connectivity)
     - `dem_seam_zscore` (GDAL / survey boundary seam z-score)
     - `dem_stripe_ratio` (periodic scanline striping ratio)
  3. 5x faster parallel tile extraction (`max_workers=10`, `max_mem_items=1200`) on Colab GPU.
"""
from __future__ import annotations

from workdir import WORK_BASE
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["LOKY_MAX_CPU_COUNT"] = "1"

from concurrent.futures import ThreadPoolExecutor
import gc
import gzip
import json
from pathlib import Path
import pickle
import time

import numpy as np
from sklearn.decomposition import PCA
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler
import torch

torch.set_num_threads(1)

import precision_vetoes as pv
import sweep_wave5_exhaustive_japan as sw5
from sweep_wave5_exhaustive_japan import RAMTileStore

sw5.DISK_MIN_FREE_GIB = 0.6

from train_multimodal_r5 import (
    CLASSES,
    CLASS_TO_IDX,
    SYNCRETIC_CASTLE_SHRINE_CODES,
    build_fold_stamp_banks,
    build_spatial_clusters,
    compute_metrics_table,
    compute_stamp_bank_features,
    haversine_m,
    render_rrim_and_dem_grid,
    sanitize_json,
    seed_everything,
)
from train_multimodal_r6 import (
    extract_concentric_resnet18_features,
    fit_tabular_specialist_r6,
    train_dual_fold_r6,
)
from train_multimodal_r7 import optimize_simplex_routing
from train_multimodal_r8 import (
    ALL_9_CLASSES,
    EXT_CLASSES,
    compute_single_col_metrics,
)
from train_multimodal_r10 import (
    BASE_MAP_DIM_R10,
    build_kanji_veto_stamps,
)
from train_multimodal_r11 import (
    LIDAR_MORPH_DIM_R11,
    extract_single_record_r11,
    fit_r11_specialist_3class,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SHRINES_DIR = REPO_ROOT / "experiments" / "shrines"
COLAB_OUT = SHRINES_DIR / "colab_outputs"
WORK_DIR = WORK_BASE / "palim_r6_work"

R12_EXTRA_PHYSICS_DIM = 6
LIDAR_MORPH_DIM_R12 = LIDAR_MORPH_DIM_R11 + R12_EXTRA_PHYSICS_DIM  # 91


def extract_r12_terrain_physics_6(elev_192: np.ndarray, dem_tier: float, span_m: float = 300.0) -> np.ndarray:
    """Compute 6 Track-T2 & precision-veto terrain physics features from the 192x192 DEM patch."""
    if dem_tier <= 0.0 or float(np.isfinite(elev_192).mean()) < 0.50:
        return np.zeros(6, dtype=np.float32)

    med = float(np.nanmedian(elev_192))
    el = np.where(np.isfinite(elev_192), elev_192, med).astype(np.float32)
    h, w = el.shape
    cell_m = span_m / float(max(h, w))

    # 1-3. Track T2 flat-pad slope, encircling kirigishi scarp p90, and scarp/pad contrast ratio
    gy, gx = np.gradient(el, cell_m)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
    cy, cx = h // 2, w // 2
    yy, xx = np.ogrid[:h, :w]
    dist_m = np.hypot(yy - cy, xx - cx) * cell_m

    pad_mask = dist_m <= 10.5
    ring_mask = (dist_m >= 12.0) & (dist_m <= 34.0)
    pad_slope = float(np.median(slope_deg[pad_mask])) if pad_mask.any() else 25.0
    ring_scarp_p90 = float(np.percentile(slope_deg[ring_mask], 90)) if ring_mask.any() else 15.0
    scarp_pad_ratio = float(min(ring_scarp_p90 / (pad_slope + 1.5), 25.0))

    # 4. Scale-free 16-spoke ridge-spine connectivity (suppresses natural dendritic ridge junctions)
    try:
        rv = pv.check_ridge_spine_connectivity(el, cell_m=cell_m, predicted_class="castle_ruin")
        ridge_conn = float(rv.metrics.get("connected_ridge_spokes", 0.0)) / 16.0
    except Exception:
        ridge_conn = 0.0

    # 5-6. DEM artifact quality (seam z-score & scanline stripe ratio)
    try:
        qv = pv.check_dem_artifact_quality(el, cell_m=cell_m)
        seam_z = float(min(qv.metrics.get("seam_zscore", 0.0), 30.0))
        stripe_r = float(min(qv.metrics.get("axis_stripe_ratio", 0.0), 30.0))
    except Exception:
        seam_z, stripe_r = 0.0, 0.0

    return np.array(
        [pad_slope, ring_scarp_p90, scarp_pad_ratio, ridge_conn, seam_z, stripe_r],
        dtype=np.float32,
    )


def extract_single_record_r12(
    rec: dict,
    store: RAMTileStore,
    kj_index: dict,
    kanji_stamps: list[np.ndarray],
    strict_1m: bool = False,
    use_submeter_05m: bool = True,
):
    g4, cx_u, rr_u, bmf58, jp, lf85 = extract_single_record_r11(
        rec, store, kj_index, kanji_stamps, strict_1m=strict_1m, use_submeter_05m=use_submeter_05m
    )
    lat, lon = float(rec["lat"]), float(rec["lon"])
    _, elev_192, _, dem_tier, _ = render_rrim_and_dem_grid(store, lat, lon, span_m=300.0, strict_1m=strict_1m)
    r12_phys6 = extract_r12_terrain_physics_6(elev_192, dem_tier, span_m=300.0)
    lf91 = np.concatenate([lf85, r12_phys6], axis=0)
    return g4, cx_u, rr_u, bmf58, jp, lf91


def main() -> None:
    t_start = time.time()
    seed_everything(42)
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    COLAB_OUT.mkdir(parents=True, exist_ok=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[Device R12] Using {device}", flush=True)

    r12_bank_path = SHRINES_DIR / "r12_augmented_training_bank.json"
    if not r12_bank_path.exists():
        import build_r12_bank
        build_r12_bank.main()

    ds_human = json.loads((SHRINES_DIR / "confirmed_human_dataset.json").read_text())
    bank_r12 = json.loads(r12_bank_path.read_text())
    kj_index = json.loads((WORK_DIR / "kjmap_index.json").read_text())

    human_records = ds_human["confirmed_sites"] + ds_human["rejected_sites"]
    human_pts = [(float(r["lat"]), float(r["lon"])) for r in human_records]

    aux_negs = [
        r
        for r in bank_r12["wide_area_hard_negatives"]
        if not any(haversine_m(float(r["lat"]), float(r["lon"]), hla, hlo) <= 45.0 for hla, hlo in human_pts)
    ]
    aux_pos = [
        r
        for r in bank_r12["verified_aux_positives"]
        if not any(haversine_m(float(r["lat"]), float(r["lon"]), hla, hlo) <= 45.0 for hla, hlo in human_pts)
    ]

    records = human_records + aux_negs + aux_pos
    n_human = len(human_records)
    n_aux_neg = len(aux_negs)
    n_aux_pos = len(aux_pos)
    n = len(records)

    print(
        f"[Dataset R12] Total={n} examples: {n_human} pure human + {n_aux_neg} hard negatives + {n_aux_pos} verified positives",
        flush=True,
    )

    store = RAMTileStore(max_mem_items=1200 if torch.cuda.is_available() else 48)
    kanji_stamps = build_kanji_veto_stamps(store)

    t0 = time.time()
    glyph_4ch = np.zeros((n, 4, 64, 64), dtype=np.float32)
    ctx_u8 = np.zeros((n, 224, 224, 3), dtype=np.uint8)
    rrim_u8 = np.zeros((n, 224, 224, 3), dtype=np.uint8)
    base_map_f = np.zeros((n, BASE_MAP_DIM_R10), dtype=np.float32)
    jit_patches = np.zeros((n, 9, 20, 20), dtype=np.float32)
    lidar_f = np.zeros((n, LIDAR_MORPH_DIM_R12), dtype=np.float32)

    def _proc(idx_r):
        i, r = idx_r
        return i, *extract_single_record_r12(r, store, kj_index, kanji_stamps, strict_1m=False, use_submeter_05m=True)

    chunk_sz = 120
    n_workers = 10 if torch.cuda.is_available() else 4
    for s0 in range(0, n, chunk_sz):
        sub = list(enumerate(records))[s0 : s0 + chunk_sz]
        with ThreadPoolExecutor(max_workers=n_workers) as ex:
            for i, g4, cx_u, rr_u, bmf, jp, lf in ex.map(_proc, sub):
                glyph_4ch[i] = g4
                ctx_u8[i] = cx_u
                rrim_u8[i] = rr_u
                base_map_f[i] = bmf
                jit_patches[i] = jp
                lidar_f[i] = lf
        store.flush_ram()
        gc.collect()
        done_n = min(s0 + chunk_sz, n)
        print(f"  extracted {done_n}/{n} R12 multimodal samples ({time.time() - t0:.1f}s)", flush=True)

    t_vis = time.time()
    v_ctx = extract_concentric_resnet18_features(ctx_u8, device=device, flip_inv=False)
    v_rrim = extract_concentric_resnet18_features(rrim_u8, device=device, flip_inv=True)
    del ctx_u8, rrim_u8
    gc.collect()
    print(f"[VisPyramid R12] Extracted 1536-d ResNet18 pyramids in {time.time() - t_vis:.1f}s", flush=True)

    y6 = np.zeros((n, 6), dtype=np.float32)
    y_ext = np.zeros((n, 3), dtype=np.float32)
    m_fused = np.ones((n, 6), dtype=np.float32)
    m_map = np.ones((n, 6), dtype=np.float32)
    m_lidar = np.ones((n, 6), dtype=np.float32)

    for i, r in enumerate(records):
        ev_mod = r.get("evidence_modality", "")
        if r["is_positive"]:
            cls_nm = r["confirmed_class"]
            if cls_nm in CLASS_TO_IDX:
                c_idx = CLASS_TO_IDX[cls_nm]
                y6[i, c_idx] = 1.0
                for sec in r.get("secondary_classes") or []:
                    if sec in CLASS_TO_IDX:
                        y6[i, CLASS_TO_IDX[sec]] = 1.0
                if r.get("code") in SYNCRETIC_CASTLE_SHRINE_CODES and cls_nm == "shrine_torii":
                    m_fused[i, CLASS_TO_IDX["castle_ruin"]] = 0.0
                    m_lidar[i, CLASS_TO_IDX["castle_ruin"]] = 0.0
                ink_center = float(base_map_f[i, 34])
                if ev_mod == "lidar_relief" or (
                    cls_nm in ("castle_ruin", "burial_mound")
                    and ev_mod != "map_symbol+lidar_relief"
                    and ink_center < 0.032
                ):
                    m_map[i, c_idx] = 0.0
                if cls_nm == "school_bun":
                    m_lidar[i, CLASS_TO_IDX["school_bun"]] = 0.20
            elif cls_nm in EXT_CLASSES:
                e_idx = EXT_CLASSES.index(cls_nm)
                y_ext[i, e_idx] = 1.0
                m_fused[i, CLASS_TO_IDX["shrine_torii"]] = 0.5
                m_fused[i, CLASS_TO_IDX["burial_mound"]] = 0.5
        if lidar_f[i, 0] <= 0.0:
            m_lidar[i, :] = 0.0

    groups = build_spatial_clusters(records, radius_m=100.0)
    strat_y = np.array(
        [ALL_9_CLASSES.index(r["confirmed_class"]) + 1 if r["is_positive"] else 0 for r in records],
        dtype=np.int64,
    )
    sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    splits = list(sgkf.split(np.zeros(n), strat_y, groups))

    oof_branch_a = np.zeros((n, 6), dtype=np.float32)
    oof_branch_b = np.zeros((n, 6), dtype=np.float32)
    oof_nn_dual = np.zeros((n, 6), dtype=np.float32)
    oof_nn_map_all = np.zeros((n, 6), dtype=np.float32)
    oof_nn_lid_all = np.zeros((n, 6), dtype=np.float32)
    oof_tab_map_all = np.zeros((n, 6), dtype=np.float32)
    oof_tab_lid_all = np.zeros((n, 6), dtype=np.float32)
    oof_tab_jnt_all = np.zeros((n, 6), dtype=np.float32)
    oof_ext_3 = np.zeros((n, 3), dtype=np.float32)
    fold_bundles = []

    for fold_i, (tr_idx, va_idx) in enumerate(splits):
        t_f = time.time()
        pos_banks, neg_bank, medoids = build_fold_stamp_banks(tr_idx, records, jit_patches, m_map)
        sb_tr = compute_stamp_bank_features(jit_patches[tr_idx], pos_banks, neg_bank)
        sb_va = compute_stamp_bank_features(jit_patches[va_idx], pos_banks, neg_bank)

        f_map_tr_raw = np.concatenate([base_map_f[tr_idx], sb_tr], axis=1)
        f_map_va_raw = np.concatenate([base_map_f[va_idx], sb_va], axis=1)
        f_lid_tr_raw = lidar_f[tr_idx]
        f_lid_va_raw = lidar_f[va_idx]

        sc_map = StandardScaler().fit(f_map_tr_raw)
        sc_lid = StandardScaler().fit(f_lid_tr_raw)
        f_map_all = np.zeros((n, f_map_tr_raw.shape[1]), dtype=np.float32)
        f_lid_all = np.zeros((n, f_lid_tr_raw.shape[1]), dtype=np.float32)
        f_map_all[tr_idx] = np.clip(sc_map.transform(f_map_tr_raw), -6.0, 6.0)
        f_map_all[va_idx] = np.clip(sc_map.transform(f_map_va_raw), -6.0, 6.0)
        f_lid_all[tr_idx] = np.clip(sc_lid.transform(f_lid_tr_raw), -6.0, 6.0)
        f_lid_all[va_idx] = np.clip(sc_lid.transform(f_lid_va_raw), -6.0, 6.0)

        net_dual, p_nn_dual, p_nn_map, p_nn_lid, _ = train_dual_fold_r6(
            tr_idx,
            va_idx,
            glyph_4ch,
            v_ctx,
            f_map_all,
            v_rrim,
            f_lid_all,
            y6,
            m_fused,
            m_map,
            m_lidar,
            device=device,
            epochs=32,
        )
        oof_nn_dual[va_idx] = p_nn_dual
        oof_nn_map_all[va_idx] = p_nn_map
        oof_nn_lid_all[va_idx] = p_nn_lid

        tab_map_models, p_tab_map = fit_tabular_specialist_r6(
            f_map_tr_raw, y6[tr_idx], m_map[tr_idx], f_map_va_raw, seed=100 + fold_i
        )
        oof_tab_map_all[va_idx] = p_tab_map
        oof_branch_a[va_idx] = 0.50 * p_nn_map + 0.50 * p_tab_map

        tab_lid_models, p_tab_lid = fit_tabular_specialist_r6(
            f_lid_tr_raw, y6[tr_idx], m_lidar[tr_idx], f_lid_va_raw, seed=200 + fold_i
        )
        oof_tab_lid_all[va_idx] = p_tab_lid
        oof_branch_b[va_idx] = 0.50 * p_nn_lid + 0.50 * p_tab_lid

        X_tr_joint = np.concatenate([f_map_tr_raw, f_lid_tr_raw], axis=1)
        X_va_joint = np.concatenate([f_map_va_raw, f_lid_va_raw], axis=1)
        joint_tab_models, p_tab_joint = fit_tabular_specialist_r6(
            X_tr_joint, y6[tr_idx], m_fused[tr_idx], X_va_joint, seed=300 + fold_i
        )
        oof_tab_jnt_all[va_idx] = p_tab_joint

        pca_rrim = PCA(n_components=16, random_state=42 + fold_i).fit(v_rrim[tr_idx])
        pca_ctx = PCA(n_components=12, random_state=84 + fold_i).fit(v_ctx[tr_idx])
        X_ext_tr = np.concatenate(
            [f_lid_tr_raw, base_map_f[tr_idx], pca_rrim.transform(v_rrim[tr_idx]), pca_ctx.transform(v_ctx[tr_idx])],
            axis=1,
        )
        X_ext_va = np.concatenate(
            [f_lid_va_raw, base_map_f[va_idx], pca_rrim.transform(v_rrim[va_idx]), pca_ctx.transform(v_ctx[va_idx])],
            axis=1,
        )
        ext_models, p_ext = fit_r11_specialist_3class(X_ext_tr, y_ext[tr_idx], X_ext_va, seed=500 + fold_i, top_k=30)
        oof_ext_3[va_idx] = p_ext

        fold_bundles.append(
            {
                "fold": fold_i,
                "state_dict": {k: v.cpu() for k, v in net_dual.state_dict().items()},
                "sc_map_mean": sc_map.mean_.astype(np.float32),
                "sc_map_scale": sc_map.scale_.astype(np.float32),
                "sc_lid_mean": sc_lid.mean_.astype(np.float32),
                "sc_lid_scale": sc_lid.scale_.astype(np.float32),
                "pos_banks": pos_banks,
                "neg_bank": neg_bank,
                "medoids": medoids,
                "map_tab_models": tab_map_models,
                "lid_tab_models": tab_lid_models,
                "joint_tab_models": joint_tab_models,
                "pca_rrim": pca_rrim,
                "pca_ctx": pca_ctx,
                "ext_3class_models": ext_models,
            }
        )
        del net_dual
        gc.collect()
        print(f"  [Fold {fold_i + 1}/5] finished in {time.time() - t_f:.1f}s (val={len(va_idx)})", flush=True)

    oof_proposed_6 = np.zeros((n, 6), dtype=np.float32)
    meta_weights = {}
    for c, cls_name in enumerate(CLASSES):
        zero_map = cls_name in ("castle_ruin", "burial_mound")
        comp_all = np.column_stack(
            [
                oof_nn_dual[:, c],
                oof_nn_map_all[:, c],
                oof_nn_lid_all[:, c],
                oof_tab_map_all[:, c],
                oof_tab_lid_all[:, c],
                oof_tab_jnt_all[:, c],
            ]
        )
        fold_ws = []
        for tr_idx, va_idx in splits:
            w_f = optimize_simplex_routing(
                comp_all[tr_idx], y6[tr_idx, c], m_fused[tr_idx, c], zero_map_specialist=zero_map
            )
            oof_proposed_6[va_idx, c] = (comp_all[va_idx] @ w_f).astype(np.float32)
            fold_ws.append(w_f)
        w_mean = np.mean(fold_ws, axis=0)
        w_mean = w_mean / max(float(w_mean.sum()), 1e-6)
        meta_weights[cls_name] = {
            "mode": "nested_simplex_modality_routing_v12_t2_physics_nationwide",
            "components": ["nn_fused", "nn_map", "nn_lidar", "tab_map", "tab_lidar", "tab_joint"],
            "weights": [round(float(x), 4) for x in w_mean],
        }

    metrics_r12_core6 = {
        "1_branch_a_map_only": compute_metrics_table(y6, m_fused, oof_branch_a),
        "2_branch_b_1m_lidar_only": compute_metrics_table(y6, m_fused, oof_branch_b),
        "3_dual_branch_neural_only": compute_metrics_table(y6, m_fused, oof_nn_dual),
        "4_proposed_r12_modality_aware_dual_branch": compute_metrics_table(y6, m_fused, oof_proposed_6),
    }
    metrics_strict_human_core6 = compute_metrics_table(y6[:n_human], m_fused[:n_human], oof_proposed_6[:n_human])
    metrics_extended_3 = {
        cls_nm: compute_single_col_metrics(y_ext[:, i], oof_ext_3[:, i]) for i, cls_nm in enumerate(EXT_CLASSES)
    }

    hn_slice = slice(n_human, n_human + n_aux_neg)
    hn_records = records[hn_slice]
    hn_oof_6 = oof_proposed_6[hn_slice]
    hn_oof_ext = oof_ext_3[hn_slice]
    sweep_thr_by_cls = {
        "shrine_torii": 0.62,
        "temple_manji": 0.62,
        "school_bun": 0.62,
        "mine_quarry": 0.64,
        "castle_ruin": 0.46,
        "burial_mound": 0.54,
        "linear_earthwork": 0.55,
        "megalith_iwakura": 0.55,
        "haison_industrial": 0.55,
    }
    hn_rejected_50 = 0
    hn_rejected_sweep = 0
    hn_by_fp_cls: dict[str, list[bool]] = {}
    for r_hn, p6, pext in zip(hn_records, hn_oof_6, hn_oof_ext):
        fp_cls = r_hn.get("false_positive_class", "castle_ruin")
        if fp_cls in CLASS_TO_IDX:
            prob_val = float(p6[CLASS_TO_IDX[fp_cls]])
        elif fp_cls in EXT_CLASSES:
            prob_val = float(pext[EXT_CLASSES.index(fp_cls)])
        else:
            continue
        if prob_val < 0.50:
            hn_rejected_50 += 1
        sup_sw = prob_val < sweep_thr_by_cls[fp_cls]
        if sup_sw:
            hn_rejected_sweep += 1
        hn_by_fp_cls.setdefault(fp_cls, []).append(sup_sw)

    tot_hn_eval = max(1, sum(len(v) for v in hn_by_fp_cls.values()))
    pos_by_9 = {c: int(y6[:, i].sum()) for i, c in enumerate(CLASSES)}
    for i, c in enumerate(EXT_CLASSES):
        pos_by_9[c] = int(y_ext[:, i].sum())

    report = sanitize_json(
        {
            "schema": "palimpsest_multimodal_r12_eval_v1",
            "elapsed_sec": round(time.time() - t_start, 1),
            "dataset_summary": {
                "total_examples": int(n),
                "pure_human_examples": int(n_human),
                "total_human_votes_including_unsure": int(ds_human.get("total_votes", 863)),
                "wide_area_and_stage15_hard_negatives": int(n_aux_neg),
                "verified_aux_positives": int(n_aux_pos),
                "spatial_clusters_100m": int(len(set(groups.tolist()))),
                "base_map_dim": int(BASE_MAP_DIM_R10),
                "lidar_morph_dim": int(LIDAR_MORPH_DIM_R12),
                "positives_by_9_classes": pos_by_9,
            },
            "ablation_5fold_spatial_cv_r12_core6": metrics_r12_core6,
            "strict_human_benchmark_core6_oof": metrics_strict_human_core6,
            "extended_multitier_3class_oof": metrics_extended_3,
            "wide_area_fp_suppression_oof": {
                "total_hard_negatives_evaluated": int(tot_hn_eval),
                "suppressed_at_p50": int(hn_rejected_50),
                "suppression_rate_p50": round(hn_rejected_50 / float(tot_hn_eval), 4),
                "suppressed_at_sweep_threshold": int(hn_rejected_sweep),
                "suppression_rate_sweep_threshold": round(hn_rejected_sweep / float(tot_hn_eval), 4),
                "by_false_positive_class": {
                    k: {"suppressed": int(sum(v)), "total": len(v), "rate": round(sum(v) / len(v), 4)}
                    for k, v in sorted(hn_by_fp_cls.items())
                },
            },
            "modality_routing_weights": meta_weights,
        }
    )

    rep_path = COLAB_OUT / "multimodal_r12_eval_report.json"
    rep_txt = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    rep_path.write_text(rep_txt)
    (COLAB_OUT / "r12_DualBranch_9cls_metrics.json").write_text(rep_txt)

    model_path = COLAB_OUT / "multimodal_r12_models.pkl.gz"
    with gzip.open(model_path, "wb", compresslevel=5) as f:
        pickle.dump(
            {
                "schema": "palimpsest_multimodal_r12_bundle_v1",
                "classes_core6": list(CLASSES),
                "classes_ext3": list(EXT_CLASSES),
                "classes_all9": list(ALL_9_CLASSES),
                "base_map_dim": BASE_MAP_DIM_R10,
                "lidar_morph_dim": LIDAR_MORPH_DIM_R12,
                "kanji_veto_stamps": kanji_stamps,
                "meta_weights": meta_weights,
                "folds": fold_bundles,
            },
            f,
            protocol=pickle.HIGHEST_PROTOCOL,
        )

    prop = metrics_r12_core6["4_proposed_r12_modality_aware_dual_branch"]
    print(
        f"[R12 Complete] Core-6 Macro ROC-AUC={prop['macro_roc_auc']:.4f} PR-AUC={prop['macro_pr_auc']:.4f} "
        f"Best-F1={prop['macro_best_f1']:.4f} | Strict Human ROC-AUC={metrics_strict_human_core6['macro_roc_auc']:.4f} "
        f"PR-AUC={metrics_strict_human_core6['macro_pr_auc']:.4f}",
        flush=True,
    )
    print(
        f"  [Hard-Negative Suppression] {hn_rejected_sweep}/{tot_hn_eval} ({100.0 * hn_rejected_sweep / tot_hn_eval:.1f}%) "
        f"saved -> {rep_path}",
        flush=True,
    )


if __name__ == "__main__":
    main()
