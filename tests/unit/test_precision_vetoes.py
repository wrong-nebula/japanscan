"""Unit tests for deterministic physics, DEM-quality, GIS-segment, and geographic precision vetoes."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

SHRINES_DIR = Path(__file__).resolve().parents[2] / "experiments" / "shrines"
if str(SHRINES_DIR) not in sys.path:
    sys.path.insert(0, str(SHRINES_DIR))

from precision_vetoes import (  # noqa: E402
    check_bvmap_segment_veto,
    check_dem_artifact_quality,
    check_geographic_prior,
    check_historical_aerial_continuity,
    check_hydrological_thalweg,
    check_ridge_spine_connectivity,
    evaluate_candidate_vetoes,
    min_polyline_distance_m,
)


def _grid(n: int = 192, cell_m: float = 1.5625):
    yy, xx = np.mgrid[:n, :n]
    cy, cx = n // 2, n // 2
    y_m = (yy - cy) * cell_m
    x_m = (xx - cx) * cell_m
    return x_m, y_m


def test_geographic_prior_rejects_hokkaido_kofun_and_keeps_honshu():
    # Hokkaido kofun -> rejected
    r_hk = check_geographic_prior(43.758, 141.790, "burial_mound")
    assert not r_hk.passed
    assert any("hokkaido" in s for s in r_hk.reasons)

    # Honshu kofun -> passed
    r_hon = check_geographic_prior(35.458, 140.115, "burial_mound", prefecture="千葉県")
    assert r_hon.passed

    # Jomon ring mode explicitly allowed in Hokkaido
    r_jomon = check_geographic_prior(43.0, 141.5, "burial_mound", allow_jomon_ring=True)
    assert r_jomon.passed

    # Chashi in Hokkaido -> passed; in Kyushu -> rejected
    assert check_geographic_prior(42.98, 144.39, "chashi").passed
    assert not check_geographic_prior(33.6, 130.5, "chashi").passed


def test_dem_artifact_quality_catches_striping_upsampling_and_quantization():
    rng = np.random.default_rng(42)
    x_m, y_m = _grid(192)
    # Realistic 1 m bare-earth terrain: hillslope + natural micro-roughness
    base = 100.0 + 0.22 * x_m + 6.0 * np.exp(-(x_m**2 + y_m**2) / (2 * 24.0**2))
    realistic = base + gaussian_filter(rng.normal(0, 0.35, base.shape), 0.7)
    assert check_dem_artifact_quality(realistic).passed

    # 1. Upsampled 5 m DEM (over-smoothed)
    upsampled = gaussian_filter(base, sigma=5.0)
    r_up = check_dem_artifact_quality(upsampled)
    assert not r_up.passed
    assert any("upsampled" in s for s in r_up.reasons)

    # 2. Horizontal LiDAR scanline striping
    yy = np.arange(192)[:, None]
    striped = realistic + 0.45 * np.sin(2.0 * np.pi * yy / 4.0)
    r_st = check_dem_artifact_quality(striped)
    assert not r_st.passed
    assert any("striping" in s for s in r_st.reasons)

    # 3. Single-column GDAL grid seam jump
    seamed = realistic.copy()
    seamed[:, 96:] += 1.8
    r_sm = check_dem_artifact_quality(seamed)
    assert not r_sm.passed
    assert any("seam" in s for s in r_sm.reasons)

    # 4. 0.1 m terrainRGB vertical quantization stair-stepping
    quant = np.round(realistic * 10.0) / 10.0
    r_q = check_dem_artifact_quality(quant)
    assert not r_q.passed
    assert any("quantization" in s for s in r_q.reasons)


def test_ridge_connectivity_passes_isolated_kofun_and_rejects_3way_ridge_knob():
    x_m, y_m = _grid(192)
    r_m = np.hypot(x_m, y_m)

    # True isolated circular kofun (+5.5 m dome on flat terrace)
    kofun = 50.0 + 5.5 * np.exp(-(r_m**2) / (2 * 18.0**2))
    assert check_ridge_spine_connectivity(kofun, predicted_class="burial_mound").passed

    # Natural 3-way dendritic ridge-junction knob (3 high ridge arms extending out to >85 m, sloped top)
    ang = np.arctan2(y_m, x_m)
    arm1 = np.exp(-((np.sin(ang - 0.2) * r_m) ** 2) / (2 * 14.0**2)) * (np.cos(ang - 0.2) > 0)
    arm2 = np.exp(-((np.sin(ang - 2.3) * r_m) ** 2) / (2 * 14.0**2)) * (np.cos(ang - 2.3) > 0)
    arm3 = np.exp(-((np.sin(ang + 2.0) * r_m) ** 2) / (2 * 14.0**2)) * (np.cos(ang + 2.0) > 0)
    ridge_knob = 40.0 + 18.0 * np.maximum.reduce([arm1, arm2, arm3]) + 5.0 * np.exp(-(r_m**2) / (2 * 15.0**2))
    # Add natural steep top slope (>11 deg)
    ridge_knob += 0.24 * np.abs(x_m - 2.0) * np.exp(-(r_m**2) / (2 * 16.0**2))
    res_mound = check_ridge_spine_connectivity(ridge_knob, predicted_class="burial_mound")
    assert not res_mound.passed
    assert res_mound.metrics["connected_ridge_arms"] >= 2

    # Flattened yamajiro castle bailey on a 3-way ridge SHOULD PASS (raised flat kuruwa summit pad <= 10 deg)
    bailey = ridge_knob.copy()
    flat_level = float(np.percentile(bailey[r_m <= 12.0], 95)) + 0.5
    bailey = np.where(r_m <= 13.0, flat_level, bailey)
    bailey = gaussian_filter(bailey, 0.7)
    assert check_ridge_spine_connectivity(bailey, predicted_class="castle_ruin").passed


def test_hydrological_thalweg_rejects_natural_v_gully_and_passes_ridge_holloway():
    x_m, y_m = _grid(192)
    # Natural dendritic V-valley draining straight through center (x=0), sloping down in +y
    v_gully = 120.0 - 0.12 * y_m + 0.35 * np.abs(x_m)
    r_gully = check_hydrological_thalweg(v_gully)
    assert not r_gully.passed
    assert any("natural_drainage_gully" in s for s in r_gully.reasons)

    # Artificial holloway saddle-cut crossing perpendicular across a convex ridge (small local catchment)
    ridge_holloway = 120.0 - 0.08 * (y_m**2) / 50.0 - 1.4 * np.exp(-(x_m**2) / (2 * 4.0**2))
    r_hol = check_hydrological_thalweg(ridge_holloway)
    assert r_hol.passed


def test_bvmap_exact_segment_distance_catches_midpoint_between_sparse_vertices():
    # Straight trail with only 2 vertices 200 m apart; candidate sits dead-center on the line!
    p1 = (35.0000, 138.0000)
    p2 = (35.0000, 138.0022)  # ~200 m East
    mid = (35.0000, 138.0011)
    d = min_polyline_distance_m(mid[0], mid[1], [[p1, p2]])
    assert d < 0.5  # exact segment distance ~0 m, even though nearest vertex is ~100 m away!

    res = check_bvmap_segment_veto(
        mid[0], mid[1], trail_lines=[[p1, p2]], predicted_class="linear_earthwork"
    )
    assert not res.passed
    assert any("footpath" in s for s in res.reasons)


def test_historical_aerial_catches_1960s_open_riverbed():
    # Bright uniform gravel floodplain in 1961-69 ort_old10
    bright_riverbed = np.full((96, 96, 3), 205, dtype=np.uint8)
    r_bed = check_historical_aerial_continuity(bright_riverbed)
    assert not r_bed.passed

    # Dark forested mountain slope in 1961-69 ort_old10
    dark_forest = np.full((96, 96, 3), 75, dtype=np.uint8)
    assert check_historical_aerial_continuity(dark_forest).passed


def test_unified_orchestrator_end_to_end():
    rng = np.random.default_rng(7)
    x_m, y_m = _grid(192)
    r_m = np.hypot(x_m, y_m)
    kofun = 60.0 + 5.0 * np.exp(-(r_m**2) / (2 * 18.0**2)) + gaussian_filter(rng.normal(0, 0.25, x_m.shape), 0.7)

    ok = evaluate_candidate_vetoes(
        lat=35.458,
        lon=140.115,
        predicted_class="burial_mound",
        prefecture="千葉県",
        elev=kofun,
        road_lines=[[(35.462, 140.110), (35.462, 140.120)]],
        ort_old_rgb=np.full((96, 96, 3), 70, dtype=np.uint8),
    )
    assert ok.passed, f"Expected clean kofun to pass, got {ok.reasons}"
