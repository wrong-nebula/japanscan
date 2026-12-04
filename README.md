# Japan Scan — Nationwide Historical Cartography & Bare-Earth LiDAR Discovery Pipeline

Private research repository containing the Japan-wide archaeological and historical-site discovery pipeline, methodology, exact-coordinate catalogs, human ground-truth labels, national coverage ledger, research synthesis dossiers, and interactive review tools.

> **Coordinate notice:** This private repository retains exact site coordinates for internal QA and field verification. Use `viewer/publish/round_public_coords.py` and `viewer/publish/redact_code_coords.py` before exporting any data or scripts to a public mirror.

---

## Method Overview

The pipeline detects vanished and sub-canopy historical features across Japan by fusing multi-epoch historical cartography, historical aerial photogrammetry, and bare-earth airborne LiDAR derivatives:

1. **Modality-Aware Dual-Branch Detection (`experiments/shrines/train_multimodal_r5..r11.py`)**
   - **Branch A (2D Cartographic Glyphs, 58-D features):** Pre-war Imperial Land Survey sheets (`ktgis.net/kjmapw` `2man` / `00` / `01` / `02`, `1880–86` NARO `Kanto_Rapid@z17`) for printed cultural symbols (`⛩ shrine_torii`, `卍 temple_manji`, `文 school_bun`, `⚒ mine_quarry`).
   - **Branch B (`1 m` Bare-Earth LiDAR Morphology, 79-D features):** GSI `dem1a_png@z17` (and `0.5 m` open-LiDAR portals via `lidar_submeter_05m.py`) rendered with Chiba Red Relief (`赤色立体地図`: multi-scale 8-direction topographic openness + slope saturation) for terrain-bearing classes (`⛫ castle_ruin`, `∴ burial_mound`, `linear_earthwork`, `megalith_iwakura`, `haison_industrial`), plus modern GSI/OSM cross-checking to separate vanished/unrecorded sites from extant mapped features.
   - **Toponym OCR & Veto (`experiments/shrines/surya_map_ocr.py`):** Uses `datalab-to/surya-ocr-2.5` with pre-1945 right-to-left (`右書き`) normalization to suppress kanji-stroke false positives (`夂`-radical characters mistaken for `⚒`) and extract historical place names.
   - **Human Ground Truth + Active Learning:** `confirmed_human_dataset.json` holds `863` strictly human-voted sites (`658` non-unsure examples). Visual-QA rejects from wide-area sweeps are stored separately in augmented training banks (`r6..r10_augmented_training_bank.json`, `wave9_hard_negatives_r1.json`) rather than mixing into human labels.

2. **Round-10 (`R10`) Spatial Cross-Validation Benchmarks**
   Evaluated with 5-fold `100 m` spatially-grouped cross-validation (`982` total examples across `911` spatial clusters; strict human-only out-of-fold benchmark on `658` examples, `experiments/shrines/colab_outputs/multimodal_r10_eval_report.json`):
   - Strict human-only OOF **Macro ROC-AUC**: `0.9813`
   - Strict human-only OOF **Macro PR-AUC**: `0.8926` (`mine_quarry`: `0.9978`, `shrine_torii`: `0.9401`, `temple_manji`: `0.9348`, `school_bun`: `0.9280`, `burial_mound`: `0.9051`, `castle_ruin`: `0.6496`)
   - Strict human-only OOF **Macro Best-F1**: `0.9021`
   - Wide-area hard-negative suppression: **`213 / 232` (`91.8%`)** at sweep threshold (`189 / 232` at `p = 0.50`)

3. **Two-Stage QA & Catalog**
   - Wide-area sweeps (`sweep_wave2..wave9_*.py`) run zero-disk tile streaming (`RAMTileStore`) and produce multi-panel QA contact sheets (pre-war map, GSI standard map, `1 m` LiDAR RRIM, `1961–69` `ort_old10` aerial, modern ortho).
   - Verified catalog (`data/output/historical_kyuhanzu_catalog.json`): **`161` verified vanished/sub-canopy candidates** across **`24` prefectures** (exact per-site geocoding via `backfill_catalog_prefectures.py`).

4. **9-Tier Discovery Taxonomy & Literature Corpus**
   - `TODO.md` defines the 9-tier framework spanning linear/enclosure earthworks (Tier 1), vanished industrial/military/transport infrastructure (Tier 2), vanished mountain hamlets *haison* (Tier 3), high-res cartography & pre-conifer aerials (Tier 4), Jōmon/Yayoi prehistoric features (Tier 5), megaliths/*iwakura* & quarries (Tier 6), indigenous fortifications/*chashi*/*gusuku* & ritual mounds (Tier 7), zero-LiDAR cropmark/urban ghosts (Tier 8), and relational landscape graphs (Tier 9).
   - Technical synthesis dossiers live in `docs/research/`.

---

## National Coverage Ledger (`data/work/coverage/`)

Built by `experiments/shrines/build_coverage_ledger.py` across all **`399,422`** land `z=15` cells (`371,674.7 km²`), including **`276,018`** forested cells (`257,163.7 km²`, tree-cover class `>= 2`):

| Status | Cells (`z=15`) | Area (km²) | Notes |
|---|---:|---:|---|
| `scanned_1m_w5` | 59,636 | 54,940.3 | Wave 5 dense-forest `1 m` LiDAR pass |
| `scanned_1m_cov` | 500 | 477.3 | `pilot1` stratified Colab shard pilot (47 prefectures, 0 failures, 11 verified candidates) |
| `todo_lowland_1m` | 72,937 | 69,527.3 | Track T0: lighter forest with `1 m` LiDAR (`<= 550 m`) |
| `todo_highland_1m` | 61,081 | 58,588.6 | Track T3: highland forest with `1 m` LiDAR (`> 550 m`) |
| `todo_05m_portal` | 6,657 | 6,823.2 | Track T4: prefectural `0.5 m` open-LiDAR portals |
| `todo_5m_only` | 75,207 | 66,807.1 | Track T5: forested ground with `5 m` DEM only |
| `excluded_lowland` | 1,789 | 1,619.2 | Low-elevation coastal/floodplain exclusions |
| `excluded_nonforest` | 121,615 | 112,891.8 | Non-forest land cover |

See `docs/japan_full_coverage_plan.md` for the full phased Colab rollout plan and `data/work/coverage/coverage_overview.png` for the national coverage map.

---

## Repository Layout

```text
.
├── README.md
├── TODO.md                          # 9-tier discovery roadmap & milestone ledger
├── THEORY.md                        # Bare-earth LiDAR & study-zone theoretical spec
├── requirements-pilot.txt           # Core Python dependencies
├── docs/
│   ├── japan_full_coverage_plan.md  # National coverage plan & Colab pilot report
│   └── research/                    # 9-tier technical synthesis dossiers (4 docs + INDEX)
├── experiments/shrines/
│   ├── workdir.py                   # Durable WORK_BASE resolver (default: data/work/)
│   ├── build_coverage_ledger.py     # National z=15 coverage ledger builder
│   ├── colab_coverage_runner.py     # Streaming cell scanner for Colab CPU VMs
│   ├── dispatch_coverage_shards.py  # plan / bundle / launch / merge shard dispatcher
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

> **Omitted heavy artifacts:** Trained model weights (`multimodal_r10_models.pkl.gz`, ~88 MB), raw downloaded literature PDFs (`docs/research/papers/`, ~288 MB), QA contact-sheet/crop/card PNG archives, and local tile caches (`data/work/coverage/cache_*.jsonl`) are excluded to keep the repository lightweight.

---

## Quickstart

### 1. Local Atlas & Voting Server
```sh
python3 experiments/shrines/serve_ui_and_votes.py
```
Then open `viewer/public/japan_map.html`, `viewer/public/shrine_atlas.html`, or `viewer/public/symbol_labeler_r6.html` via the local server.

### 2. Rebuild Coverage Ledger
```sh
python3 experiments/shrines/build_coverage_ledger.py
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
(Requires `scikit-learn`, `numpy`, `scipy`, `Pillow`, `pyarrow`.)

---

## Data Sources & Attribution

- Elevation (`dem1a_png`, `dem5a_png`), historical aerials (`ort_USA10`, `ort_old10`, `gazo1`), modern orthophotos (`seamlessphoto`), and vector tiles: Geospatial Information Authority of Japan (GSI / 国土地理院).
- Pre-war topographic map tiles: Konjakumap (`ktgis.net/kjmapw`) and NARO Rapid Survey (`Kanto_Rapid`).
- Geological host-rock priors: AIST GSJ Seamless Geological Map v2.
- Extant mapped features: © OpenStreetMap contributors.
