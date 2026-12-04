# Japan Scan — Nationwide Historical Cartography & Bare-Earth LiDAR Discovery Pipeline

Private research repository containing the Japan-wide archaeological and historical-site discovery pipeline, methodology, exact-coordinate catalogs, human ground-truth labels, national coverage ledger, research synthesis dossiers, and interactive review tools.

> **Coordinate notice:** This private repository retains exact site coordinates for internal QA and field verification. Use `viewer/publish/round_public_coords.py` and `viewer/publish/redact_code_coords.py` before exporting any data or scripts to a public mirror.

---

## Map of Verified Findings

![Geographic Map of 161 Verified Archaeological & Historical Discoveries Across Japan](docs/figures/japan_findings_map.png)

*`161` double-QA-verified vanished and sub-canopy sites across `24` prefectures and `9` classes overlaid on the `399,422`-cell national coverage ledger (`55,418 km²` scanned at `1 m` bare-earth LiDAR so far, with zoomed insets for Shizuoka/Enshū, Northern Kyūshū/Chikuhō, and Okinawa).*

---

## Selected Multimodal Discoveries

Each verified candidate fuses `1 m` bare-earth airborne LiDAR shaded relief / Red Relief (`dem1a_png@z17`), modern canopy orthophotos (`seamlessphoto`), and pre-war Imperial Land Survey maps (`ktgis.net/kjmapw`) or modern GSI topos:

![Selected Multimodal Discoveries Showcase](docs/figures/discoveries_showcase.jpg)

| Card | Region | Class | Visual Evidence |
|---|---|---|---|
| **Top-Left (`MM6-040`)** | Miyawaka, Fukuoka | Pre-war Coal Mine (`⚒`) | Twin V-notched inclined adit portals preserved under a narrow forest buffer next to golf fairways, matching pre-war `⚒` map glyphs. |
| **Top-Right (`W3-003`)** | Yamagata, Yamagata | Mountain Castle (`⛫`) | Flat-topped Sengoku *kuruwa* bailey and scarp completely unprinted on Meiji maps, crisp beneath dense canopy in `1 m` bare-earth LiDAR. |
| **Bottom-Left (`W8-001`)** | Gosen, Niigata | Vanished Shrine (`⛩`) | Ridge-spur earthen platform beneath mature conifer canopy matching a Meiji/Taishō `⛩` torii symbol absent from modern maps. |
| **Bottom-Right (`W8-019`)** | Takamatsu, Kagawa | Burial Mound (`∴`) | Unmapped `+6.8 m` concentric circular *kofun* dome hidden under forest canopy, absent from modern GSI topographic sheets. |

---

## Method & Pipeline Architecture

```mermaid
flowchart LR
    A["Historical Maps<br/>kjmapw 2man/00/01/02<br/>1880s Kanto_Rapid@z17"] --> B["Branch A: 58-D Glyph<br/>& Toponym Features<br/>+ Surya 2.5 RTL OCR"]
    C["Bare-Earth LiDAR<br/>GSI dem1a_png@z17 (1 m)<br/>0.5 m Open Portals"] --> D["Branch B: 79-D Chiba<br/>Red Relief & Morphology<br/>(Openness, Top-Hat, Slope)"]
    E["Historical & Modern Aerials<br/>ort_USA10 (1945) · ort_old10 (1961)<br/>seamlessphoto · GSI/OSM Veto"] --> F["Modality-Routed<br/>Dual-Branch R10 Detector<br/>(9 Classes)"]
    B --> F
    D --> F
    F --> G["Stage-1 Automated Funnel<br/>& Multi-Panel Contact Sheets"]
    G --> H["Stage-2 Human Visual QA<br/>(symbol_labeler_r6.html)"]
    H -->|PASS| I["Verified Exact-Coord Catalog<br/>(161 Sites, 24 Prefectures)"]
    H -->|FAIL| J["Hard-Negative Bank<br/>(232 Wide-Area Rejects)"]
    J -.->|Active Learning R5→R11| F
```

1. **Modality-Aware Dual-Branch Detection (`experiments/shrines/train_multimodal_r5..r11.py`)**
   - **Branch A (2D Cartographic Glyphs, 58-D):** Pre-war Imperial Land Survey sheets (`ktgis.net/kjmapw`, `1880–86` NARO `Kanto_Rapid@z17`) for printed cultural symbols (`⛩ shrine_torii`, `卍 temple_manji`, `文 school_bun`, `⚒ mine_quarry`).
   - **Branch B (`1 m` Bare-Earth LiDAR Morphology, 79-D):** GSI `dem1a_png@z17` and `0.5 m` open-LiDAR portals (`lidar_submeter_05m.py`) rendered with Chiba Red Relief (`赤色立体地図`: multi-scale 8-direction topographic openness + slope saturation) for terrain-bearing classes (`⛫ castle_ruin`, `∴ burial_mound`, `linear_earthwork`, `megalith_iwakura`, `haison_industrial`), cross-checked against modern GSI/OSM catalogs to isolate vanished or unrecorded sites.
   - **Toponym OCR & Kanji-Stroke Veto (`experiments/shrines/surya_map_ocr.py`):** `datalab-to/surya-ocr-2.5` with pre-1945 right-to-left (`右書き`) normalization suppresses kanji-stroke false positives (`夂`-radical characters mistaken for `⚒`) and extracts historical toponyms.
   - **Strict Human Ground Truth + Separated Hard-Negative Banks:** `confirmed_human_dataset.json` holds `863` strictly human-voted sites (`658` non-unsure examples). Wide-area visual-QA rejects (`232` in R10 + `42` from Wave 9 for R11) are kept in separate augmented training banks (`r6..r10_augmented_training_bank.json`, `wave9_hard_negatives_r1.json`).

---

## Model Benchmarks & Active-Learning Progression (R5 → R10)

![Multimodal Detector Benchmarks, Modality Routing & Active Learning (R5–R10)](docs/figures/model_performance_r5_to_r10.png)

Evaluated with **5-fold `100 m` spatially-grouped cross-validation** (`982` examples across `911` clusters in `experiments/shrines/colab_outputs/multimodal_r10_eval_report.json`):
- **Strict human-only OOF (`n = 658`):** Macro **ROC-AUC `0.9813`** · Macro **PR-AUC `0.8926`** · Macro **Best-F1 `0.9021`**
- **R10 Modality Ablation (full 982-example 5-fold CV):** Proposed Modality-Routed Dual-Branch achieves **`0.9672` ROC-AUC / `0.8301` PR-AUC**, outperforming Branch A Map-Only (`0.9272` / `0.6536`), Branch B `1 m` LiDAR-Only (`0.8601` / `0.4744`), and Neural-Only Fusion (`0.9547` / `0.8216`).
- **Learned Modality Gate:** Automatically assigns `99.9–100%` map weight to symbol classes (`⛩`, `卍`, `文`, `⚒`) and `93.3–99.5%` bare-earth LiDAR weight to terrain classes (`∴ burial_mound`, `⛫ castle_ruin`).
- **Wide-Area Hard-Negative Suppression:** **`213 / 232` (`91.8%`)** suppressed out-of-fold at sweep threshold (`100%` on `mine_quarry`, `shrine_torii`, `temple_manji`, `linear_earthwork`, `haison_industrial`, `school_bun`; `95.6%` on `burial_mound`; `72.2%` on `castle_ruin`).

---

## National Coverage Ledger & Catalog Composition

![National Scan Coverage & Verified Discovery Catalog Breakdown](docs/figures/coverage_and_findings_breakdown.png)

Built by `experiments/shrines/build_coverage_ledger.py` across all **`399,422`** land `z=15` cells (`371,674.7 km²`), including **`276,018`** forested cells (`257,163.7 km²`, tree-cover class `>= 2`):

| Status | Cells (`z=15`) | Area (km²) | Share of Forest | Notes |
|---|---:|---:|---:|---|
| `scanned_1m_w5` | 59,636 | 54,940.3 | 21.4% | Wave 5 dense-forest `1 m` LiDAR pass |
| `scanned_1m_cov` | 500 | 477.3 | 0.2% | `pilot1` stratified Colab shard pilot (47 prefectures, 0 failures, 11 verified candidates) |
| `todo_lowland_1m` | 72,937 | 69,527.3 | 27.0% | Track T0: lighter forest with `1 m` LiDAR (`<= 550 m`) |
| `todo_highland_1m` | 61,081 | 58,588.6 | 22.8% | Track T3: highland forest with `1 m` LiDAR (`> 550 m`) |
| `todo_05m_portal` | 6,657 | 6,823.2 | 2.7% | Track T4: prefectural `0.5 m` open-LiDAR portals |
| `todo_5m_only` | 75,207 | 66,807.1 | 26.0% | Track T5: forested ground with `5 m` DEM only |
| `excluded_lowland` | 1,789 | 1,619.2 | — | Low-elevation coastal/floodplain exclusions |
| `excluded_nonforest` | 121,615 | 112,891.8 | — | Non-forest land cover |

### Full-Resolution National Coverage Map

![National Coverage Overview Map](data/work/coverage/coverage_overview.png)

See `docs/japan_full_coverage_plan.md` for the phased Colab rollout plan (Tracks T0–T5) and `TODO.md` + `docs/research/` for the 9-tier archaeological discovery taxonomy and literature synthesis dossiers.

---

## Repository Layout

```text
.
├── README.md
├── TODO.md                          # 9-tier discovery roadmap & milestone ledger
├── THEORY.md                        # Bare-earth LiDAR & study-zone theoretical spec
├── requirements-pilot.txt           # Core Python dependencies
├── docs/
│   ├── figures/                     # Generated maps, benchmark charts & showcase
│   ├── japan_full_coverage_plan.md  # National coverage plan & Colab pilot report
│   └── research/                    # 9-tier technical synthesis dossiers (4 docs + INDEX)
├── experiments/shrines/
│   ├── workdir.py                   # Durable WORK_BASE resolver (default: data/work/)
│   ├── build_coverage_ledger.py     # National z=15 coverage ledger builder
│   ├── colab_coverage_runner.py     # Streaming cell scanner for Colab CPU VMs
│   ├── dispatch_coverage_shards.py  # plan / bundle / launch / merge shard dispatcher
│   ├── generate_readme_figures.py   # Reproducible generator for docs/figures/*
│   ├── train_multimodal_r5..r11.py  # Dual-branch modality-routed training & spatial CV
│   ├── sweep_wave2..wave9_*.py      # Nationwide & multi-tier discovery sweeps
│   ├── lidar_morphology.py          # 1 m dem1a_png Red Relief & morphology features
│   ├── lidar_submeter_05m.py        # 0.5 m G-Spatial open-LiDAR portal adapter
│   ├── surya_map_ocr.py             # Surya 2.5 historical CJK & RTL toponym OCR
│   ├── sync_human_votes.py          # Human ground-truth synchronization
│   ├── serve_ui_and_votes.py        # Local atlas + live voting server
│   ├── publish_multitier_todo_atlas.py
│   ├── backfill_catalog_prefectures.py
│   ├── *_human_votes.json           # Round-by-round human label logs
│   ├── r*_augmented_training_bank.json
│   └── colab_outputs/               # Wave detection JSONs & R5–R10 eval reports
├── palimpsest/                      # Shared bare-earth LiDAR & CSF processing modules
├── data/
│   ├── output/                      # Exact-coordinate catalogs, human ground truth & leads
│   └── work/coverage/               # coverage_ledger.parquet, summary, map & pilot1 run
└── viewer/
    ├── public/                      # japan_map.html, shrine_atlas.html, voting decks
    ├── i18n/                        # Japanese UI build scripts & translations
    └── publish/                     # Coordinate coarsening & code redaction scripts
```

> **Omitted heavy artifacts:** Trained model weights (`multimodal_r10_models.pkl.gz`, ~88 MB), raw downloaded literature PDFs (`docs/research/papers/`, ~288 MB), full QA contact-sheet/crop/card PNG archives, and local tile caches (`data/work/coverage/cache_*.jsonl`) are excluded to keep the repository lightweight.

---

## Quickstart

### 1. Local Atlas & Voting Server
```sh
python3 experiments/shrines/serve_ui_and_votes.py
```
Then open `viewer/public/japan_map.html`, `viewer/public/shrine_atlas.html`, or `viewer/public/symbol_labeler_r6.html` via the local server.

### 2. Rebuild Coverage Ledger & README Figures
```sh
python3 experiments/shrines/build_coverage_ledger.py
python3 experiments/shrines/generate_readme_figures.py
```
Set `PALIMPSEST_WORK_BASE` to override the default `data/work/` working directory.

### 3. Plan & Run a Coverage Scan Shard on Colab
```sh
python3 experiments/shrines/dispatch_coverage_shards.py plan   --run t0_batch1 --status todo_lowland_1m --n 500 --shard-size 250
python3 experiments/shrines/dispatch_coverage_shards.py bundle --run t0_batch1
python3 experiments/shrines/dispatch_coverage_shards.py launch --run t0_batch1 --shard 0
python3 experiments/shrines/dispatch_coverage_shards.py merge  --run t0_batch1
```

### 4. Retrain Multimodal Detector (R11)
```sh
python3 experiments/shrines/train_multimodal_r11.py
```
(Requires `scikit-learn`, `numpy`, `scipy`, `Pillow`, `pyarrow`, `matplotlib`.)

---

## Data Sources & Attribution

- Elevation (`dem1a_png`, `dem5a_png`), historical aerials (`ort_USA10`, `ort_old10`, `gazo1`), modern orthophotos (`seamlessphoto`), and vector tiles: Geospatial Information Authority of Japan (GSI / 国土地理院).
- Pre-war topographic map tiles: Konjakumap (`ktgis.net/kjmapw`) and NARO Rapid Survey (`Kanto_Rapid`).
- Geological host-rock priors: AIST GSJ Seamless Geological Map v2.
- Extant mapped features: © OpenStreetMap contributors.
