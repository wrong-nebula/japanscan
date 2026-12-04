"""Deterministic physics, DEM-quality, GIS-context, and geographic-prior veto suite.

Targets the dominant wide-area false-positive families observed across Waves 5-9 and pilot1:
  1. Anachronistic regional predictions (e.g., kofun burial mounds in Hokkaido, chashi in Honshu)
  2. DEM data artifacts (upsampled 5 m DEM ripples, LiDAR scanline striping, grid seams, 0.1 m stair-stepping)
  3. Natural 3-way dendritic ridge-junction knobs & continuous ridge spurs mistaken for mounds/castles
  4. Natural V-shaped dendritic drainage gullies (D8 hydrological thalweg) mistaken for holloways/haison
  5. Mapped GSI footpaths, forestry skid roads, rivers/floodplains via exact point-to-segment distance
  6. Historical aerial (1961-69 ort_old10) open-riverbed / gravel-floodplain continuity vetoes

All geometry and physics checks run purely in RAM (numpy + scipy) with zero disk I/O.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any

import numpy as np
from scipy.ndimage import gaussian_filter, laplace, uniform_filter


@dataclass
class VetoResult:
    passed: bool
    reasons: list[str] = field(default_factory=list)
    metrics: dict[str, float | int | str | bool] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "reasons": list(self.reasons),
            "metrics": dict(self.metrics),
        }


# ---------------------------------------------------------------------------
# 1. Geographic & Archaeological Prior Veto
# ---------------------------------------------------------------------------
def check_geographic_prior(
    lat: float,
    lon: float,
    predicted_class: str,
    prefecture: str | None = None,
    *,
    allow_jomon_ring: bool = False,
) -> VetoResult:
    """Reject geographically anachronistic class predictions."""
    cls = (predicted_class or "").strip().lower()
    pref = (prefecture or "").strip()
    reasons: list[str] = []
    is_hokkaido = pref == "北海道" or (lat >= 41.35 and lon >= 139.3)
    is_ryukyu = pref == "沖縄県" or lat <= 28.5

    if cls == "burial_mound" and not allow_jomon_ring:
        # Kofun burial mounds do not occur in Hokkaido (Tsugaru Strait boundary ~41.35 N);
        # Hokkaido circular earthworks (Jomon shuteibo) require an inverse bank-and-pit detector.
        if is_hokkaido:
            reasons.append("geo_prior:anachronistic_kofun_in_hokkaido")

    if cls in ("chashi", "ainu_chashi") and lat < 40.3:
        reasons.append("geo_prior:chashi_outside_hokkaido_northern_tohoku")

    if cls in ("gusuku", "ryukyu_gusuku") and lat > 29.5:
        reasons.append("geo_prior:gusuku_outside_ryukyu_amami")

    return VetoResult(
        passed=len(reasons) == 0,
        reasons=reasons,
        metrics={
            "lat": round(float(lat), 5),
            "lon": round(float(lon), 5),
            "is_hokkaido": bool(is_hokkaido),
            "is_ryukyu": bool(is_ryukyu),
        },
    )


# ---------------------------------------------------------------------------
# 2. DEM Artifact & Effective-Resolution Veto
# ---------------------------------------------------------------------------
def check_dem_artifact_quality(
    elev: np.ndarray,
    cell_m: float = 1.5625,
    *,
    min_d2_d1_ratio: float = 0.185,
    max_axis_stripe_ratio: float = 18.0,
    max_axis_spike_ratio: float = 14.0,
    max_seam_zscore: float = 12.0,
    max_quant_step_frac: float = 0.88,
) -> VetoResult:
    """Detect upsampled 5 m DEM ripples, periodic LiDAR scanline striping, full-tile grid seams, and 0.1 m stair-stepping."""
    z = np.asarray(elev, dtype=np.float64)
    if z.ndim != 2 or min(z.shape) < 32 or not np.isfinite(z).all():
        return VetoResult(False, ["dem_quality:invalid_or_small_grid"], {})

    ny, nx = z.shape
    # Work on interior core to avoid border padding effects
    m = max(4, min(ny, nx) // 10)
    core = z[m : ny - m, m : nx - m]

    # (a) Upsampled 5 m DEM sharpness ratio: d2/d1 (Laplacian RMS / Gradient RMS)
    # Calibrated on live GSI dem1a_png@z17: true 1 m tiles typically have d2/d1 >= 0.22;
    # bilinear-upsampled 5 m DEM tiles drop below 0.185.
    gy, gx = np.gradient(core, cell_m)
    g1 = np.hypot(gx, gy)
    d1_rms = float(np.sqrt(np.mean(g1 * g1)))
    lap = laplace(core) / (cell_m * cell_m)
    d2_rms = float(np.sqrt(np.mean(lap * lap)))
    d2_d1_ratio = d2_rms / (d1_rms + 1e-6) if d1_rms > 0.03 else 1.0

    # (b) Periodic 2D FFT scanline striping along horizontal (fx=0) or vertical (fy=0) axes.
    # Require BOTH elevated axial-to-diagonal power AND a narrow-band periodic spike (not smooth DC leakage).
    detr_full = z - gaussian_filter(z, sigma=max(2.0, 5.0 / cell_m))
    detr = detr_full[m : ny - m, m : nx - m]
    win = np.outer(np.hanning(detr.shape[0]), np.hanning(detr.shape[1]))
    spec = np.abs(np.fft.fftshift(np.fft.fft2(detr * win))) ** 2
    cy, cx = spec.shape[0] // 2, spec.shape[1] // 2
    yy, xx = np.mgrid[: spec.shape[0], : spec.shape[1]]
    rr = np.hypot(yy - cy, xx - cx)
    # High-frequency periodic striping band (exclude low-frequency slope/ridge trends rr < 12)
    band = (rr >= 12.0) & (rr <= min(cy, cx) * 0.85)
    axis_mask = band & ((np.abs(xx - cx) <= 1) | (np.abs(yy - cy) <= 1))
    diag_mask = band & (~axis_mask)
    axis_vals = spec[axis_mask] if np.any(axis_mask) else np.array([0.0])
    diag_p = float(np.mean(spec[diag_mask])) if np.any(diag_mask) else 1e-12
    axis_p = float(np.mean(axis_vals))
    axis_stripe_ratio = axis_p / (diag_p + 1e-12)
    axis_spike_ratio = float(np.max(axis_vals)) / (float(np.median(axis_vals)) + 1e-12)
    detr_std = float(np.std(detr))

    # (c) Full-width GDAL grid seam step detector:
    # A genuine tile-merge seam shifts >=75% of pixels across the ENTIRE row/col simultaneously in the same sign,
    # whereas a natural cliff/castle scarp only spans a localized segment of the patch.
    drow = np.diff(detr, axis=0)
    dcol = np.diff(detr, axis=1)
    row_step = np.abs(np.mean(drow, axis=1))
    col_step = np.abs(np.mean(dcol, axis=0))
    row_q25 = np.percentile(np.abs(drow), 25, axis=1)
    col_q25 = np.percentile(np.abs(dcol), 25, axis=0)
    r_idx = int(np.argmax(row_step))
    c_idx = int(np.argmax(col_step))
    r_med = float(np.median(row_step))
    r_mad = float(np.median(np.abs(row_step - r_med))) + 1e-4
    c_med = float(np.median(col_step))
    c_mad = float(np.median(np.abs(col_step - c_med))) + 1e-4
    r_z = float((row_step[r_idx] - r_med) / (1.4826 * r_mad))
    c_z = float((col_step[c_idx] - c_med) / (1.4826 * c_mad))
    if r_z >= c_z:
        seam_z, seam_jump_m, seam_q25_m = r_z, float(row_step[r_idx]), float(row_q25[r_idx])
    else:
        seam_z, seam_jump_m, seam_q25_m = c_z, float(col_step[c_idx]), float(col_q25[c_idx])

    # (d) 0.1 m vertical quantization / terrainRGB contour stair-stepping on sloped terrain
    frac_01 = np.abs((core * 10.0) - np.round(core * 10.0))
    quant_01_frac = float(np.mean(frac_01 < 0.03))
    sloped_terrain = d1_rms >= 0.08  # >= ~4.5 deg average slope

    reasons: list[str] = []
    if d1_rms >= 0.05 and d2_d1_ratio < min_d2_d1_ratio:
        reasons.append(f"dem_quality:upsampled_low_sharpness(d2_d1={d2_d1_ratio:.3f})")
    if detr_std >= 0.06 and axis_stripe_ratio > max_axis_stripe_ratio and axis_spike_ratio > max_axis_spike_ratio:
        reasons.append(f"dem_quality:scanline_striping(fft_axis={axis_stripe_ratio:.1f},spike={axis_spike_ratio:.1f})")
    if detr_std >= 0.08 and seam_jump_m >= 0.85 and seam_q25_m >= 0.65 and seam_z > max_seam_zscore:
        reasons.append(f"dem_quality:grid_seam_discontinuity(z={seam_z:.1f},step={seam_jump_m:.2f}m)")
    if sloped_terrain and quant_01_frac > max_quant_step_frac:
        reasons.append(f"dem_quality:vertical_quantization_01m(frac={quant_01_frac:.2f})")

    return VetoResult(
        passed=len(reasons) == 0,
        reasons=reasons,
        metrics={
            "d1_rms": round(d1_rms, 4),
            "d2_d1_ratio": round(d2_d1_ratio, 4),
            "axis_stripe_ratio": round(axis_stripe_ratio, 3),
            "axis_spike_ratio": round(axis_spike_ratio, 2),
            "seam_zscore": round(seam_z, 2),
            "seam_q25_m": round(seam_q25_m, 3),
            "quant_01_frac": round(quant_01_frac, 3),
        },
    )


# ---------------------------------------------------------------------------
# 3. Ridge-Spine Connectivity Veto (Natural 3-Way Ridge-Junction Knobs)
# ---------------------------------------------------------------------------
def check_ridge_spine_connectivity(
    elev: np.ndarray,
    cell_m: float = 1.5625,
    predicted_class: str = "burial_mound",
    *,
    inner_r_m: float = 16.0,
    outer_r_m: float = 85.0,
) -> VetoResult:
    """Distinguish isolated mounds/baileys from natural 2- or 3-way dendritic ridge-junction knobs.

    Traces 16 radial spokes from the center peak out to `outer_r_m`:
      - A ridge arm is 'connected' if elevation along the spoke never drops by more than `saddle_drop_m`
        below the peak (no isolating saddle/moat/horikiri trench) OR climbs higher within `outer_r_m`.
      - True isolated burial mounds (kofun) have 0 connected high-elevation ridge arms (or at most 1 gentle
        terrace edge with no higher upslope crest looming directly overhead).
      - True mountain castles (yamajiro) sit on ridges, so they are allowed connected ridge arms ONLY IF
        they show either a flattened kuruwa summit pad (pad_slope <= 10 deg) or an isolating horikiri notch.
    """
    z = np.asarray(elev, dtype=np.float64)
    ny, nx = z.shape
    cy, cx = ny // 2, nx // 2
    max_r_px = min(cy, cx) - 2
    eff_outer_m = min(outer_r_m, max_r_px * cell_m)
    if eff_outer_m < 40.0:
        return VetoResult(True, [], {"skipped": True})

    # Snap to local peak within +/- 8 m of center
    snap_px = max(2, int(round(8.0 / cell_m)))
    sub = z[cy - snap_px : cy + snap_px + 1, cx - snap_px : cx + snap_px + 1]
    dy, dx = np.unravel_index(int(np.argmax(sub)), sub.shape)
    py, px = cy - snap_px + int(dy), cx - snap_px + int(dx)
    z_pk = float(z[py, px])

    # Local pad slope (within 9 m radius of peak)
    gy, gx = np.gradient(gaussian_filter(z, 0.8), cell_m)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
    yy, xx = np.mgrid[:ny, :nx]
    rr_m = np.hypot((yy - py) * cell_m, (xx - px) * cell_m)
    pad_mask = rr_m <= 9.0
    pad_slope_deg = float(np.median(slope_deg[pad_mask])) if np.any(pad_mask) else 15.0

    # Trace 16 radial spokes from inner_r_m to eff_outer_m
    n_spokes = 16
    radii = np.linspace(inner_r_m, eff_outer_m, 28)
    min_drops = []
    max_rises = []
    for k in range(n_spokes):
        ang = 2.0 * math.pi * k / n_spokes
        ry = py + (radii / cell_m) * math.sin(ang)
        rx = px + (radii / cell_m) * math.cos(ang)
        iy = np.clip(np.round(ry).astype(int), 0, ny - 1)
        ix = np.clip(np.round(rx).astype(int), 0, nx - 1)
        prof = z[iy, ix]
        # Deepest drop along this spoke (valley depth or saddle depth)
        min_drop = float(z_pk - np.min(prof))
        max_rise = float(np.max(prof) - z_pk)
        min_drops.append(min_drop)
        max_rises.append(max_rise)

    # Scale-free ridge-arm test: compare each spoke's deepest drop against the surrounding valley depth (p75 drop)
    p75_drop = float(np.percentile(min_drops, 75))
    arm_connected = []
    for min_drop, max_rise in zip(min_drops, max_rises):
        # Connected ridge arm if:
        #   (a) elevation stays high in absolute terms (< 2.0 m drop), OR
        #   (b) rises >= 3.5 m higher without a deep >= 2.6 m isolating saddle, OR
        #   (c) relative ridge spine: spoke stays >= 4.5 m higher than the surrounding valley floor (p75_drop)
        #       and drops less than 42% as much as the surrounding valleys
        rel_ridge_arm = (p75_drop >= 9.0) and (p75_drop - min_drop >= 4.5) and (min_drop <= 0.42 * p75_drop)
        connected = (min_drop < 2.0) or (max_rise >= 3.5 and min_drop < 2.6) or rel_ridge_arm
        arm_connected.append(connected)

    # Count distinct angular clusters of connected ridge arms (wrap-around circular run count)
    n_conn_spokes = int(sum(arm_connected))
    arm_clusters = 0
    if n_conn_spokes == n_spokes:
        arm_clusters = 1
    elif n_conn_spokes > 0:
        for k in range(n_spokes):
            if arm_connected[k] and not arm_connected[(k - 1) % n_spokes]:
                arm_clusters += 1

    max_upslope_rise_m = float(max(max_rises))
    deepest_saddle_on_rising = float(
        min((d for d, r in zip(min_drops, max_rises) if r >= 3.5), default=99.0)
    )

    reasons: list[str] = []
    cls = (predicted_class or "").strip().lower()

    if cls == "burial_mound":
        # Natural 2- or 3-way ridge-junction knob: >= 2 distinct connected ridge arms AND steep sloped top
        if arm_clusters >= 2 and pad_slope_deg > 12.0:
            reasons.append(f"ridge_connectivity:multi_arm_ridge_junction(arms={arm_clusters},pad_deg={pad_slope_deg:.1f})")
        # Un-isolated slope shoulder: terrain climbs steeply (+8 m) within 85 m without a >= 1.8 m isolating saddle
        if max_upslope_rise_m >= 8.0 and deepest_saddle_on_rising < 1.8 and pad_slope_deg > 12.0:
            reasons.append(
                f"ridge_connectivity:attached_ridge_spur(upslope=+{max_upslope_rise_m:.1f}m,saddle={deepest_saddle_on_rising:.1f}m)"
            )
    elif cls == "castle_ruin":
        # Natural rounded summit knob on a 3-way ridge junction with NO flattened kuruwa pad
        if arm_clusters >= 3 and pad_slope_deg > 11.0:
            reasons.append(f"ridge_connectivity:unmodified_3way_ridge_knob(arms={arm_clusters},pad_deg={pad_slope_deg:.1f})")
    elif cls == "megalith_iwakura":
        # Smooth natural spur-end knoll (no steep tor pinnacle face)
        core_p95_slope = float(np.percentile(slope_deg[rr_m <= 18.0], 95))
        if core_p95_slope < 36.0:
            reasons.append(f"ridge_connectivity:smooth_knoll_not_rock_tor(p95_slope={core_p95_slope:.1f}deg)")

    return VetoResult(
        passed=len(reasons) == 0,
        reasons=reasons,
        metrics={
            "pad_slope_deg": round(pad_slope_deg, 2),
            "connected_ridge_spokes": n_conn_spokes,
            "connected_ridge_arms": arm_clusters,
            "max_upslope_rise_m": round(max_upslope_rise_m, 2),
            "min_saddle_on_rising_m": round(min(deepest_saddle_on_rising, 99.0), 2),
        },
    )


# ---------------------------------------------------------------------------
# 4. Hydrological D8 Thalweg Veto (Natural V-Stream Gullies vs Holloways)
# ---------------------------------------------------------------------------
def compute_d8_flow_accumulation(elev: np.ndarray) -> np.ndarray:
    """Fast vectorized D8 steepest-descent flow accumulation (cells draining through each pixel)."""
    z = gaussian_filter(np.asarray(elev, dtype=np.float64), sigma=0.7)
    ny, nx = z.shape
    # 8 neighbor offsets and distances
    offsets = [
        (-1, -1, math.sqrt(2.0)), (-1, 0, 1.0), (-1, 1, math.sqrt(2.0)),
        (0, -1, 1.0),                           (0, 1, 1.0),
        (1, -1, math.sqrt(2.0)),  (1, 0, 1.0),  (1, 1, math.sqrt(2.0)),
    ]
    best_slope = np.zeros((ny, nx), dtype=np.float64)
    rcv_r = np.full((ny, nx), -1, dtype=np.int32)
    rcv_c = np.full((ny, nx), -1, dtype=np.int32)

    rr, cc = np.mgrid[:ny, :nx]
    for dr, dc, dist in offsets:
        nr = np.clip(rr + dr, 0, ny - 1)
        nc = np.clip(cc + dc, 0, nx - 1)
        drop = (z - z[nr, nc]) / dist
        valid = ((rr + dr) >= 0) & ((rr + dr) < ny) & ((cc + dc) >= 0) & ((cc + dc) < nx)
        better = valid & (drop > best_slope)
        best_slope = np.where(better, drop, best_slope)
        rcv_r = np.where(better, nr, rcv_r)
        rcv_c = np.where(better, nc, rcv_c)

    # Topological accumulation sorted highest-to-lowest elevation
    acc = np.ones(ny * nx, dtype=np.float64)
    flat_rcv = np.where(rcv_r >= 0, rcv_r * nx + rcv_c, -1).ravel()
    order = np.argsort(-z.ravel())
    for idx in order:
        dst = int(flat_rcv[idx])
        if dst >= 0:
            acc[dst] += acc[idx]
    return acc.reshape(ny, nx)


def check_hydrological_thalweg(
    elev: np.ndarray,
    cell_m: float = 1.5625,
    *,
    center_radius_m: float = 12.0,
    max_thalweg_area_m2: float = 2800.0,
    max_center_to_median_ratio: float = 45.0,
) -> VetoResult:
    """Reject natural dendritic V-stream drainage gullies mistaken for holloways/linear earthworks/haison."""
    z = np.asarray(elev, dtype=np.float64)
    ny, nx = z.shape
    cy, cx = ny // 2, nx // 2
    acc = compute_d8_flow_accumulation(z)
    area_m2 = acc * (cell_m * cell_m)

    yy, xx = np.mgrid[:ny, :nx]
    rr_m = np.hypot((yy - cy) * cell_m, (xx - cx) * cell_m)
    core = rr_m <= center_radius_m
    outer = (rr_m > center_radius_m) & (rr_m <= min(cy, cx) * cell_m * 0.85)

    center_max_area = float(np.max(area_m2[core]))
    bg_med_area = float(np.median(area_m2[outer])) + 1e-6
    ratio = center_max_area / bg_med_area

    # Check if center is a concave valley floor (below its 35 m surrounding mean)
    local_mean = uniform_filter(z, size=max(5, int(round(35.0 / cell_m))))
    center_concavity_m = float(np.min(z[core] - local_mean[core]))

    reasons: list[str] = []
    if center_concavity_m < -0.65 and (
        center_max_area >= max_thalweg_area_m2 and ratio >= max_center_to_median_ratio
    ):
        reasons.append(
            f"hydro_thalweg:natural_drainage_gully(drain_area={center_max_area:.0f}m2,ratio={ratio:.1f}x,concav={center_concavity_m:.2f}m)"
        )

    return VetoResult(
        passed=len(reasons) == 0,
        reasons=reasons,
        metrics={
            "center_max_drain_m2": round(center_max_area, 1),
            "thalweg_ratio": round(ratio, 2),
            "center_concavity_m": round(center_concavity_m, 2),
        },
    )


# ---------------------------------------------------------------------------
# 5. Exact Point-to-Segment GIS Vector Veto (Fixes Vertex-Skipping Bug)
# ---------------------------------------------------------------------------
def _point_to_segment_dist_m(
    lat: float,
    lon: float,
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:
    """Exact planar metric distance from (lat, lon) to segment (lat1,lon1)-(lat2,lon2)."""
    cos_lat = math.cos(math.radians(lat))
    m_lat = 111320.0
    m_lon = 111320.0 * cos_lat
    ax, ay = (lon1 - lon) * m_lon, (lat1 - lat) * m_lat
    bx, by = (lon2 - lon) * m_lon, (lat2 - lat) * m_lat
    vx, vy = bx - ax, by - ay
    v2 = vx * vx + vy * vy
    if v2 <= 1e-12:
        return math.hypot(ax, ay)
    t = max(0.0, min(1.0, -(ax * vx + ay * vy) / v2))
    px, py = ax + t * vx, ay + t * vy
    return math.hypot(px, py)


def min_polyline_distance_m(
    lat: float,
    lon: float,
    polylines: list[list[tuple[float, float]]],
) -> float:
    """Minimum exact distance (m) from (lat, lon) to any segment in a list of [(lat, lon), ...] polylines."""
    best = 1e9
    for line in polylines:
        if len(line) == 1:
            d = _point_to_segment_dist_m(lat, lon, line[0][0], line[0][1], line[0][0], line[0][1])
            if d < best:
                best = d
            continue
        for i in range(len(line) - 1):
            d = _point_to_segment_dist_m(lat, lon, line[i][0], line[i][1], line[i + 1][0], line[i + 1][1])
            if d < best:
                best = d
    return best


def check_bvmap_segment_veto(
    lat: float,
    lon: float,
    *,
    road_lines: list[list[tuple[float, float]]] | None = None,
    trail_lines: list[list[tuple[float, float]]] | None = None,
    river_lines: list[list[tuple[float, float]]] | None = None,
    building_pts: list[tuple[float, float]] | None = None,
    predicted_class: str = "burial_mound",
    road_buf_m: float = 12.0,
    trail_buf_m: float = 8.0,
    river_buf_m: float = 10.0,
    building_buf_m: float = 18.0,
) -> VetoResult:
    """Exact point-to-segment distance check for direct center-reticle hits on modern roads, trails, rivers, and buildings."""
    d_road = min_polyline_distance_m(lat, lon, road_lines or [])
    d_trail = min_polyline_distance_m(lat, lon, trail_lines or [])
    d_river = min_polyline_distance_m(lat, lon, river_lines or [])
    d_bldg = min_polyline_distance_m(lat, lon, [[p] for p in (building_pts or [])])

    reasons: list[str] = []
    cls = (predicted_class or "").strip().lower()
    if d_road <= road_buf_m:
        reasons.append(f"bvmap_segment:modern_road_within_{d_road:.1f}m")
    # Footpaths/trails often create false trenches/ridges on linear/mound/megalith/haison tracks
    if cls in ("linear_earthwork", "burial_mound", "megalith_iwakura", "haison_industrial") and d_trail <= trail_buf_m:
        reasons.append(f"bvmap_segment:mapped_footpath_within_{d_trail:.1f}m")
    if cls in ("linear_earthwork", "haison_industrial", "burial_mound") and d_river <= river_buf_m:
        reasons.append(f"bvmap_segment:river_or_floodplain_within_{d_river:.1f}m")
    if d_bldg <= building_buf_m:
        reasons.append(f"bvmap_segment:modern_building_within_{d_bldg:.1f}m")

    return VetoResult(
        passed=len(reasons) == 0,
        reasons=reasons,
        metrics={
            "dist_road_seg_m": round(min(d_road, 9999.0), 1),
            "dist_trail_seg_m": round(min(d_trail, 9999.0), 1),
            "dist_river_seg_m": round(min(d_river, 9999.0), 1),
            "dist_bldg_m": round(min(d_bldg, 9999.0), 1),
        },
    )


# ---------------------------------------------------------------------------
# 6. Historical Aerial (1961-69 ort_old10) Floodplain / Modern Earthwork Veto
# ---------------------------------------------------------------------------
def check_historical_aerial_continuity(
    ort_old_rgb: np.ndarray | None,
    modern_rgb: np.ndarray | None = None,
    *,
    max_old_bright_frac: float = 0.58,
) -> VetoResult:
    """Flag sites that were bright open gravel riverbeds / floodplains / cleared lots in 1961-69 ort_old10."""
    if ort_old_rgb is None or ort_old_rgb.size == 0:
        return VetoResult(True, [], {"ort_old10_available": False})

    arr = np.asarray(ort_old_rgb, dtype=np.float32)
    if arr.ndim == 3:
        luma = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    else:
        luma = arr
    h, w = luma.shape
    core = luma[h // 4 : 3 * h // 4, w // 4 : 3 * w // 4]
    bright_frac = float(np.mean(core >= 192.0))
    mean_luma = float(np.mean(core))
    std_luma = float(np.std(core))

    reasons: list[str] = []
    # Open gravel riverbed / sandbar / concrete pad in 1961-69 aerial: very bright and uniform
    if bright_frac >= max_old_bright_frac and mean_luma >= 182.0:
        reasons.append(f"ort_old10:open_floodplain_or_cleared_1960s(bright={bright_frac:.2f},luma={mean_luma:.0f})")

    metrics: dict[str, float | int | str | bool] = {
        "ort_old10_available": True,
        "ort_old10_bright_frac": round(bright_frac, 3),
        "ort_old10_mean_luma": round(mean_luma, 1),
        "ort_old10_std_luma": round(std_luma, 1),
    }
    if modern_rgb is not None and modern_rgb.size > 0:
        m = np.asarray(modern_rgb, dtype=np.float32)
        if m.ndim == 3:
            g_exc = float(np.mean(m[:, :, 1] - 0.5 * (m[:, :, 0] + m[:, :, 2])))
            metrics["modern_green_excess"] = round(g_exc, 2)

    return VetoResult(passed=len(reasons) == 0, reasons=reasons, metrics=metrics)


# ---------------------------------------------------------------------------
# Unified Orchestrator
# ---------------------------------------------------------------------------
def evaluate_candidate_vetoes(
    *,
    lat: float,
    lon: float,
    predicted_class: str,
    prefecture: str | None = None,
    elev: np.ndarray | None = None,
    cell_m: float = 1.5625,
    road_lines: list[list[tuple[float, float]]] | None = None,
    trail_lines: list[list[tuple[float, float]]] | None = None,
    river_lines: list[list[tuple[float, float]]] | None = None,
    building_pts: list[tuple[float, float]] | None = None,
    ort_old_rgb: np.ndarray | None = None,
    modern_rgb: np.ndarray | None = None,
    allow_jomon_ring: bool = False,
) -> VetoResult:
    """Run all applicable deterministic vetoes for one candidate and aggregate reasons & metrics."""
    all_reasons: list[str] = []
    all_metrics: dict[str, float | int | str | bool] = {}
    cls = (predicted_class or "").strip().lower()

    def _merge(res: VetoResult) -> None:
        all_reasons.extend(res.reasons)
        all_metrics.update(res.metrics)

    _merge(check_geographic_prior(lat, lon, cls, prefecture=prefecture, allow_jomon_ring=allow_jomon_ring))

    if elev is not None:
        _merge(check_dem_artifact_quality(elev, cell_m=cell_m))
        if cls in ("burial_mound", "castle_ruin", "megalith_iwakura"):
            _merge(check_ridge_spine_connectivity(elev, cell_m=cell_m, predicted_class=cls))
        if cls in ("linear_earthwork", "haison_industrial"):
            _merge(check_hydrological_thalweg(elev, cell_m=cell_m))

    if any(x is not None for x in (road_lines, trail_lines, river_lines, building_pts)):
        _merge(
            check_bvmap_segment_veto(
                lat,
                lon,
                road_lines=road_lines,
                trail_lines=trail_lines,
                river_lines=river_lines,
                building_pts=building_pts,
                predicted_class=cls,
            )
        )

    if ort_old_rgb is not None:
        _merge(check_historical_aerial_continuity(ort_old_rgb, modern_rgb=modern_rgb))

    return VetoResult(passed=len(all_reasons) == 0, reasons=all_reasons, metrics=all_metrics)


# ---------------------------------------------------------------------------
# Standalone Zero-Disk Tile Store & Exact Multi-Subline MVT Parser
# (Zero torch / sklearn dependencies — runs identically on local Mac or Colab)
# ---------------------------------------------------------------------------
from io import BytesIO
import struct
import threading
import urllib.error
import urllib.request

from scipy.ndimage import distance_transform_edt

_TRAIL_FTCODES = {2701, 2702, 2703, 2704, 2711, 2712, 2713, 2714, 2721, 2722, 2731}
_ROAD_FTCODES = {2201, 2202, 2203, 2204, 2205}


def _lonlat_to_tile_f(lat: float, lon: float, z: int) -> tuple[float, float]:
    n = float(1 << z)
    xf = (lon + 180.0) / 360.0 * n
    yf = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n
    return xf, yf


def _tile_frac_to_lonlat(z: int, tx: int, ty: int, fx: float, fy: float) -> tuple[float, float]:
    n = float(1 << z)
    lon = (tx + fx) / n * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * (ty + fy) / n))))
    return lon, lat


def _read_varint(buf: bytes, pos: int) -> tuple[int, int]:
    res, shift = 0, 0
    while True:
        b = buf[pos]
        pos += 1
        res |= (b & 0x7F) << shift
        if not (b & 0x80):
            return res, pos
        shift += 7


def _iter_pb(buf: bytes):
    pos, end = 0, len(buf)
    while pos < end:
        tag, pos = _read_varint(buf, pos)
        fn, wt = tag >> 3, tag & 7
        if wt == 0:
            v, pos = _read_varint(buf, pos)
            yield fn, wt, v
        elif wt == 1:
            yield fn, wt, buf[pos : pos + 8]
            pos += 8
        elif wt == 2:
            ln, pos = _read_varint(buf, pos)
            yield fn, wt, buf[pos : pos + ln]
            pos += ln
        elif wt == 5:
            yield fn, wt, buf[pos : pos + 4]
            pos += 4
        else:
            break


def _pb_val(buf: bytes):
    for fn, _, v in _iter_pb(buf):
        if fn == 1:
            return v.decode("utf-8", "replace")
        if fn == 2:
            return struct.unpack("<f", v)[0]
        if fn == 3:
            return struct.unpack("<d", v)[0]
        if fn in (4, 5):
            return int(v)
        if fn == 6:
            return (v >> 1) ^ -(v & 1)
        if fn == 7:
            return bool(v)
    return None


def parse_mvt_sublines(data: bytes, keep_layers: set[str]) -> dict[str, list[dict]]:
    """Parse MVT vector tile preserving separate sublines on each MoveTo (no phantom chords)."""
    layers: dict[str, list[dict]] = {}
    for fn, _, lbuf in _iter_pb(data):
        if fn != 3:
            continue
        name, extent, keys, vals, raw_feats = "", 4096, [], [], []
        for lfn, _, lv in _iter_pb(lbuf):
            if lfn == 1:
                name = lv.decode("utf-8", "replace")
            elif lfn == 2:
                raw_feats.append(lv)
            elif lfn == 3:
                keys.append(lv.decode("utf-8", "replace"))
            elif lfn == 4:
                vals.append(_pb_val(lv))
            elif lfn == 5:
                extent = int(lv)
        if name not in keep_layers:
            continue
        feats = []
        for fbuf in raw_feats:
            tags, gtype, geom = [], 0, []
            for ffn, _, fv in _iter_pb(fbuf):
                if ffn == 2:
                    p = 0
                    while p < len(fv):
                        tv, p = _read_varint(fv, p)
                        tags.append(tv)
                elif ffn == 3:
                    gtype = int(fv)
                elif ffn == 4:
                    p = 0
                    while p < len(fv):
                        gv, p = _read_varint(fv, p)
                        geom.append(gv)
            props = {keys[tags[i]]: vals[tags[i + 1]] for i in range(0, len(tags) - 1, 2)}
            sublines: list[list[tuple[float, float]]] = []
            cur: list[tuple[float, float]] = []
            p, cx, cy = 0, 0, 0
            while p < len(geom):
                cmd_len = geom[p]
                p += 1
                cmd, cnt = cmd_len & 7, cmd_len >> 3
                if cmd == 1:  # MoveTo -> start a new subline
                    for _ in range(cnt):
                        if cur:
                            sublines.append(cur)
                        dx = (geom[p] >> 1) ^ -(geom[p] & 1)
                        dy = (geom[p + 1] >> 1) ^ -(geom[p + 1] & 1)
                        p += 2
                        cx += dx
                        cy += dy
                        cur = [(cx / extent, cy / extent)]
                elif cmd == 2:  # LineTo
                    for _ in range(cnt):
                        dx = (geom[p] >> 1) ^ -(geom[p] & 1)
                        dy = (geom[p + 1] >> 1) ^ -(geom[p + 1] & 1)
                        p += 2
                        cx += dx
                        cy += dy
                        cur.append((cx / extent, cy / extent))
                elif cmd == 7 and cur:  # ClosePath
                    cur.append(cur[0])
            if cur:
                sublines.append(cur)
            if sublines:
                feats.append({"gtype": gtype, "props": props, "sublines": sublines})
        layers[name] = feats
    return layers


class LightTileStore:
    """Thread-safe zero-disk in-memory tile fetcher for GSI DEM, MVT, and imagery tiles."""

    def __init__(self, max_items: int = 2400, timeout: float = 12.0):
        self._cache: dict[str, bytes | None] = {}
        self._lock = threading.Lock()
        self.max_items = max_items
        self.timeout = timeout
        self.http_requests = 0

    def fetch_bytes(self, url: str) -> bytes | None:
        with self._lock:
            if url in self._cache:
                return self._cache[url]
        raw: bytes | None = None
        for attempt in range(2):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "JapanScanResearch/1.0"})
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read()
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    raw = None
                    break
            except Exception:
                if attempt == 1:
                    raw = None
        with self._lock:
            self.http_requests += 1
            if len(self._cache) >= self.max_items:
                # Evict oldest ~25%
                for k in list(self._cache.keys())[: self.max_items // 4]:
                    self._cache.pop(k, None)
            self._cache[url] = raw
        return raw

    def crop_xyz_rgb(self, url_fn, lat: float, lon: float, z: int, out_px: int = 192) -> np.ndarray:
        from PIL import Image

        xf, yf = _lonlat_to_tile_f(lat, lon, z)
        tx0, ty0 = int(math.floor(xf)), int(math.floor(yf))
        px_c = (xf - tx0) * 256.0
        py_c = (yf - ty0) * 256.0
        half = out_px / 2.0
        x0, x1 = int(math.floor((px_c - half) / 256.0)), int(math.floor((px_c + half) / 256.0))
        y0, y1 = int(math.floor((py_c - half) / 256.0)), int(math.floor((py_c + half) / 256.0))
        W, H = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256
        mosaic = np.full((H, W, 3), 240, dtype=np.uint8)
        fetched = 0
        for dy in range(y0, y1 + 1):
            for dx in range(x0, x1 + 1):
                raw = self.fetch_bytes(url_fn(z, tx0 + dx, ty0 + dy))
                if raw:
                    try:
                        im = np.asarray(Image.open(BytesIO(raw)).convert("RGB"), dtype=np.uint8)
                        oy, ox = (dy - y0) * 256, (dx - x0) * 256
                        mosaic[oy : oy + 256, ox : ox + 256] = im[:256, :256]
                        fetched += 1
                    except Exception:
                        pass
        if fetched == 0:
            return np.zeros((out_px, out_px, 3), dtype=np.uint8)
        cx = int(round((0 - x0) * 256 + px_c))
        cy = int(round((0 - y0) * 256 + py_c))
        r0 = max(0, cy - out_px // 2)
        c0 = max(0, cx - out_px // 2)
        return mosaic[r0 : r0 + out_px, c0 : c0 + out_px]

    def fetch_dem1a_grid(self, lat: float, lon: float, span_m: float = 300.0, out_n: int = 192) -> tuple[np.ndarray | None, float]:
        """Fetch GSI 1 m dem1a_png@z17 mosaic centered on (lat, lon) and return (elev_m, coverage)."""
        from PIL import Image

        z = 17
        mpp = 156543.03392 * math.cos(math.radians(lat)) / (1 << z)
        raw_px = max(32, int(round(span_m / mpp)))
        xf, yf = _lonlat_to_tile_f(lat, lon, z)
        tx0, ty0 = int(math.floor(xf)), int(math.floor(yf))
        px_c, py_c = (xf - tx0) * 256.0, (yf - ty0) * 256.0
        half = raw_px / 2.0
        x0, x1 = int(math.floor((px_c - half) / 256.0)), int(math.floor((px_c + half) / 256.0))
        y0, y1 = int(math.floor((py_c - half) / 256.0)), int(math.floor((py_c + half) / 256.0))
        W, H = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256
        grid = np.full((H, W), np.nan, dtype=np.float64)
        for dy in range(y0, y1 + 1):
            for dx in range(x0, x1 + 1):
                url = f"https://cyberjapandata.gsi.go.jp/xyz/dem1a_png/{z}/{tx0 + dx}/{ty0 + dy}.png"
                raw = self.fetch_bytes(url)
                if not raw:
                    continue
                try:
                    rgb = np.asarray(Image.open(BytesIO(raw)).convert("RGB"), dtype=np.int32)
                    val = (rgb[:, :, 0] << 16) + (rgb[:, :, 1] << 8) + rgb[:, :, 2]
                    nodata = val == (1 << 23)
                    signed = np.where(val > (1 << 23), val - (1 << 24), val)
                    elev = np.where(nodata, np.nan, signed * 0.01)
                    oy, ox = (dy - y0) * 256, (dx - x0) * 256
                    grid[oy : oy + 256, ox : ox + 256] = elev[:256, :256]
                except Exception:
                    pass
        cx = int(round((0 - x0) * 256 + px_c))
        cy = int(round((0 - y0) * 256 + py_c))
        r0, c0 = max(0, cy - raw_px // 2), max(0, cx - raw_px // 2)
        crop = grid[r0 : r0 + raw_px, c0 : c0 + raw_px]
        if crop.size == 0:
            return None, 0.0
        valid = np.isfinite(crop)
        cov = float(np.mean(valid))
        if cov < 0.70:
            return None, cov
        if not np.all(valid):
            _, idx = distance_transform_edt(~valid, return_indices=True)
            crop = crop[idx[0], idx[1]]
        # Resize to out_n x out_n via bilinear PIL resample
        pil_f = Image.fromarray(crop.astype(np.float32), mode="F").resize((out_n, out_n), Image.Resampling.BILINEAR)
        return np.asarray(pil_f, dtype=np.float64), cov


def fetch_bvmap_segments_for_point(
    store: Any,
    lat: float,
    lon: float,
    z: int = 16,
) -> dict[str, list]:
    """Fetch z=16 GSI experimental_bvmap MVT tiles around (lat, lon) preserving exact sublines."""
    xf, yf = _lonlat_to_tile_f(lat, lon, z)
    tx0, ty0 = int(math.floor(xf)), int(math.floor(yf))
    road_lines: list[list[tuple[float, float]]] = []
    trail_lines: list[list[tuple[float, float]]] = []
    river_lines: list[list[tuple[float, float]]] = []
    building_pts: list[tuple[float, float]] = []

    want = {"road", "river", "waterarea", "coastline", "powerline", "building"}
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            tx, ty = tx0 + dx, ty0 + dy
            raw = store.fetch_bytes(f"https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/{z}/{tx}/{ty}.pbf")
            if not raw:
                continue
            try:
                layers = parse_mvt_sublines(raw, want)
            except Exception:
                continue
            for f in layers.get("road", []):
                ft = f.get("props", {}).get("ftCode")
                rd_ctg = f.get("props", {}).get("rdCtg")
                rnk_w = f.get("props", {}).get("rnkWidth")
                for sub in f.get("sublines", []):
                    if len(sub) < 2:
                        continue
                    poly = []
                    for fx, fy in sub:
                        lo, la = _tile_frac_to_lonlat(z, tx, ty, fx, fy)
                        poly.append((la, lo))
                    if ft in _TRAIL_FTCODES or rd_ctg == 3 or rnk_w == 0:
                        trail_lines.append(poly)
                    elif ft in _ROAD_FTCODES or rd_ctg in (0, 1, 2):
                        road_lines.append(poly)
                    else:
                        trail_lines.append(poly)
            for f in layers.get("powerline", []):
                for sub in f.get("sublines", []):
                    if len(sub) < 2:
                        continue
                    poly = []
                    for fx, fy in sub:
                        lo, la = _tile_frac_to_lonlat(z, tx, ty, fx, fy)
                        poly.append((la, lo))
                    road_lines.append(poly)
            for lyr_name in ("river", "waterarea", "coastline"):
                for f in layers.get(lyr_name, []):
                    for sub in f.get("sublines", []):
                        if len(sub) < 2:
                            continue
                        poly = []
                        for fx, fy in sub:
                            lo, la = _tile_frac_to_lonlat(z, tx, ty, fx, fy)
                            poly.append((la, lo))
                        river_lines.append(poly)
            for f in layers.get("building", []):
                subs = f.get("sublines", [])
                if subs and subs[0]:
                    fx, fy = subs[0][0]
                    lo, la = _tile_frac_to_lonlat(z, tx, ty, fx, fy)
                    building_pts.append((la, lo))

    return {
        "road_lines": road_lines,
        "trail_lines": trail_lines,
        "river_lines": river_lines,
        "building_pts": building_pts,
    }


def run_live_precision_vetoes(
    store: Any,
    lat: float,
    lon: float,
    predicted_class: str,
    prefecture: str | None = None,
    *,
    elev: np.ndarray | None = None,
    cell_m: float = 1.5625,
    check_bvmap: bool = True,
    check_ort_old10: bool = True,
    allow_jomon_ring: bool = False,
) -> VetoResult:
    """Run the full live veto stack using LightTileStore or RAMTileStore."""
    geo = check_geographic_prior(lat, lon, predicted_class, prefecture=prefecture, allow_jomon_ring=allow_jomon_ring)
    if not geo.passed:
        return geo

    if elev is None:
        if hasattr(store, "fetch_dem1a_grid"):
            elev_grid, cov = store.fetch_dem1a_grid(lat, lon, span_m=300.0, out_n=192)
            if elev_grid is not None and cov >= 0.85:
                elev = elev_grid
                cell_m = 300.0 / float(elev.shape[0])
        else:
            from sweep_wave5_exhaustive_japan import render_rrim_and_dem_grid
            _, elev_grid, _, tier, cov = render_rrim_and_dem_grid(store, lat, lon, span_m=300.0, strict_1m=True)
            if tier >= 0.9 and cov >= 0.85:
                elev = elev_grid
                cell_m = 300.0 / float(elev.shape[0])

    bv = fetch_bvmap_segments_for_point(store, lat, lon) if check_bvmap else {}
    ort_old = None
    if check_ort_old10:
        try:
            img = store.crop_xyz_rgb(
                lambda z, x, y: f"https://cyberjapandata.gsi.go.jp/xyz/ort_old10/{z}/{x}/{y}.png",
                lat,
                lon,
                16,
                96,
            )
            if img is not None and float(np.std(img)) > 2.0:
                ort_old = img
        except Exception:
            ort_old = None

    return evaluate_candidate_vetoes(
        lat=lat,
        lon=lon,
        predicted_class=predicted_class,
        prefecture=prefecture,
        elev=elev,
        cell_m=cell_m,
        road_lines=bv.get("road_lines"),
        trail_lines=bv.get("trail_lines"),
        river_lines=bv.get("river_lines"),
        building_pts=bv.get("building_pts"),
        ort_old_rgb=ort_old,
        allow_jomon_ring=allow_jomon_ring,
    )

