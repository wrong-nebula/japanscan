"""Track T2 (Steep 1 m Mountain Castles / Yamajiro) & Track T3 (Highland >550 m Terraces / Haison) detectors.

Wave 5's `scan_z15_cell` / `verify_mound_candidate` excluded:
  - Steep ground (local peak relief > 17.5 m)
  - Highland elevations (> 550 m, or > 380 m in Stage-2 verify)

This module lifts those two caps using slope-aware morphological filters tailored to:
  - `t2_steep_yamajiro_v1`: flat-topped summit/spur kuruwa baileys (`pad_slope <= 10.5 deg`) ringed by steep
    defensive kirigishi scarps (`scarp_p90 >= 22 deg`) and transverse ridge drops (`>= 3.0 m`), up to `1,000 m`.
  - `t3_highland_haison_v1`: abandoned mountain hamlet (haison) stepped house-pad terraces and highland mine
    benches (`500-1,500 m`), requiring multiple flat bench facets (`slope <= 9 deg`) carved into steeper
    mountain slopes (`bg_slope >= 14 deg`) with zero modern buildings.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter, uniform_filter


def _steep_bailey_peaks(elev: np.ndarray, cell_m: float) -> list[tuple[int, int, float, dict[str, float]]]:
    """Find flat-topped summit/spur platforms surrounded by steep scarps without a <=17.5 m relief cap."""
    z = np.asarray(elev, dtype=np.float64)
    ny, nx = z.shape
    z_sm = gaussian_filter(z, sigma=max(0.8, 1.8 / cell_m))
    gy, gx = np.gradient(z_sm, cell_m)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))

    # Local flat pad (r ~ 8 m) vs surrounding scarp ring (r ~ 24 m)
    pad_sz = max(5, int(round(14.0 / cell_m)))
    ring_sz = max(13, int(round(44.0 / cell_m)))
    pad_slope = uniform_filter(slope_deg, size=pad_sz)
    ring_slope = uniform_filter(slope_deg, size=ring_sz)

    # Local prominence over 55 m Gaussian baseline (summit / spur nose)
    prom = z_sm - gaussian_filter(z_sm, sigma=max(6.0, 26.0 / cell_m))

    # Flat summit pad embedded in steep terrain: high scarp contrast + positive prominence
    contrast = (ring_slope - 1.35 * pad_slope)
    score_map = np.where(
        (pad_slope <= 11.0) & (ring_slope >= 19.0) & (prom >= 2.2) & (prom <= 28.0),
        contrast * np.clip(prom / 6.0, 0.5, 2.2),
        0.0,
    )
    # Border exclusion
    b = max(16, int(round(36.0 / cell_m)))
    score_map[:b, :] = 0.0
    score_map[-b:, :] = 0.0
    score_map[:, :b] = 0.0
    score_map[:, -b:] = 0.0

    nms_sz = max(11, int(round(45.0 / cell_m)))
    is_pk = (score_map >= 12.0) & (score_map == maximum_filter(score_map, size=nms_sz))
    ys, xs = np.where(is_pk)
    hits = []
    for y, x in zip(ys.tolist(), xs.tolist()):
        sc = float(score_map[y, x])
        hits.append((
            y, x, sc,
            {
                "pad_slope_deg": round(float(pad_slope[y, x]), 2),
                "ring_slope_deg": round(float(ring_slope[y, x]), 2),
                "prom_m": round(float(prom[y, x]), 2),
                "elev_m": round(float(z[y, x]), 1),
            },
        ))
    hits.sort(key=lambda t: -t[2])
    return hits[:4]


def _highland_terrace_peaks(elev: np.ndarray, cell_m: float) -> list[tuple[int, int, float, dict[str, float]]]:
    """Find artificial flat bench/house-pad clusters carved into steep highland mountain slopes (>500 m)."""
    z = np.asarray(elev, dtype=np.float64)
    ny, nx = z.shape
    z_sm = gaussian_filter(z, sigma=max(0.7, 1.5 / cell_m))
    gy, gx = np.gradient(z_sm, cell_m)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))

    # Fraction of flat pixels (slope <= 9 deg) in a 40 m window embedded in steeper ambient mountain slope (>= 15 deg)
    flat_bin = (slope_deg <= 9.0).astype(np.float64)
    w_flat = max(9, int(round(36.0 / cell_m)))
    w_bg = max(25, int(round(110.0 / cell_m)))
    flat_frac = uniform_filter(flat_bin, size=w_flat)
    bg_slope = uniform_filter(slope_deg, size=w_bg)
    local_slope = uniform_filter(slope_deg, size=max(5, int(round(12.0 / cell_m))))

    # Cut-and-fill bench signature: localized flat pad (12-55% flat in 36m patch) on a >=15 deg hillside
    score_map = np.where(
        (z >= 450.0) & (z <= 1650.0)
        & (local_slope <= 9.5)
        & (bg_slope >= 15.0)
        & (flat_frac >= 0.14) & (flat_frac <= 0.62),
        (bg_slope - local_slope) * (0.5 + 2.0 * flat_frac),
        0.0,
    )
    b = max(16, int(round(36.0 / cell_m)))
    score_map[:b, :] = 0.0
    score_map[-b:, :] = 0.0
    score_map[:, :b] = 0.0
    score_map[:, -b:] = 0.0

    nms_sz = max(13, int(round(60.0 / cell_m)))
    is_pk = (score_map >= 14.0) & (score_map == maximum_filter(score_map, size=nms_sz))
    ys, xs = np.where(is_pk)
    hits = []
    for y, x in zip(ys.tolist(), xs.tolist()):
        sc = float(score_map[y, x])
        hits.append((
            y, x, sc,
            {
                "local_slope_deg": round(float(local_slope[y, x]), 2),
                "bg_slope_deg": round(float(bg_slope[y, x]), 2),
                "flat_frac_36m": round(float(flat_frac[y, x]), 3),
                "elev_m": round(float(z[y, x]), 1),
            },
        ))
    hits.sort(key=lambda t: -t[2])
    return hits[:4]


def _tile_px_to_lonlat(tx: int, ty: int, px: float, py: float, z: int) -> tuple[float, float]:
    n = float(1 << z)
    lon = (tx + px / 256.0) / n * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * (ty + py / 256.0) / n))))
    return lon, lat


def _haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def scan_z15_cell_t2_t3(
    store: Any,
    xy15: list[int],
    known_pts: list[tuple[float, float]],
    veto_pts: list[tuple[float, float]],
    mode: str = "t2_steep_yamajiro_v1",
) -> list[dict[str, Any]]:
    """Scan one z=15 cell (~1 km2) for T2 steep yamajiro baileys or T3 highland haison terraces."""
    tx15, ty15 = int(xy15[0]), int(xy15[1])
    el = store.fetch_dem_tile("dem1a_png", 15, tx15, ty15)
    if el is None:
        return []
    fin = np.isfinite(el)
    if float(fin.mean()) < 0.70:
        return []
    med = float(np.nanmedian(el))
    elev = np.where(fin, el, med).astype(np.float64)
    _, lat_c = _tile_px_to_lonlat(tx15, ty15, 128.0, 128.0, 15)
    tile_m = 156543.03392 * math.cos(math.radians(lat_c)) * 256.0 / (1 << 15)
    cell_m = tile_m / float(elev.shape[0])

    if mode == "t2_steep_yamajiro_v1":
        raw_hits = _steep_bailey_peaks(elev, cell_m)
        prior_cls = "castle_ruin"
    else:
        raw_hits = _highland_terrace_peaks(elev, cell_m)
        prior_cls = "haison_industrial"

    out: list[dict[str, Any]] = []
    for y, x, sc, meta in raw_hits:
        px = (x + 0.5) * 256.0 / float(elev.shape[1])
        py = (y + 0.5) * 256.0 / float(elev.shape[0])
        lo, la = _tile_px_to_lonlat(tx15, ty15, px, py, 15)
        if any(_haversine_m(la, lo, k[0], k[1]) < 95.0 for k in known_pts):
            continue
        if any(_haversine_m(la, lo, v[0], v[1]) < 70.0 for v in veto_pts):
            continue
        out.append({
            "lat": round(la, 6),
            "lon": round(lo, 6),
            "score": round(sc, 3),
            "prior_cls": prior_cls,
            "detector": mode,
            **meta,
        })
    return out


def verify_t2_t3_candidate(
    store: Any,
    p: dict[str, Any],
    kj_index: dict[str, Any],
    mode: str = "t2_steep_yamajiro_v1",
) -> dict[str, Any] | None:
    """1 m verification for Track T2 steep yamajiro or Track T3 highland terrace candidates."""
    from sweep_wave3_japan import pure_unbuilt_forest_ok
    from sweep_wave5_exhaustive_japan import lookup_kj_region, render_rrim_and_dem_grid

    la, lo = float(p["lat"]), float(p["lon"])
    ok_f, p90 = pure_unbuilt_forest_ok(store, la, lo)
    if not ok_f or p90 > 125.0:
        return None

    _, elev, wat, tier, cov = render_rrim_and_dem_grid(store, la, lo, span_m=300.0, strict_1m=True)
    if tier < 0.9 or cov < 0.88 or float(wat[80:112, 80:112].mean()) > 0.02:
        return None

    cell_m = 300.0 / float(elev.shape[0])
    gy, gx = np.gradient(gaussian_filter(elev, 0.8), cell_m)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
    yy, xx = np.mgrid[: elev.shape[0], : elev.shape[1]]
    rr_m = np.hypot((yy - 96) * cell_m, (xx - 96) * cell_m)

    pad_slope = float(np.median(slope_deg[rr_m <= 10.0]))
    ring_slope_p90 = float(np.percentile(slope_deg[(rr_m >= 14.0) & (rr_m <= 42.0)], 90))
    el_c = float(elev[96, 96])
    ring_med = float(np.median(elev[(rr_m >= 28.0) & (rr_m <= 55.0)]))
    prom = el_c - ring_med

    if mode == "t2_steep_yamajiro_v1":
        if not (25.0 <= el_c <= 1050.0):
            return None
        if not (pad_slope <= 10.2 and ring_slope_p90 >= 23.0 and prom >= 3.2):
            return None
        prior_cls = "castle_ruin"
        noun = "急峻尾根・樹林下山城主郭曲輪候補 (T2)"
    else:
        if not (450.0 <= el_c <= 1650.0):
            return None
        bg_slope = float(np.median(slope_deg[(rr_m >= 25.0) & (rr_m <= 85.0)]))
        flat_frac = float(np.mean(slope_deg[rr_m <= 28.0] <= 9.5))
        if not (pad_slope <= 9.5 and bg_slope >= 14.5 and 0.14 <= flat_frac <= 0.65):
            return None
        prior_cls = "haison_industrial"
        noun = "標高550m超・樹林下廃村石垣平場・坑口候補 (T3)"

    rf, ep = lookup_kj_region(kj_index, la, lo)
    hist_ov = "https://cyberjapandata.gsi.go.jp/xyz/std/{z}/{x}/{y}.png" if rf == "gsi_std" else None
    return {
        "lat": round(la, 6),
        "lon": round(lo, 6),
        "prior_cls": prior_cls,
        "detector": mode,
        "sub_tier": f"{mode}",
        "region_folder": rf,
        "epoch": ep,
        "hist_url_override": hist_ov,
        "desc_kind": noun,
        "score": round(float(p["score"]), 4),
        "elev_m": round(el_c, 1),
        "pad_slope_deg": round(pad_slope, 2),
        "ring_slope_p90_deg": round(ring_slope_p90, 2),
        "prominence_m": round(prom, 2),
        "dem1a_cov": round(float(cov), 3),
        "forest_p90": round(float(p90), 1),
    }
