#!/usr/bin/env python3
"""Generate publication-quality maps and evaluation graphs for README.md."""
from __future__ import annotations

import json
import math
import os
from collections import Counter
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mplconfig")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import numpy as np
import pyarrow.parquet as pq
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[2]
FIG_DIR = REPO_ROOT / "docs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Clean typography & crisp styling
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 0.9,
    "grid.color": "#e2e8f0",
    "grid.linewidth": 0.7,
    "savefig.facecolor": "white",
    "figure.facecolor": "white",
})

CLASS_META = {
    "temple_manji":      ("Temple (Manji)",        "#d97706", "o"),
    "burial_mound":      ("Burial Mound / Kofun",  "#0d9488", "D"),
    "shrine_torii":      ("Shrine (Torii)",        "#dc2626", "^"),
    "mine_quarry":       ("Mine / Quarry",         "#7c3aed", "s"),
    "castle_ruin":       ("Castle Ruin (Yamajiro)","#2563eb", "P"),
    "school_bun":        ("School (Bun)",          "#059669", "v"),
    "linear_earthwork":  ("Linear Earthwork",      "#be185d", "*"),
    "haison_industrial": ("Vanished Hamlet",       "#ea580c", "h"),
    "megalith_iwakura":  ("Megalith / Iwakura",    "#4f46e5", "X"),
}

PREF_EN = {
    "静岡県": "Shizuoka", "福岡県": "Fukuoka", "東京都": "Tokyo",
    "長崎県": "Nagasaki", "愛知県": "Aichi", "沖縄県": "Okinawa",
    "大阪府": "Osaka", "山形県": "Yamagata", "宮城県": "Miyagi",
    "島根県": "Shimane", "千葉県": "Chiba", "兵庫県": "Hyogo",
    "長野県": "Nagano", "香川県": "Kagawa", "山口県": "Yamaguchi",
    "岡山県": "Okayama", "福井県": "Fukui", "大分県": "Oita",
    "北海道": "Hokkaido", "群馬県": "Gunma", "埼玉県": "Saitama",
    "神奈川県": "Kanagawa", "広島県": "Hiroshima", "新潟県": "Niigata",
    "高知県": "Kochi", "京都府": "Kyoto", "鳥取県": "Tottori",
    "秋田県": "Akita", "鹿児島県": "Kagoshima", "福島県": "Fukushima",
    "青森県": "Aomori", "三重県": "Mie",
    "石川県": "Ishikawa", "山梨県": "Yamanashi", "滋賀県": "Shiga",
    "茨城県": "Ibaraki", "岩手県": "Iwate", "富山県": "Toyama",
    "奈良県": "Nara", "宮崎県": "Miyazaki", "熊本県": "Kumamoto",
    "徳島県": "Tokushima", "愛媛県": "Ehime", "岐阜県": "Gifu",
    "栃木県": "Tochigi", "佐賀県": "Saga", "和歌山県": "Wakayama",
}


def tile_to_latlon(x: np.ndarray, y: np.ndarray, z: int = 15):
    n = 2.0 ** z
    lon = (x + 0.5) / n * 360.0 - 180.0
    lat_rad = np.arctan(np.sinh(np.pi * (1.0 - 2.0 * (y + 0.5) / n)))
    lat = np.degrees(lat_rad)
    return lat, lon


def make_findings_map():
    tbl = pq.read_table(
        REPO_ROOT / "data/work/coverage/coverage_ledger.parquet",
        columns=["x15", "y15", "status"],
    )
    x15 = tbl["x15"].to_numpy()
    y15 = tbl["y15"].to_numpy()
    status = tbl["status"].to_pylist()
    lat, lon = tile_to_latlon(x15, y15, 15)

    is_scanned = np.array([s in ("scanned_1m_w5", "scanned_1m_cov") for s in status])
    is_todo_1m = np.array([s in ("todo_lowland_1m", "todo_highland_1m", "todo_05m_portal") for s in status])
    is_other = ~(is_scanned | is_todo_1m)

    cat = json.loads((REPO_ROOT / "data/output/historical_kyuhanzu_catalog.json").read_text())
    vc = cat["vanished_candidates"]

    fig = plt.figure(figsize=(14.5, 11.2), dpi=220)
    # Main map occupies full canvas with room for insets on left/bottom-right
    ax = fig.add_axes([0.04, 0.06, 0.93, 0.85])
    ax.set_facecolor("#eef4f9")

    # Filter main Honshu/Hokkaido/Kyushu/Shikoku bounding box
    main_mask = (lat >= 30.2) & (lat <= 45.7) & (lon >= 128.5) & (lon <= 146.2)

    def plot_basemap(a, mask, s_pt=0.35):
        m_oth = mask & is_other
        m_1m = mask & is_todo_1m
        m_sc = mask & is_scanned
        a.scatter(lon[m_oth], lat[m_oth], s=s_pt, c="#d7dee6", marker="s", linewidths=0, rasterized=True, zorder=1)
        a.scatter(lon[m_1m], lat[m_1m], s=s_pt, c="#c5d7e8", marker="s", linewidths=0, rasterized=True, zorder=2)
        a.scatter(lon[m_sc], lat[m_sc], s=s_pt, c="#6bb88a", marker="s", linewidths=0, alpha=0.85, rasterized=True, zorder=3)

    plot_basemap(ax, main_mask, s_pt=0.38)

    # Plot findings by class on main map
    counts = Counter(x["kind"] for x in vc)
    for kind, (label, color, marker) in CLASS_META.items():
        pts = [x for x in vc if x["kind"] == kind and x["lat"] >= 30.2]
        if not pts:
            continue
        plon = [p["lon"] for p in pts]
        plat = [p["lat"] for p in pts]
        sz = 72 if marker == "*" else 44
        ax.scatter(plon, plat, s=sz, c=color, marker=marker, edgecolors="white",
                   linewidths=0.65, zorder=6, alpha=0.95)

    # Region labels on main map
    for txt, lx, ly in [
        ("Hokkaido", 142.4, 43.3),
        ("Tohoku", 141.6, 39.2),
        ("Kanto", 140.2, 36.45),
        ("Chubu", 137.4, 36.4),
        ("Kansai", 135.4, 33.7),
        ("Chugoku", 132.4, 35.6),
        ("Shikoku", 133.9, 33.3),
        ("Kyushu", 131.7, 32.0),
    ]:
        ax.text(lx, ly, txt, fontsize=8.5, color="#475569", fontweight="bold",
                ha="center", va="center", zorder=4,
                bbox=dict(boxstyle="round,pad=0.18", fc="#ffffffcc", ec="none"))

    # Highlight boxes on main map for the 2 dense clusters
    shiz_box = (137.45, 34.55, 1.35, 0.75)   # x, y, w, h
    fuk_box  = (129.65, 33.05, 1.45, 1.00)
    for (bx, by, bw, bh), title_txt in [
        (shiz_box, "A"),
        (fuk_box, "B"),
    ]:
        rect = mpatches.Rectangle((bx, by), bw, bh, fill=False, ec="#0f172a", lw=1.2, ls="--", zorder=7)
        ax.add_patch(rect)
        ax.text(bx + bw + 0.08, by + bh, title_txt, fontsize=8.5, fontweight="bold", color="#0f172a",
                va="top", ha="left", zorder=8, bbox=dict(boxstyle="circle,pad=0.15", fc="#fef08a", ec="#0f172a", lw=0.7))

    ax.set_xlim(127.8, 146.5)
    ax.set_ylim(30.3, 45.7)
    ax.set_aspect(1.0 / math.cos(math.radians(37.5)))
    ax.set_xlabel("Longitude (°E)", fontsize=10, color="#334155")
    ax.set_ylabel("Latitude (°N)", fontsize=10, color="#334155")
    ax.grid(True, linestyle=":", alpha=0.55, color="#94a3b8")
    ax.tick_params(labelsize=9, colors="#475569")

    # Inset A: Shizuoka / Tokai cluster (bottom-right, clear of Chiba/Kanto)
    ax_shiz = fig.add_axes([0.635, 0.095, 0.315, 0.245])
    ax_shiz.set_facecolor("#eef4f9")
    m_shiz = (lon >= 137.45) & (lon <= 138.80) & (lat >= 34.55) & (lat <= 35.30)
    plot_basemap(ax_shiz, m_shiz, s_pt=3.2)
    for kind, (_, color, marker) in CLASS_META.items():
        pts = [x for x in vc if x["kind"] == kind and 137.45 <= x["lon"] <= 138.80 and 34.55 <= x["lat"] <= 35.30]
        if pts:
            ax_shiz.scatter([p["lon"] for p in pts], [p["lat"] for p in pts],
                            s=62 if marker == "*" else 42, c=color, marker=marker,
                            edgecolors="white", linewidths=0.65, zorder=6)
    ax_shiz.set_xlim(137.45, 138.80)
    ax_shiz.set_ylim(34.55, 35.30)
    ax_shiz.set_title("Inset A: Shizuoka & Enshu Cluster (n = 82)", fontsize=9.5, fontweight="bold", color="#0f172a", pad=4)
    ax_shiz.tick_params(labelsize=7.5, colors="#475569")
    ax_shiz.grid(True, linestyle=":", alpha=0.45)
    for sp in ax_shiz.spines.values():
        sp.set_edgecolor("#0f172a")
        sp.set_linewidth(1.1)

    # Inset B: Northern Kyushu / Chikuho cluster (mid-left, in open sea west of Honshu)
    ax_fuk = fig.add_axes([0.055, 0.445, 0.255, 0.215])
    ax_fuk.set_facecolor("#eef4f9")
    m_fuk = (lon >= 129.65) & (lon <= 131.10) & (lat >= 33.05) & (lat <= 34.05)
    plot_basemap(ax_fuk, m_fuk, s_pt=2.5)
    for kind, (_, color, marker) in CLASS_META.items():
        pts = [x for x in vc if x["kind"] == kind and 129.65 <= x["lon"] <= 131.10 and 33.05 <= x["lat"] <= 34.05]
        if pts:
            ax_fuk.scatter([p["lon"] for p in pts], [p["lat"] for p in pts],
                           s=68 if marker == "*" else 46, c=color, marker=marker,
                           edgecolors="white", linewidths=0.65, zorder=6)
    ax_fuk.set_xlim(129.65, 131.10)
    ax_fuk.set_ylim(33.05, 34.05)
    ax_fuk.set_title("Inset B: N. Kyushu / Chikuho (n = 33)", fontsize=9.5, fontweight="bold", color="#0f172a", pad=4)
    ax_fuk.tick_params(labelsize=7.5, colors="#475569")
    ax_fuk.grid(True, linestyle=":", alpha=0.45)
    for sp in ax_fuk.spines.values():
        sp.set_edgecolor("#0f172a")
        sp.set_linewidth(1.1)

    # Inset C: Okinawa / Ryukyu (lower-left, completely clear of Kyushu)
    ax_oki = fig.add_axes([0.055, 0.145, 0.165, 0.185])
    ax_oki.set_facecolor("#eef4f9")
    m_oki = (lon >= 127.4) & (lon <= 128.5) & (lat >= 26.0) & (lat <= 27.0)
    plot_basemap(ax_oki, m_oki, s_pt=2.8)
    for kind, (_, color, marker) in CLASS_META.items():
        pts = [x for x in vc if x["kind"] == kind and 25.8 <= x["lat"] <= 27.2]
        if pts:
            ax_oki.scatter([p["lon"] for p in pts], [p["lat"] for p in pts],
                           s=70, c=color, marker=marker, edgecolors="white", linewidths=0.7, zorder=6)
    ax_oki.set_xlim(127.45, 128.45)
    ax_oki.set_ylim(26.0, 26.95)
    ax_oki.set_title("Inset C: Okinawa (n = 3)", fontsize=8.8, fontweight="bold", color="#0f172a", pad=3)
    ax_oki.tick_params(labelsize=7, colors="#475569")
    ax_oki.grid(True, linestyle=":", alpha=0.45)
    for sp in ax_oki.spines.values():
        sp.set_edgecolor("#0f172a")
        sp.set_linewidth(1.0)

    cov_sum = json.loads((REPO_ROOT / "data/work/coverage/coverage_summary.json").read_text())
    bs_map = cov_sum["by_status"]
    scanned_km2 = bs_map["scanned_1m_w5"]["km2"] + bs_map["scanned_1m_cov"]["km2"]
    rem_1m_km2 = bs_map["todo_lowland_1m"]["km2"] + bs_map["todo_highland_1m"]["km2"] + bs_map["todo_05m_portal"]["km2"]
    n_sites = len(vc)
    n_prefs = len({x.get("prefecture") for x in vc if x.get("prefecture")})

    handles = [
        mpatches.Patch(fc="#6bb88a", ec="none", label=f"Scanned 1 m LiDAR forest ({scanned_km2:,.0f} km²)"),
        mpatches.Patch(fc="#c5d7e8", ec="none", label=f"Remaining 1 m / 0.5 m forest ({rem_1m_km2:,.0f} km²)"),
        mpatches.Patch(fc="#d7dee6", ec="none", label="5 m-only forest / non-forest land"),
    ]
    for kind, (label, color, marker) in CLASS_META.items():
        n = counts.get(kind, 0)
        handles.append(Line2D([0], [0], marker=marker, color="w", label=f"{label} ({n})",
                              markerfacecolor=color, markeredgecolor="white",
                              markersize=8 if marker != "*" else 10, markeredgewidth=0.6))

    leg = ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.012, 0.988),
                    fontsize=8.2, frameon=True, facecolor="#fffffff2", edgecolor="#cbd5e1",
                    title="Discovery Classes & Scan Footprint", title_fontsize=8.8,
                    ncol=2, columnspacing=1.0, handletextpad=0.5)
    leg.get_title().set_fontweight("bold")

    fig.suptitle(f"Japan Scan — Geographic Map of {n_sites} Verified Archaeological & Historical Discoveries",
                 fontsize=14.5, fontweight="bold", color="#0f172a", y=0.968)
    fig.text(0.5, 0.935,
             f"{n_sites} verified sites across {n_prefs} prefectures and 9 classes overlaid on the 399,422-cell national coverage ledger",
             ha="center", fontsize=10, color="#475569")

    out = FIG_DIR / "japan_findings_map.png"
    fig.savefig(out, dpi=220, metadata={"Software": ""})
    plt.close(fig)
    print("Wrote", out, f"({out.stat().st_size / 1e3:.0f} KB)")


def make_model_performance_graphs():
    reports = {}
    for r in (5, 6, 7, 8, 9, 10):
        p = REPO_ROOT / f"experiments/shrines/colab_outputs/multimodal_r{r}_eval_report.json"
        reports[r] = json.loads(p.read_text())

    r10 = reports[10]
    fig, axes = plt.subplots(2, 2, figsize=(15.4, 10.6), dpi=200)
    fig.subplots_adjust(left=0.12, right=0.97, top=0.88, bottom=0.09, wspace=0.46, hspace=0.42)

    # --- Panel A: R10 Per-Class Strict Human OOF (n=658) ---
    ax = axes[0, 0]
    per_cls = r10["strict_human_benchmark_core6_oof"]["per_class"]
    cls_order = ["mine_quarry", "school_bun", "shrine_torii", "temple_manji", "burial_mound", "castle_ruin"]
    labels = [f"{CLASS_META[c][0]}\n(n={per_cls[c]['positives']})" for c in cls_order]
    rocs = [per_cls[c]["roc_auc"] for c in cls_order]
    prs = [per_cls[c]["pr_auc"] for c in cls_order]
    f1s = [per_cls[c]["best_f1"] for c in cls_order]

    y = np.arange(len(cls_order))
    h = 0.26
    b1 = ax.barh(y - h, rocs, height=h, color="#2563eb", label="ROC-AUC (0.981)")
    b2 = ax.barh(y,     prs,  height=h, color="#0d9488", label="PR-AUC (0.893)")
    b3 = ax.barh(y + h, f1s,  height=h, color="#f59e0b", label="Best F1 (0.902)")
    for bars in (b1, b2, b3):
        for bar in bars:
            w = bar.get_width()
            ax.text(w + 0.008, bar.get_y() + bar.get_height() / 2, f"{w:.3f}",
                    va="center", ha="left", fontsize=7.5, color="#334155")
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8.4)
    ax.invert_yaxis()
    ax.set_xlim(0.50, 1.09)
    ax.set_xlabel("Out-of-Fold Score (5-Fold 100 m Spatial CV)", fontsize=9)
    ax.set_title("A. R10 Strict Human Benchmark by Class (n = 658)", fontsize=10.5, fontweight="bold", color="#0f172a", pad=8)
    ax.grid(axis="x", linestyle="--", alpha=0.6)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncol=3, fontsize=8, frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel B: Learned Modality Gate Weights (Map vs 1m LiDAR) ---
    ax = axes[0, 1]
    gates = r10["learned_modality_gate_map_weights_by_class"]
    g_order = ["shrine_torii", "school_bun", "mine_quarry", "temple_manji", "burial_mound", "castle_ruin"]
    g_labels = [CLASS_META[c][0] for c in g_order]
    map_w = np.array([gates[c] * 100.0 for c in g_order])
    lid_w = 100.0 - map_w
    yg = np.arange(len(g_order))
    ax.barh(yg, map_w, color="#ea580c", alpha=0.88, label="Branch A: 2D Historical Map Weight")
    ax.barh(yg, lid_w, left=map_w, color="#0284c7", alpha=0.88, label="Branch B: 1 m Bare-Earth LiDAR Weight")
    for i, (mw, lw) in enumerate(zip(map_w, lid_w)):
        if mw > 20:
            ax.text(mw / 2, i, f"{mw:.1f}% Map", va="center", ha="center", color="white", fontsize=8.2, fontweight="bold")
        if lw > 20:
            ax.text(mw + lw / 2, i, f"{lw:.1f}% LiDAR", va="center", ha="center", color="white", fontsize=8.2, fontweight="bold")
    ax.set_yticks(yg)
    ax.set_yticklabels(g_labels, fontsize=8.8)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Learned Modality Gate Share (%)", fontsize=9)
    ax.set_title("B. Learned Modality Routing (R10 Dual-Branch Gate)", fontsize=10.5, fontweight="bold", color="#0f172a", pad=8)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=8, frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel C: Active-Learning Progression R5 -> R10 ---
    ax = axes[1, 0]
    rounds = [5, 6, 7, 8, 9, 10]
    r_labels = [f"R{r}" for r in rounds]
    totals = [627, 692, 759, 921, 959, 982]
    hns = [0, 40, 83, 181, 214, 232]
    rocs_r = [0.9811, 0.9855, 0.9823, 0.9798, 0.9812, 0.9813]
    f1s_r  = [0.9031, 0.9014, 0.8890, 0.8806, 0.8812, 0.9021]
    fp_r   = [np.nan, 0.9000, 0.8313, 0.8508, 0.8925, 0.9181]

    x = np.arange(len(rounds))
    ax2 = ax.twinx()
    ax2.bar(x - 0.16, totals, width=0.30, color="#cbd5e1", alpha=0.75, label="Total Training Examples")
    ax2.bar(x + 0.16, hns, width=0.30, color="#fca5a5", alpha=0.80, label="QA Hard Negatives")
    ax2.set_ylabel("Dataset Size (Examples)", fontsize=9, color="#64748b")
    ax2.set_ylim(0, 1250)
    ax2.tick_params(axis="y", labelsize=8.5, colors="#64748b")
    ax2.spines["top"].set_visible(False)

    ax.set_zorder(ax2.get_zorder() + 1)
    ax.patch.set_visible(False)
    l1, = ax.plot(x, rocs_r, "-o", color="#2563eb", lw=2.2, ms=6, label="Human OOF Macro ROC-AUC")
    l2, = ax.plot(x, f1s_r,  "-s", color="#059669", lw=2.2, ms=5.5, label="Human OOF Macro Best-F1")
    l3, = ax.plot(x[1:], fp_r[1:], "--^", color="#dc2626", lw=2.2, ms=6, label="Wide-Area Hard-Neg Suppression")
    for xi, val in zip(x[1:], fp_r[1:]):
        ax.text(xi, val - 0.022 if xi != 5 else val + 0.012, f"{val*100:.1f}%",
                ha="center", fontsize=7.6, color="#b91c1c", fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(r_labels, fontsize=9.5, fontweight="bold")
    ax.set_ylim(0.76, 1.02)
    ax.set_ylabel("Score / Suppression Rate", fontsize=9, color="#0f172a")
    ax.set_title("C. Iterative Active-Learning Progression (R5 → R10)", fontsize=10.5, fontweight="bold", color="#0f172a", pad=8)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    ax.spines["top"].set_visible(False)

    h1, lb1 = ax.get_legend_handles_labels()
    h2, lb2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, lb1 + lb2, loc="lower left", fontsize=7.4, framealpha=0.94, ncol=2)

    # --- Panel D: R10 Ablation & Wide-Area Hard-Negative Suppression ---
    ax = axes[1, 1]
    fp_cls = r10["wide_area_fp_suppression_oof"]["by_false_positive_class"]
    fp_items = sorted(fp_cls.items(), key=lambda kv: (-kv[1]["total"], -kv[1]["rate"]))
    fp_names = [f"{CLASS_META[k][0]}\n({v['suppressed']}/{v['total']})" for k, v in fp_items]
    fp_rates = [v["rate"] * 100.0 for _, v in fp_items]
    fp_colors = [CLASS_META[k][1] for k, _ in fp_items]
    yf = np.arange(len(fp_items))
    bars = ax.barh(yf, fp_rates, color=fp_colors, alpha=0.88, height=0.65)
    ax.axvline(91.81, color="#0f172a", ls="--", lw=1.2, label="Overall: 213/232 (91.8%)")
    for bar, rate in zip(bars, fp_rates):
        ax.text(min(rate + 1.2, 101.2), bar.get_y() + bar.get_height() / 2, f"{rate:.1f}%",
                va="center", ha="left", fontsize=8, color="#1e293b", fontweight="bold")
    ax.set_yticks(yf)
    ax.set_yticklabels(fp_names, fontsize=8.2)
    ax.invert_yaxis()
    ax.set_xlim(0, 116)
    ax.set_xlabel("Out-of-Fold Hard-Negative Suppression (%)", fontsize=9)
    ax.set_title("D. R10 Wide-Area Hard-Negative Suppression (n = 232)", fontsize=10.5, fontweight="bold", color="#0f172a", pad=8)
    ax.grid(axis="x", linestyle="--", alpha=0.6)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.24), fontsize=8.5, frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.suptitle("Multimodal Detector Benchmarks, Modality Routing & Active Learning (R5–R10)",
                 fontsize=14, fontweight="bold", color="#0f172a", y=0.965)
    fig.text(0.5, 0.927,
             "5-fold 100 m spatially-grouped cross-validation · Branch A (58-D historical map) + Branch B (79-D 1 m LiDAR) · R10 ablation Macro ROC-AUC: 0.9672 vs Map-Only 0.9272 & LiDAR-Only 0.8601",
             ha="center", fontsize=9.2, color="#475569")

    out = FIG_DIR / "model_performance_r5_to_r10.png"
    fig.savefig(out, dpi=200, metadata={"Software": ""})
    plt.close(fig)
    print("Wrote", out, f"({out.stat().st_size / 1e3:.0f} KB)")


def make_coverage_and_findings_breakdown():
    cov = json.loads((REPO_ROOT / "data/work/coverage/coverage_summary.json").read_text())
    cat = json.loads((REPO_ROOT / "data/output/historical_kyuhanzu_catalog.json").read_text())
    vc = cat["vanished_candidates"]

    fig, axes = plt.subplots(1, 3, figsize=(16.4, 5.8), dpi=200)
    fig.subplots_adjust(left=0.145, right=0.975, top=0.82, bottom=0.14, wspace=0.45)

    # --- Panel A: Forest Coverage Breakdown (257,164 km²) ---
    ax = axes[0]
    bs = cov["by_status"]
    cov_rows = [
        ("Scanned: Wave 5 (1 m)",       bs["scanned_1m_w5"]["km2"],   "#15803d"),
        ("Scanned: Colab Shards (1 m)", bs["scanned_1m_cov"]["km2"],  "#22c55e"),
        ("T0: Lighter Forest 1 m",      bs["todo_lowland_1m"]["km2"], "#2563eb"),
        ("T3: Highland >550 m 1 m",     bs["todo_highland_1m"]["km2"],"#f59e0b"),
        ("T4: 0.5 m Open Portals",      bs["todo_05m_portal"]["km2"], "#7c3aed"),
        ("T5: 5 m DEM Only",            bs["todo_5m_only"]["km2"],    "#dc2626"),
    ]
    total_forest = cov["forest"]["km2"]
    y = np.arange(len(cov_rows))
    vals = [r[1] for r in cov_rows]
    cols = [r[2] for r in cov_rows]
    bars = ax.barh(y, vals, color=cols, alpha=0.88, height=0.64)
    for bar, v in zip(bars, vals):
        pct = v / total_forest * 100.0
        ax.text(v + 1200, bar.get_y() + bar.get_height() / 2, f"{v:,.0f} km² ({pct:.1f}%)",
                va="center", ha="left", fontsize=7.8, color="#1e293b", fontweight="bold")
    ax.set_yticks(y)
    ax.set_yticklabels([r[0] for r in cov_rows], fontsize=8.4)
    ax.invert_yaxis()
    ax.set_xlim(0, 98000)
    ax.set_xlabel("Forest Area (km²)", fontsize=9)
    ax.set_title("A. National Forest Ledger (257,164 km²)", fontsize=10, fontweight="bold", color="#0f172a", pad=8)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel B: 161 Verified Findings by Class ---
    ax = axes[1]
    cnt = Counter(x["kind"] for x in vc)
    cls_items = sorted(cnt.items(), key=lambda kv: -kv[1])
    y2 = np.arange(len(cls_items))
    v2 = [v for _, v in cls_items]
    c2 = [CLASS_META[k][1] for k, _ in cls_items]
    l2 = [CLASS_META[k][0] for k, _ in cls_items]
    bars = ax.barh(y2, v2, color=c2, alpha=0.90, height=0.66)
    for bar, v in zip(bars, v2):
        ax.text(v + 0.8, bar.get_y() + bar.get_height() / 2, f"{v}",
                va="center", ha="left", fontsize=8.2, color="#1e293b", fontweight="bold")
    ax.set_yticks(y2)
    ax.set_yticklabels(l2, fontsize=8.4)
    ax.invert_yaxis()
    ax.set_xlim(0, max(v2) + 10)
    n_sites = len(vc)
    ax.set_xlabel("Verified Sites", fontsize=9)
    ax.set_title(f"B. Verified Findings by Class (n = {n_sites})", fontsize=10, fontweight="bold", color="#0f172a", pad=8)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # --- Panel C: Top Prefectures by Verified Findings ---
    ax = axes[2]
    pcnt = Counter(x.get("prefecture", "Unknown") for x in vc)
    n_prefs = len(pcnt)
    top_p = pcnt.most_common(12)
    other_n = sum(v for _, v in pcnt.most_common()[12:])
    other_k = max(0, n_prefs - 12)
    p_rows = [(PREF_EN.get(k, k), v) for k, v in top_p] + ([(f"{other_k} Other Prefectures", other_n)] if other_k else [])
    y3 = np.arange(len(p_rows))
    v3 = [v for _, v in p_rows]
    c3 = ["#0f766e" if i < 2 else ("#3b82f6" if i < 12 else "#94a3b8") for i in range(len(p_rows))]
    bars = ax.barh(y3, v3, color=c3, alpha=0.88, height=0.68)
    for bar, v in zip(bars, v3):
        ax.text(v + 1.2, bar.get_y() + bar.get_height() / 2, f"{v}",
                va="center", ha="left", fontsize=8.0, color="#1e293b", fontweight="bold")
    ax.set_yticks(y3)
    ax.set_yticklabels([r[0] for r in p_rows], fontsize=8.3)
    ax.invert_yaxis()
    ax.set_xlim(0, 96)
    ax.set_xlabel("Verified Sites", fontsize=9)
    ax.set_title(f"C. Distribution Across {n_prefs} Prefectures", fontsize=10, fontweight="bold", color="#0f172a", pad=8)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    scanned_km2 = bs["scanned_1m_w5"]["km2"] + bs["scanned_1m_cov"]["km2"]
    scanned_pct = scanned_km2 / total_forest * 100.0
    fig.suptitle("National Scan Coverage & Verified Discovery Catalog Breakdown",
                 fontsize=13.8, fontweight="bold", color="#0f172a", y=0.96)
    fig.text(0.5, 0.895,
             f"{scanned_pct:.1f}% of Japan's forest scanned so far ({scanned_km2:,.0f} / {total_forest:,.0f} km²) · {n_sites} verified discoveries across {n_prefs} prefectures · 884 human ground-truth votes",
             ha="center", fontsize=9.4, color="#475569")

    out = FIG_DIR / "coverage_and_findings_breakdown.png"
    fig.savefig(out, dpi=200, metadata={"Software": ""})
    plt.close(fig)
    print("Wrote", out, f"({out.stat().st_size / 1e3:.0f} KB)")


def make_discovery_showcase():
    # Export crisp web-optimized individual discovery cards for the README gallery
    src_cards = Path(os.environ.get("PALIMPSEST_CARDS_DIR", str(REPO_ROOT / "viewer/public/cards")))
    chosen = [
        ("08_W4-041.png", "w4_041_chiba_moated_kofun.jpg"),
        ("02_W2-029.png", "w2_029_fukuoka_yamajiro_castle.jpg"),
        ("29_W7-002.png", "w7_002_tokyo_vanished_temple.jpg"),
        ("27_W6-003.png", "w6_003_hyogo_shoboji_temple.jpg"),
        ("31_W8-017.png", "w8_017_yamaguchi_sunken_mine_pits.jpg"),
        ("12_W3-030.png", "w3_030_nagasaki_coal_adit.jpg"),
        ("23_W5-004.png", "w5_004_miyagi_tiered_summit_shrine.jpg"),
        ("33_W8-019.png", "w8_019_kagawa_circular_kofun.jpg"),
    ]
    out_dir = FIG_DIR / "findings"
    out_dir.mkdir(parents=True, exist_ok=True)
    for src_name, dst_name in chosen:
        p = src_cards / src_name
        if not p.exists():
            print("Missing card:", p)
            continue
        im = Image.open(p).convert("RGB").resize((1440, 810), Image.Resampling.LANCZOS)
        out = out_dir / dst_name
        im.save(out, format="JPEG", quality=88, optimize=True, progressive=True)
        print("Wrote", out, f"({out.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    make_findings_map()
    make_model_performance_graphs()
    make_coverage_and_findings_breakdown()
    make_discovery_showcase()
