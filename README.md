# Japan Scan — Nationwide Historical Cartography & Bare-Earth LiDAR Discovery Pipeline

Research repository containing the Japan-wide archaeological and historical-site discovery pipeline, methodology, exact-coordinate catalogs, human ground-truth labels, national coverage ledger, research synthesis dossiers, and interactive review tools.

> **Coordinate notice:** This repository retains exact site coordinates for QA, reproducibility, and verification. Use `viewer/publish/round_public_coords.py` and `viewer/publish/redact_code_coords.py` if you want to generate a `~1 km` coarsened export.

---

## Map of Verified Findings

![Geographic Map of 253 Verified Archaeological & Historical Discoveries Across All 47 Prefectures of Japan](docs/figures/japan_findings_map.png)

*`253` verified vanished and sub-canopy sites across **all `47 / 47` prefectures (`100%` of Japan)** and `9` classes (`100` mountain castles, `35` burial mounds) overlaid on the `399,422`-cell national coverage ledger (`84,736 km²` / `33.0%` — one-third of Japan's forest scanned at `1 m` bare-earth LiDAR so far, with zoomed insets for Shizuoka/Enshū, Northern Kyūshū/Chikuhō, and Okinawa). Note: the high count in Shizuoka (`84`) and Fukuoka (`31`) reflects early exhaustive symbol-labeling rounds (R1–R6) focused in those two training regions rather than higher true site density; see `docs/japan_full_coverage_plan.md` for nationwide scaling.*

---

## Highlighted Sub-Canopy & Vanished Discoveries

Each card pairs **`1 m` bare-earth airborne LiDAR shaded relief** (`dem1a_png@z17`, left) with the **modern forest canopy orthophoto** (top right) and the **pre-war Imperial / Meiji map or modern GSI topo** (bottom right). Click any image to inspect at full resolution.

| Moated Circular Kofun — Ichihara, Chiba (`W4-041`) | Unmapped Mountain Castle (*Yamajiro*) — Sasaguri, Fukuoka (`W2-029`) |
|---|---|
| ![W4-041 Chiba Moated Circular Kofun](docs/figures/findings/w4_041_chiba_moated_kofun.jpg) | ![W2-029 Fukuoka Sub-Canopy Yamajiro](docs/figures/findings/w2_029_fukuoka_yamajiro_castle.jpg) |
| `+5.3 m` circular burial mound with a visible encircling moat ring under dense forest canopy, paired with the full-color 1880s *Kanto Rapid* French-style survey map. | `+8.1 m` fortified summit *kuruwa* bailey with steep `35.4°` *kirigishi* defensive scarps hidden beneath continuous woods and unprinted on pre-war maps. |

| Vanished Mountain Temple Terrace — Hachiōji, Tokyo (`W7-002`) | Shōbōji Vanished Mountain Temple — Miki, Hyōgo (`W6-003`) |
|---|---|
| ![W7-002 Tokyo Vanished Temple Terrace](docs/figures/findings/w7_002_tokyo_vanished_temple.jpg) | ![W6-003 Hyogo Vanished Mountain Temple](docs/figures/findings/w6_003_hyogo_shoboji_temple.jpg) |
| Razor-sharp flat rectangular terrace carved cleanly into a forested hillside in western Tokyo, invisible in modern ortho, matching a Meiji/Taishō `卍` symbol. | Multi-stepped rectangular mountain temple platform (`+1.8 m`) cut into a dense ridge slope, matching the vanished Meiji `卍` temple site. |

| Collapsed Coal-Mine Shaft Craters — San'yō-Onoda, Yamaguchi (`W8-017`) | Hokusatsu Coalfield Adit Cut — Sasebo, Nagasaki (`W3-030`) |
|---|---|
| ![W8-017 Yamaguchi Sunken Mine Pits](docs/figures/findings/w8_017_yamaguchi_sunken_mine_pits.jpg) | ![W3-030 Nagasaki Pre-War Coal Adit](docs/figures/findings/w3_030_nagasaki_coal_adit.jpg) |
| Paired and clustered sunken portal collapse pits (`7.9 m` cut) punched into the forested slope directly at a Meiji `⚒` mine-symbol cluster. | Dramatic `14.5 m` portal bench cut beneath forest canopy, directly corroborated by the Taishō/pre-war map labeled `せきたん ⚒` ("coal mine"). |

| Multi-Tiered Concentric Summit Shrine — Taiwa, Miyagi (`W5-004`) | Unmapped Circular Kofun Mound — Takamatsu, Kagawa (`W8-019`) |
|---|---|
| ![W5-004 Miyagi Tiered Summit Shrine](docs/figures/findings/w5_004_miyagi_tiered_summit_shrine.jpg) | ![W8-019 Kagawa Sub-Canopy Kofun](docs/figures/findings/w8_019_kagawa_circular_kofun.jpg) |
| Concentric stepped hilltop earthworks (`+3.4 m`, `88.6 m` peak) completely veiled by mature forest, matching a vanished Meiji/Taishō `⛩` shrine. | Unrecorded `+6.8 m` concentric circular *kofun* dome hidden under thick woods and absent from modern GSI topographic maps. |

---

## Track T2 Steep-Ridge Mountain Castle Unlocks (8 Zero-Discovery Prefectures → 32 / 47 Covered)

Wave 5's `relief <= 17.5 m` flat-terrace gate skipped steep mountain ridges, leaving several forested prefectures with zero cataloged finds. Combining our slope-aware **`t2_steep_yamajiro_v1`** detector (`experiments/shrines/t2_t3_detectors.py`) with **`precision_vetoes.py`** and the **Stage-1.5 5-panel VLM critic** (`experiments/shrines/stage15_vlm_critic.py`) across just `1,000` steep `1 m` cells (`t2-steep-p1` + `t2-steep-p2`) surfaced `21` Stage-1.5 candidates, of which **`18 / 21` (`85.7%` real-world precision)** were **human-verified and promoted** into `data/output/historical_kyuhanzu_catalog.json` (`161 → 179` sites; **`24 → 32` prefectures**):

- **12 Historically Documented Medieval Castles Rediscovered 100% Blind:** including **Kiyoshiki Castle** (National Historic Site, Kagoshima), **Takaku-no-Kotate** (Fukushima Prefectural Historic Site), **Akaishi Castle / Hiterida-tate** (est. 1492, legendary birthplace of Tsugaru Tamenobu, Aomori), **Mikageyama Castle** (Tanba stronghold vs. Akechi Mitsuhide, Kyoto), **Ōhira Castle** (1332 Nanbokuchō exile fortress, Kōchi), **Okadayuri**, **Okunobe**, and **Mori** Castles (Kyoto), **Fukujuhō Castle** (Mie/Iga border), **Hikiyama / Kajiki** satellite fort (Kagoshima), and **Mani-san** ridge fort (Tottori).
- **6 Unrecorded *Yamajiro* / *Tate* Candidates Not in Public Castle Databases:** Kitagawa **番城** ("Watch Castle" toponym, Kōchi), Uranouchi 188 m multi-terrace ridge fort (Kōchi), Yamagoya *horikiri* spur fort (Fukushima), Tsuchikura horseshoe *tate* (Akita), Fukunaga 517 m 3-way ridge fort (Tottori), and Takahashi 252 m oval *kuruwa* (Tottori).
- **3 Human-Rejected Caution Sites** (`T2-P1-05`, `T2-P1-12`, `T2-P2-01`) exported to `experiments/shrines/t2_human_hard_negatives.json` for R12 training. Full cross-check ledger in `data/output/t2_steep_yamajiro_crosscheck.json` and interactive review deck in `viewer/public/t2_castle_review.html`.

![Track T2 Steep-Ridge Sub-Canopy Mountain Castle Unlocks](docs/figures/t2_steep_yamajiro_unlocks.jpg)

*From top to bottom: Kōchi Ōhira Castle oval summit bailey (`1.34°` flat top, `+15 m` prominence), Kyoto Okadayuri Castle polygonal *yamajiro* + lower terrace, Aomori Akaishi Castle (`日照田館`) with stepped *obi-kuruwa* & NE *horikiri*, Akita Tsuchikura unrecorded horseshoe *tate*, Fukushima Yamagoya unrecorded promontory fort with razor-straight *horikiri* dry moat, and Tottori steep-ridge *kuruwa*.*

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
    H -->|PASS| I["Verified Exact-Coord Catalog<br/>(253 Sites, 47/47 Prefectures)"]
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

- **Round-11 (`R11`) Upgrade (`experiments/shrines/colab_outputs/multimodal_r11_eval_report.json`):** Trained on Colab T4 CUDA GPU across **`1,056` examples** (`658` pure human + `302` wide-area hard negatives + `96` QA positives) with `85-D` LiDAR + `0.5 m` specialist features: strict human OOF **Macro PR-AUC** rose `0.8926 → 0.8963` (**Macro ROC-AUC `0.9806`**); wide-area HN suppression rose `91.8%` (`213/232`) → **`93.7%` (`283/302`)**.
- **Round-12 (`R12`) Nationwide Upgrade (`experiments/shrines/colab_outputs/multimodal_r12_eval_report.json`):** Trained on Colab T4 CUDA GPU (`0.57 CU`, `30 min`) across **`1,531` examples** (`658` pure human + **`740` nationwide wide-area & Stage-1.5 hard negatives** + **`133` verified positives** including all `37` Track T2 castles across `47/47` prefectures) with **`91-D` Branch B** (`+6` Track T2 flat-pad / scarp-contrast / 16-spoke ridge-connectivity / DEM-artifact features):
  - Wide-area hard-negative suppression held **`93.7%` (`693/740`)** on a `2.45×` larger nationwide bank (`p = 0.50` suppression rose `88.1% → 90.7%`), with **`castle_ruin` FP suppression jumping `81.7% → 90.0%` (`352/391`)**, `burial_mound` `95.8% → 97.1%` (`201/207`), `haison_industrial` `87.5% → 100.0%` (`36/36`), and `mine_quarry` `97.6% → 100.0%` (`42/42`)
  - Strict human-only OOF **Macro ROC-AUC** held at **`0.9802`** (`shrine_torii` full OOF ROC-AUC `0.9390 → 0.9680`, `burial_mound` `0.9329 → 0.9504`)
- **Two-Stage Precision Stack (`precision_vetoes.py` + `stage15_vlm_critic.py`):** Deterministic physics/GIS pre-vetoes (Hokkaidō anachronism, DEM upsampling/striping/seam checks, 16-spoke ridge-spine connectivity, D8 hydrological thalweg gully filter, exact point-to-segment `experimental_bvmap` road/powerline/trail/river checks) + parallel 5-panel VLM visual critic. On live blind runs (`pilot1` + Wave 9 hard negatives), rejected **`24 / 24` (`100%`)** false positives while preserving `100%` precision on surviving leads.

---

## National Coverage Ledger & Catalog Composition

![National Scan Coverage & Verified Discovery Catalog Breakdown](docs/figures/coverage_and_findings_breakdown.png)

Built by `experiments/shrines/build_coverage_ledger.py` across all **`399,422`** land `z=15` cells (`371,674.7 km²`), including **`276,018`** forested cells (`257,163.7 km²`, tree-cover class `>= 2`). `viewer/public/japan_map.html` now includes a toggleable **Coverage** layer (`data/output/japan_coverage_overlay.json`):

| Status | Cells (`z=15`) | Area (km²) | Share of Forest | Notes |
|---|---:|---:|---:|---|
| `scanned_1m_w5` | 47,218 | 42,503.8 | 16.5% | Wave 5 dense-forest `1 m` LiDAR pass |
| `scanned_1m_cov` | 42,265 | 42,232.1 | 16.4% | Colab shards: `pilot1` (`500`), `zero10-t0` (`4,000`), `t0-lowland1/2` (`6,000`), `t2-steep-p1/p2` (`1,000`), `t3-highland-p1` (`500`), `t2-zero15/12/9` (`9,000`), `t2-w5steep/2/3/4` (`12,418`), `t2-lowsteep/2/3` (`9,000`) |
| `todo_lowland_1m` | 51,912 | 48,560.9 | 18.9% | Track T0: lighter forest with `1 m` LiDAR (`<= 550 m`) |
| `todo_highland_1m` | 54,425 | 51,970.4 | 20.2% | Track T3: highland forest with `1 m` LiDAR (`> 550 m`) |
| `todo_05m_portal` | 4,991 | 5,089.4 | 2.0% | Track T4: prefectural `0.5 m` open-LiDAR portals |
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
