# Plan: Cover the Rest of Japan (with Google Colab)

_Drafted 2026-11-30. Status: proposal, nothing started._

## Where we are

| What | Covered so far | Source |
|---|---|---|
| Pre-war map sheets | 125,641 `z=16` tiles in the 39 Konjakumap regions + Kanto Rapid | `wave5_exhaustive_japan_detections.json` |
| 1 m LiDAR | 60,048 `z=15` cells ≈ **60,000 km²** | same file |
| Verified finds | 161 in the catalog; 40/47 prefectures on the map | `historical_kyuhanzu_catalog.json`, live map |
| Prefectures with no finds | 青森, 秋田, 富山, 山梨, 岐阜, 宮崎, 鹿児島 | live map filter |

Japan has ~378,000 km² of land and ~250,000 km² of forest, so the LiDAR pass covered roughly **16% of the land and a quarter of the forest**.

Wave 5's LiDAR pass only kept a `z=15` cell when all of these held (`sweep_wave5_exhaustive_japan.py`, stage 2):

1. GSI 1 m DEM (`dem1a`) covers ≥ 70% of the cell.
2. Median elevation is **8–550 m**.
3. Local relief around each peak is ≤ 17.5 m (flat terraces, plateaus, foothills).

So the unscanned ground falls into four groups, each needing a different detector:

- **A. Steep ground with 1 m LiDAR** (relief > 17.5 m): mountain castles (山城) on ridges, 堀切 cuts, shrines on spurs.
- **B. Highlands above 550 m with 1 m LiDAR:** abandoned mountain hamlets (廃村), mines, mountain-worship sites (山岳信仰). Most of 山梨, 岐阜, 富山 and the Tohoku interior is here.
- **C. No 1 m LiDAR:** only the 5 m DEM (`dem5a`) exists, or a 0.5 m open-LiDAR portal.
- **D. No tiled pre-war map:** outside the 39 Konjakumap regions, detection has to be LiDAR-only.

### Blockers found while planning

- **The sweep's working folder is gone.** `WORK_DIR` was hardcoded to a macOS temp folder (`/private/var/folders/.../opencode/palim_r6_work`, set in `sweep_wave2_blind.py`), which has since been wiped. That folder held the Wave 5 cell manifest (`wave5_stage2_z15_lidar_manifest.json`) and the raw peak checkpoints (`wave5_stage1_raw_peaks.json`, `wave5_stage2_raw_peaks.json`, `wave5_stage1_kj_monochrome_peaks.json`, `wave6_stage1_manji_mine_peaks.json`, `kjmap_index.json` copy, `wave9_haison_seeds.json`). Waves 7–9 read those files, so **they can't be rerun as they stand**, and the exact list of scanned cells is lost.
- **R11 hasn't been trained.** Every new scan should use it, together with the Wave 9 rejects just added as hard negatives.
- **QA is the bottleneck, not scanning.** Recent yields: Wave 8 went from ~2,450 shortlisted candidates to 20 detections to 4 published; Wave 9 went from 43 to 0. Scanning 4–5× more ground will mostly produce rejects unless precision improves.

## Phase 0 status (2026-11-30)

Done:
- **Durable work folder:** `experiments/shrines/workdir.py`. All 14 scripts that hardcoded the wiped temp folder now use `WORK_BASE` (default `data/work/`, override with `PALIMPSEST_WORK_BASE`). `kjmap_index.json` is restored there. The lost Wave 5 peak checkpoints can't be recovered, so Waves 7–9 need a fresh Stage-1/2 run before they work again.
- **Coverage ledger:** `experiments/shrines/build_coverage_ledger.py` writes to `data/work/coverage/`: `coverage_ledger.parquet` (399,422 cells), `coverage_summary.json` (per prefecture) and `coverage_overview.png`. It sent ~27k polite requests to GSI; everything is cached, so reruns are offline.
- **Catalog prefectures:** `experiments/shrines/backfill_catalog_prefectures.py` uses exact per-site geocoding. All 161 sites are filled, in 24 prefectures.

What the ledger shows (forest = tree-cover class ≥ 2, 257,164 km²):

| Status | km² | Share of forest |
|---|---|---|
| Scanned (Wave 5, reconstructed) | 54,940 | 21% |
| To scan: lighter forest with 1 m LiDAR, ≤ 550 m | 70,005 | 27% |
| To scan: highland > 550 m with 1 m LiDAR | 58,589 | 23% |
| To scan: 0.5 m portal areas | 6,823 | 3% |
| To scan: only 5 m DEM | 66,807 | 26% |

- Wave 5's "forested" rule turned out to keep only the **densest** tree-cover class: that's the only threshold that reproduces its 60,048 cells. That means 70,005 km² of lighter forest with 1 m LiDAR, often near old villages, was never scanned. It becomes **track T0** and goes first: 1 m data is already there, and the terrain is where most past finds sit (median relief 31 m in cells with a find).
- **Finds track the focus of past rounds more than coverage.** Kyoto, Aomori, Kōchi and Mie have 32–36% of their forest scanned and no verified catalog find; Shizuoka (30%) has 82. Better detection outside the Shizuoka/Fukuoka training areas (R11 with more regional negatives and positives) matters as much as scanning new ground.
- Least-scanned forest: 長野 1.5%, 群馬 5.9%, 山梨 6.0%, 岐阜 8.8%, 愛知 9.8%.
- Prefecture borders in the ledger are assigned per 4 km block and can be off by a block right at a border. Site-level prefectures in the catalog are exact.

Open:
- **No local environment runs the pipeline:** none of this Mac's Pythons has `scikit-learn`, which the sweep and training scripts import. Colab runtimes have it. Locally, a requirements file or venv is needed.
- **Coverage layer on the public map:** not added yet. The site now publishes rounded (~1 km) positions, and this layer is cell-level, so it's compatible, but it should go through `viewer/publish/round_public_coords.py`'s publish flow.

## Phase 1 status: Colab runner (2026-11-30)

Done:
- `sweep_wave5_exhaustive_japan.py`: the Stage-2 cell scan and verification are lifted to module-level functions (`scan_z15_cell`, `verify_mound_candidate`, `lookup_kj_region`). The logic is unchanged and Wave 5's own run path calls them.
- `colab_coverage_runner.py` runs on the VM. It prints one JSON line per cell, so results stream home as they arrive and a rerun resumes where it stopped.
- `dispatch_coverage_shards.py` has `plan` / `bundle` / `launch` / `merge`. `plan` takes a stratified sample, or all cells, of one ledger status. `bundle` is ~0.9 MB of code and data. `launch` runs one CPU VM per shard, each with its own CLI state file, and always stops the VM. `merge` writes `scans/<run>.jsonl`, which the ledger reads as `scanned_1m_cov`. Drive isn't used: `colab drivemount` needs a human.
- **Pilot `pilot1`:** 500 cells of lighter 1 m lowland forest across all 47 prefectures, run as 2 shards on 2 VMs in parallel:

  | | |
  |---|---|
  | Cells (km²) | 500 (477), 0 failed |
  | Compute | 44 + 54 s, ~85 s wall time per VM including startup |
  | Requests | 2,689 (~5.4 per cell) |
  | Funnel | 361 peaks → 222 shortlisted → 122 forest → 75 map veto → **11 verified** |
  | Cost | below the CLI's 0.01 CU display resolution |

Extrapolated to all 72,937 cells of lighter 1 m forest: ~4 VM-hours (~1 h on 4 VMs), ~390k requests, and **~1,600 rule-verified candidates**. **Visual QA, not compute, is the bottleneck.** Wave 5's rule-verified candidates published at roughly 1 in 9.

Caveat from the pilot: all 11 are labelled burial mound and 5 are in Hokkaido, where kofun are nearly absent. The detector's class rules are tuned on Shizuoka/Fukuoka. Hokkaido and Tohoku need their own class priors (Ainu チャシ forts, Emishi-period mounds), or Hokkaido mound labels should be capped before the full T0 run.

Next: QA the 11 pilot candidates to measure real precision per region, then decide the T0 scale-up and the Hokkaido rule.

## Phase 0: Foundations (local, ~1 day)

1. **Make the working folder durable.** Move `WORK_DIR` to `data/work/`, which is already gitignored, and also mirror it to Google Drive (`MyDrive/palimpsest/work/`) so Colab workers share it. Replace the hardcoded path with an env var falling back to `ROOT/data/work`.
2. **Build a national coverage ledger:** `coverage_ledger.parquet`, one row per land `z=15` cell (~380k rows), with:
   - `pref`, `elev_median`, `relief_p85_p15`, `dem1a_cov`, `dem05_source`, `forest_frac`, `has_konjaku_map`
   - `status`: `scanned_1m` / `scanned_05m` / `scanned_5m` / `excluded:<reason>` / `todo`
   - `wave`, `model`, `scanned_at`

   Rebuild the Wave 5 scanned set from its three rules above, so finished ground isn't rescanned. This ledger is what "all of Japan is done" will mean.
3. **Add a coverage layer to the public map:** scanned, unscanned and excluded cells, with a percentage per prefecture. The question "did we scan all of Japan?" then answers itself.
4. **Backfill `prefecture`** in the catalog by rerunning `publish_multitier_todo_atlas.py`; the current catalog entries lack it.

## Phase 1: Colab infrastructure (~1 day)

The Colab CLI (`~/.local/bin/colab`) is already set up. The balance is **2,313 CU**, with one active assignment from another project at 0.26 CU/h. The existing pattern in `dispatch_colab_shrines.py` (zip payload → upload → run) gets generalised:

1. **Shard runner** (`colab_shard_runner.py`):
   - Takes a shard spec: a track, a list of `z=15` cells (~2,000 per shard), and the model version.
   - Writes `shard_<track>_<nnnn>_peaks.json` and a done-marker to Drive after every ~200 cells, so a VM reset loses minutes, not the shard.
   - Is idempotent: on restart it skips any cell already marked done in the ledger.
2. **Dispatcher** (`dispatch_coverage_shards.py`):
   - Reads the ledger and builds shards per track.
   - Starts workers with `colab new` (`colab drivemount` for I/O), uploads the payload, launches with `colab exec`, polls `colab status` and stops idle VMs.
   - Merges finished shard files back into the ledger.
3. **Runtime choice:**
   - Tile scanning is network- and CPU-bound, so use **CPU high-mem runtimes**.
   - Use **one L4 (or T4)** only for model scoring, Surya OCR on map patches, and R11 training.
   - Exact CU cost per 1,000 cells will be measured on a pilot shard before scaling. Don't extrapolate from list prices.
4. **Be polite to GSI tile servers.** Wave 8 made ~53 requests/s from one machine. Across Colab workers: cap total concurrency (e.g. ≤ 4 workers × 8 threads), set a descriptive User-Agent, back off exponentially on 429/5xx, and keep the existing `RAMTileStore` (zero disk). Review GSI's tile terms of use before scaling past one worker.
5. **Model artifact:** upload `multimodal_r10_models.pkl.gz` (88 MB), then R11 once trained, to Drive once. Workers load it from there, not from the payload.

## Phase 2: Train R11 on Colab (~half day)

- Run `train_multimodal_r11.py` on the L4 runtime with the current human votes and the 42 Wave 9 hard negatives.
- **Gate:** strict human-voted OOF macro ROC-AUC must not drop below R10's 0.9813. Hard-negative suppression should improve on R10's 91.8%.
- Save `multimodal_r11_eval_report.json` and the model to Drive and `colab_outputs/`.

## Phase 3: Coverage tracks (Colab, run in this order)

Each track starts with a **pilot shard of ~500 cells**. Its QA pass rate sets that track's thresholds before the full run.

| Track | Ground | Size (est.) | Detector changes | Classes |
|---|---|---|---|---|
| **T1 Zero-find prefectures** | All forested cells in 青森, 秋田, 富山, 山梨, 岐阜, 宮崎, 鹿児島 not yet scanned | ~30–40k km² | Run A+B+C detectors below, with a per-prefecture quota of the best 50 candidates | all |
| **T2 Steep 1 m** (group A) | `dem1a` cells, elevation ≤ 550 m, relief > 17.5 m | largest 1 m remainder | Slope-aware 堀切/曲輪 detector; drop the flat-terrace relief gate | castle, shrine, iwakura |
| **T3 Highland 1 m** (group B) | `dem1a` cells, 550–1,500 m | large | Hamlet-terrace and mine-portal detectors; Meiji-building counts where a map exists | haison, mine, shrine |
| **T4 0.5 m portals** (group C) | G-Spatial open-LiDAR prefectures already wired in `lidar_submeter_05m.py` | per portal | Existing 0.5 m path; finish the portals not yet run | all |
| **T5 5 m remainder** (group C) | Forest with no 1 m or 0.5 m LiDAR | large | Coarse pass for large features only: kofun > 20 m, castle baileys, terrace blocks | mound, castle, haison |

Group D (no pre-war map) isn't its own track. Those cells go through T2–T5 as LiDAR-only, with the modern GSI map veto, and get a stricter score threshold.

## Phase 4: QA and publishing (ongoing, per track)

1. **Stage 1 (automatic, on Colab):** render the QA sheets already produced for each wave: pre-war map, RRIM, hillshade, canopy, modern topo, plus a 1961–69 aerial (`ort_old10`). That aerial caught the Wave 9 riverbed false positive.
2. **Stage 2 (visual):** review in batches of ~50 using the voting deck (`symbol_labeler_r6.html` + `serve_ui_and_votes.py`). Human votes stay the ground truth, as now.
3. **Rejects become hard negatives right away** (`wave10_hard_negatives_*.json`, with `qa_status: "FAIL"` set). Retrain (R12, …) after each track, so later tracks benefit.
4. **Publish** with `publish_multitier_todo_atlas.py`, update the coverage layer, and push the site.

## Budget and time (to confirm with the pilot)

- **Compute:** 2,313 CU available. Leave ≥ 500 CU in reserve. Set a per-track CU cap after the pilot measures cost per 1,000 cells.
- **Calendar:** Phases 0–2 take ~2–3 days. Each track then takes 1–3 days of scanning plus QA time, which will dominate.
- **Stop rule:** if a track's pilot yields < 1 QA pass per 500 candidates even after retuning, mark that ground `scanned_low_yield` in the ledger and move on.

## Definition of done

Every land `z=15` cell in Japan has a ledger status: scanned at the best available resolution (0.5 m, 1 m or 5 m) with the model version recorded, or excluded with a reason (urban, water, open farmland, no data). The public map shows this coverage, and each of the 47 prefectures either has a verified find or a documented full scan.
