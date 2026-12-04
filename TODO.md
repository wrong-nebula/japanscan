# Palimpsest Discovery Roadmap & Todo List

## Active / Recently Completed
- [ ] **Full-Japan coverage plan (`docs/japan_full_coverage_plan.md`) — Phase 0 foundations**
  - [x] Durable work folder (`experiments/shrines/workdir.py`, `data/work/`, `PALIMPSEST_WORK_BASE`); 14 scripts no longer point at the wiped macOS temp dir.
  - [x] National coverage ledger (`build_coverage_ledger.py` → `data/work/coverage/`): `399,422` cells. Of `257,164 km²` forest, `54,940 km²` (`21%`) was scanned by Wave 5; `202,224 km²` remain (`70,005` lighter 1 m lowland, `58,589` 1 m highland, `6,823` 0.5 m portal, `66,807` 5 m-only).
  - [x] Catalog `prefecture` backfilled from exact per-site geocoding (`backfill_catalog_prefectures.py`): `161` sites in `24` prefectures.
  - [ ] Coverage layer on the public map; local Python env with `scikit-learn` (or run on Colab).
  - [x] Colab coverage runner + dispatcher (`colab_coverage_runner.py`, `dispatch_coverage_shards.py`); pilot `pilot1`: `500` lighter-forest 1 m cells on 2 CPU VMs in ~90 s, `0` failures, `11` rule-verified candidates (`5` in Hokkaido, likely false positives), cost below `0.01` CU.
  - [ ] Visual QA of the `11` pilot candidates; then scale T0 (`72,937` cells, ~4 VM-hours, ~1,600 candidates expected).
- [ ] **Wave-9 Multi-Track Omnibus Sweep (`sweep_wave9_omnibus.py`) — run 1: `0` published**
  - [x] Run 1 (2026-11-29, `342 s`): `2` shortlisted candidates + `41` hard negatives (`wave9_hard_negatives_r1.json`). Both shortlisted candidates failed Stage-2 visual QA on 2026-11-30 and were **not** published:
    - `W9-001` Yamanashi (Hokuto, Akeno) `haison_industrial`: valley-floor riverbed margin of the Shiokawa, not a forested mountain hamlet (1961–69 `ort_old10` shows open floodplain).
    - `W9-002` Aichi (Toyota, Sanage) `megalith_iwakura`: smooth natural spur-end knoll on `0.5 m` LiDAR, no tor texture.
  - [x] Emptied `wave9_locked_pass.json` so the failed Yamanashi site is not re-injected as a pre-verified `PASS` on the next run.
  - [x] Added the Yamanashi reject to `wave9_hard_negatives_r1.json` as `W9-S2-W9-001` (`42` entries); the Aichi knoll was already there from round `W9-R7`. Marked the 3 legacy `qa_reason`-only entries (`W9-R6` Kagoshima ×2, `W9-R7` Aichi) `qa_status: FAIL` so `train_multimodal_r11.py` reads them (`42/42` now readable).
  - [ ] Track 1 goal still open: `0/23` zero-discovery prefectures unlocked.
- [x] **Round-10 (`R10`) Modality-Routed 9-Class Detector + Nationwide Waves 2–8 Sub-Canopy & Zero-Region Discovery Atlas (`162` Double-QA-`PASS` Sites, `33` Japanese X Cards)**
  - [x] Train & 5-fold `100 m` spatially cross-validate `experiments/shrines/train_multimodal_r10.py` (`982` examples across `911` clusters: `Macro ROC-AUC = 0.9672`, strict `658`-human OOF `Macro ROC-AUC = 0.9813` / `Macro Best-F1 = 0.9021`, `mine_quarry ROC-AUC = 0.9997`, and **`213/232` (`91.8%`) wide-area hard-negative suppression**), keeping `confirmed_human_dataset.json` strictly human-voted (`863` votes untouched) and expanding `r10_augmented_training_bank.json` to `117` QA-verified positives + `258` QA-diagnosed hard negatives.
  - [x] Complete Wave-8 omnibus sweep (`sweep_wave8c_high_precision_omnibus.py`, zero-disk `RAMTileStore`), unlocking first verified discoveries in **Niigata** (`W8-001` Gosen vanished `⛩` ridge-spur platform), **Yamaguchi** (`W8-017` Takahata paired `2.35 m` sunken `⚒` mine portal pits + `W8-018` Ariho pre-war `⚒` coal-mine portal cut), and **Kagawa** (`W8-019` Takamatsu map-free sub-canopy concentric circular `∴` *kofun* mound, `+6.8 m` dome, `oct_cv8 = 0.125`), bringing `shrine_atlas.html` / `japan_map.html` to **`162` double-QA-`PASS` discoveries across `40` sub-tiers** and **`33` `2400×1350` Japanese X cards (`01..33`)**.
- [x] **Round-7 (`R7`) Hardened Dual-Branch Detector + Live 9-Class Active-Learning Voter (`symbol_labeler_r6.html`)**
  - [x] Build `experiments/shrines/r7_augmented_training_bank.json` (`83` MM5+MM6 visual-QA wide-area hard negatives + `49` QA-verified multi-region positives + `datalab-to/surya-ocr-2.5` center-kanji metadata), keeping `confirmed_human_dataset.json` strictly human-voted (`724` votes; human votes override bank entries within `45 m`).
  - [x] Train & 5-fold `100 m` spatially cross-validate `experiments/shrines/train_multimodal_r7.py` (`759` examples, `688` clusters): `castle_ruin PR-AUC` rose `0.8044 -> 0.8115` (`ROC-AUC = 0.9813`), strict `627`-human OOF `Macro ROC-AUC = 0.9823` (`mine_quarry PR-AUC = 0.9947`), and **`69/83` (`83.1%`) wide-area hard-negative suppression** (`14/14` `mine_quarry`, `4/4` `temple_manji`, `32/35` `burial_mound`).
  - [x] Launch `viewer/{public,dist}/symbol_labeler_r6.html` + `build_r6_voting_deck.py` (`116` 5-panel cards: `60` QA-PASS discoveries + `56` QA-FAIL hard negatives across 9 hotkey classes `C`/`G`/`B`/`T`/`M`/`K`/`R`/`I`/`H` + `N`/`U`, live-synced via `serve_ui_and_votes.py`).
- [x] **Wave-1 Multi-Tier Archaeological & Cartographic Discovery Sweep Across Tiers 1–9 (`sweep_all_todo_tiers.py`)**
  - [x] Execute real `1 m` Bare-Earth LiDAR (`dem1a_png@z17`), `1880s Kanto_Rapid@z17`, `1945 USAF ort_USA10`, `AIST GSJ Seamless v2` lithology, and Bare-Earth LoS Viewshed Graph detectors across 49 multi-tier candidates, audit 100% via `visual-inspector` (`36 PASS / 13 FAIL`), and publish **`36` QA-PASS discoveries across `18` sub-tiers** to `shrine_atlas.html` (`129` total verified `vanished_candidates`).
- [x] **Round-6 (`R6`) Multi-Region Discovery Sweep (`hamamatsu_north` + `fukuoka_chikuho`, `~408 km²`)**
  - [x] Fold `40` `MM5` wide-area hard negatives + `25` 4-panel-verified `1 m` LiDAR `山城` (`⛫`) exemplars into `experiments/shrines/r6_augmented_training_bank.json` (keeping `confirmed_human_dataset.json` strictly human-voted at `724` votes).
  - [x] Train & 5-fold spatially cross-validate `DualBranchR6Net` + modality-routed specialists (`Macro PR-AUC = 0.9205`, `castle_ruin PR-AUC = 0.8044`, `36/40` `MM5` FP suppression).
  - [x] Complete multi-region sweep (`sweep_r6_multiregion.py`, `67` raw candidates across `5` QA sheets), audit all 5 sheets via `visual-inspector`, and publish **`24` verified vanished/sub-canopy discoveries** (`12/12` = `100%` precision Chikuhō pre-war `⚒` coal mines, `5` `1 m` LiDAR Sengoku `⛫` *yamajiro* including `伊平城` & `花尾城`, `4` vanished `⛩` shrines, `2` vanished `卍` temples, `1` Okita `∴` *enpun* kofun) to `shrine_atlas.html` (`93` total vanished candidates).
- [x] **Upgrade Map CJK Toponym OCR & Kanji-Stroke FP Veto to `datalab-to/surya-ocr-2.5` (`experiments/shrines/surya_map_ocr.py`)**
  - [x] Replace legacy `liteparse` / `OCRia-nano-1` with Datalab's `689M` Qwen3.5 VLM OCR (`datalab-to/surya-ocr-2.5`, `surya-ocr==0.24.0`, `85.9` OmniParseBench / `80.5%` Japanese) in `surya_map_ocr.py`, `colab_historical_maps.py`, and `dispatch_colab_shrines.py`.
  - [x] Complete `Surya25Engine` MPS pass over `30` `MM6-*` historical map patches (`mm6_surya25_ocr.json`), filter `<|Picture|>` caption blocks & normalize pre-1945 `右書き` RTL toponyms (`んたきせ` → `せきたん`, `山尾花` → `花尾山`, `坑炭一第川` → `川第一炭坑`), and sync `ocr_kanji_nearby` into `shrine_atlas.html`.
- [x] **Deep Literature & Open-Access PDF Corpus Across All 9 Tiers (`docs/research/`)**
  - [x] `tier1_2_earthworks_industrial_military.md` + `papers/tier1_2/` (`21` verified PDFs)
  - [x] `tier3_4_8_haison_cartography_zerolidar.md` + `papers/tier3_4_8/` (`12` verified PDFs)
  - [x] `tier5_6_jomon_megaliths_iwakura.md` + `papers/tier5_6/` (`12` verified PDFs)
  - [x] `tier7_9_indigenous_ritual_relational_graphs.md` + `papers/tier7_9/` (`16` verified PDFs) — **`61` total verified PDFs (`%PDF-` + SHA-256)**

---

## Tier 1 — Sub-Canopy Linear & Enclosure Earthworks (`1 m` Bare-Earth LiDAR `dem1a_png@z17`)
- [ ] **Ancient Highways & Sunken Mountain Roads (`古代官道` / `鎌倉街道` / `堀割道`)**
  - **Signature**: Ruler-straight `9–12 m` Imperial *Ritsuryō* highway cuts (*Tōsandō*, *Tōkaidō*, *San'indō*) and medieval *horiwari* holloways with parallel flanking embankments under forest canopy.
  - **Method**: Multi-scale directional Radon / Steger ridge-trench lineament detector on `dem1a_png@z17` negative openness + cross-sectional profile matching; veto modern `experimental_bvmap` roads/forest tracks (`rdCtg`, `rnkWidth`) and powerline corridors.
- [ ] **Edo-Period Domain Border Ramparts, Boar Walls & Checkpoints (`藩境塚` / `猪垣` / `関所跡`)**
  - **Signature**: Periodic chains of conical boundary mounds (*sakaitzuka*) spaced every `50–100 m` along ridgelines, kilometer-scale stone/earthen *shishigaki* walls, and mountain pass barrier terraces (*sekisho*).
  - **Method**: Point-chain periodicity detector along watershed ridgelines on `dem1a_png@z17` + historical provincial/domain boundary (`旧国界・藩界`) proximity prior on `kjmapw` `2man`.
- [ ] **Lowland Medieval Fortified Manor Houses (`館跡` / `環濠屋敷` / `方形館`)**
  - **Signature**: Square/rectangular `40–100 m` single- or double-moated compounds (*hōkei-yakata*) and earthen *dorui* rims in alluvial basins/terraces, often leveled during postwar *kōchi-seiri* paddy consolidation.
  - **Method**: Fuse `±0.25 m` micro-relief detrended `dem1a_png@z17` + GSI `swale` (`明治期の低湿地`) + pre-consolidation `ort_USA10` (1945–50 US Military aerials) rectangular soilmarks/cropmarks + `kjmapw` `2man` square moat/hedgerow enclosures.
- [ ] **Jōri Grid & Buried Ancient Canal Networks (`条里制遺構` / `旧河道・廃用水・マンボ`)**
  - **Signature**: `~109 m` (*1 chō*) orthogonal Nara/Heian field divisions, relict levees, and subterranean Edo irrigation tunnels (*mambō* / *sosui* shaft alignments).
  - **Method**: 2D FFT / Hough grid-pitch periodicity on `ort_USA10` + `2man` vs. modern consolidated paddies, plus linear pit-chain detection (`マンボ` air shafts) on `1 m` LiDAR.

---

## Tier 2 — Vanished Industrial, Military & Transport Infrastructure (2D Map/Aerial + `1 m` LiDAR Fusion)
- [ ] **Abandoned Forest & Mine Railways + Aerial Ropeways (`森林鉄道` / `鉱山軌道` / `索道跡`)**
  - **Signature**: Dashed narrow-gauge rail/tramway lines on `00`/`01`/`02` Imperial/postwar maps that vanished by `03`/today, paired with constant-grade contour bench cuts, switchbacks, tunnel portals, masonry bridge abutments, and ropeway (*sakudō*) pylon pads in `1 m` LiDAR.
  - **Target Regions**: Tenryū/Misakubo, Kiso, Yanase (Kōchi), Chichibu, Ashio/Besshi/Ikuno/Chikuhō mining valleys.
- [ ] **Vanished Brick Kilns, Climbing Pottery Kilns & Tatara Ironworks (`煉瓦窯` / `登り窯` / `たたら製鉄・炭窯跡`)**
  - **Signature**: Stepped hillside chamber scars (`登り窯` in Seto/Mino/Tokoname/Bizen/Karatsu/Arita), Meiji brickworks glyphs, and dense clusters of `4–8 m` oval charcoal-kiln pits (*sumigama*) + *kanna-nagashi* iron-sand sluicing channels in Chūgoku/Tōhoku mountains.
  - **Method**: Pit-cluster & stepped-slope morphology specialist on `dem1a_png@z17` + pre-war kiln/factory map symbols.
- [ ] **WWII Homeland Defense Fortifications (`本土決戦陣地` / `掩体壕` / `高射砲陣地` / `地下軍需工場`)**
  - **Signature**: Censored/omitted from wartime `01` Imperial maps, but crisp in **1945–50 `ort_USA10` B-29 reconnaissance aerials** + surviving `1 m` LiDAR earthworks: horseshoe aircraft revetments (*entaigō*), hexagonal 6-gun flak batteries (*kōshahō*), coastal cave battery portals, trench networks, and underground munitions tunnel spoil fans.
  - **Method**: Dual-branch detector pairing `ort_USA10@z17` + `dem1a_png@z17` RRIM around wartime airfields and coastal headlands (Kantō,靜岡/Enshū-nada, Kyūshū).
- [ ] **Meiji–Taishō Watermills & Micro-Hydro Works (`水車` ⚙️ / `旧発電所導水路・沈砂池`)**
  - **Signature**: Waterwheel cog symbols on `1880–1924` maps (`Kanto_Rapid@z17` + `kjmapw` `2man`/`00`) along mountain streams with surviving stone headraces, settling basins, and wheel pits under valley forest.

---

## Tier 3 — Entire Vanished Settlements (`廃村` / `消滅集落` / `旧宿場`)
- [ ] **Postwar Mountain *Haison* & Charcoal/Forestry Hamlets (`廃村` / `消滅集落`)**
  - **Signature**: Multi-building hamlet clusters (`5–40` roof ticks + place name + footpath network) on `2man`/`00`/`01`/`02` maps where modern GSI `experimental_bvmap` has `0` buildings within `300 m`, while `1 m` LiDAR shows flights of stone house-pad terraces (*ishigaki*), abandoned terraced paddies (*tanada* under mature conifer canopy), and unmerged village shrines/cemeteries.
- [ ] **Dam-Margin & Relocation Ghost Hamlets (`ダム水没離村集落の上段遺構`)**
  - **Signature**: Upper-slope shrines, stone stairways, schoolhouses (`文`), and temple precincts perched `5–40 m` above maximum reservoir pool elevation around 1950s–70s dams (e.g., Sakuma, Kusaki, Tokuyama, Ikawa, Yūbari).

---

## Tier 4 — High-Resolution Cartographic & Multi-Epoch Aerial Unlocks
- [ ] **1880–86 NARO *Jinsoku Sokuzu* (`Kanto_Rapid@z17` Full-Color French-Style 1:20k Survey)**
  - **Scope**: Full Kantō plain color sheet sweep at native `z=17` to detect **pre-*Jinja-Gōshi* (1906–12) merged/abolished village shrines & wayside *hokora***, **stone monuments (`碑`)**, **river ferry landings (`渡` / `河岸`)**, and **early Meiji tea/mulberry estates**.
- [ ] **Pre-Conifer Aerial Change Detection (`ort_riku10` 1936–42 + `ort_USA10` 1945–50 + `ort_old10` 1961–69 vs. Modern Ortho)**
  - **Scope**: Before 1960s *sugi/hinoki* monoculture closed Japan's mountain canopy, bare grass/coppice ridges exposed stone alignments, *kofun* keyhole baileys, and *yamajiro* radial moat trenches (*unejō-tatebori*) directly to overhead imagery—enabling a **3-modality (`Map + Pre-Conifer Aerial + 1m LiDAR`)** detector.

---

## Tier 5 — Prehistoric Jōmon (`縄文`) & Yayoi (`弥生`) Signatures
- [ ] **Horseshoe & Ring Shell Middens (`馬蹄形貝塚` / `環状貝塚`) via Paleoshoreline + White `CaCO₃` Soilmarks + `1 m` LiDAR**
  - **Signature**: `80–200 m` penannular (horseshoe-shaped) raised rims (`0.4–3.0 m` relief around a flat central plaza `中央広場`) perched on `15–30 m` Pleistocene upland bluffs overlooking drowned **Jōmon Marine Transgression (`縄文海進`, ~6,000 BP)** tidal inlets; on plowed dry-fields in `ort_USA10` (1945–50) / `ort_old10` / winter leaf-off ortho, crushed shell creates **bright white `CaCO₃` ring soilmarks** against dark *kuroboku* volcanic ash soil, often paired with Meiji `2man` / `Kanto_Rapid` `貝塚` toponyms.
- [ ] **Circular Earthwork Cemeteries (`周堤墓` / `環状土籬` — Hokkaidō & Northern Tōhoku Late Jōmon)**
  - **Signature**: Doughnut-shaped earthen bank-and-pit rings (`10–75 m` diameter, outer embankment `1–5 m` high enclosing a *concave* sunken burial pit—topographically inverse to convex Kofun mounds) preserved under forest canopy on `dem1a_png@z17`.
- [ ] **Unplowed Forested Pit-Dwelling Clusters (`竪穴住居跡群の窪み` — Hokkaidō, N. Tōhoku & High Chūbu)**
  - **Signature**: Swarms of `10–100+` saucer-shaped circular/oval depressions (`5–12 m` wide, `0.3–1.2 m` deep) on never-plowed forested river/coastal terraces, resolved via high-pass negative openness / sky-view factor on `0.01 m`-vertical `dem1a_png@z17`.
- [ ] **Jōmon Obsidian Mining Pit-Fields (`黒曜石採掘抗群`) & Ceremonial *Morido* Mounds (`盛土遺構`)**
  - **Signature**: Dense cratered slope fields (`3–10 m` pits + downslope crescent spoil rims, e.g., Kirigamine/Yatsugatake/Shirataki/Kōzushima rhyolite domes) and paired/arc ceremonial *morido* mounds (`1–3 m` relief) flanking terrace-edge plazas.
- [ ] **Jōmon Coastline & Springhead Predictive Prior (`縄文海進` Paleogeomorphic Mask)**
  - **Method**: Fuse GSI `lcm25k` (`台地・段丘` upland vs. `沖積低地` Holocene floodplain) + `dem1a_png` `+3–5 m` paleobay inundation + valley-head spring (`谷津頭`) geometry to focus prehistoric sweeps onto the exact `100 m` bluff-rim zone where Jōmon settlements cluster.

---

## Tier 6 — Giant Boulders, Sacred *Iwakura* Megaliths (`磐座・巨石`), Rock Shelters & *Ishichōba* Quarries
- [ ] **Sub-Canopy Giant Boulders, Granite Tors & Sacred *Iwakura* (`磐座` / `巨石群` / `立石` / `ご神体岩`)**
  - **Resolution Physics**: While isolated loose boulders `< 2–3 m` are smoothed or TIN-filtered as above-ground objects in `1 m` DEMs, **bedrock tors, corestone megalith clusters, and *Iwakura* outcrops `>= 5–30 m` wide and `2–15 m` tall** survive GSI `dem1a_png@z17` ground classification as **ultra-steep (`45°–80°`), ultra-high positive-openness (`地上開度`) micro-pinnacles (`4–25 px`)** protruding abruptly from smooth `12°–28°` colluvial slopes (unlike `∴` Kofun's gentle `20°–32°` earthen domes or `⛫` *Yamajiro*'s flat `< 10°` *kuruwa* pads).
  - **4-Way Multimodal Fusion**:
    1. **`dem1a_png@z17` Micro-Pinnacle Filter**: Narrow-radius Top-Hat (`r = 3–12 m >= 2.0 m`) + `p95` local slope `>= 45°` + surrounding-hillside smoothness gate.
    2. **Pre-War Cartography (`kjmapw` `2man`/`00`/`01`)**: Mountain `⛩` shrines lacking a flat building terrace (where a giant *Iwakura* boulder *is* the *goshintai*), crag/outcrop hachures (`露岩`), and micro-toponyms (`大岩`, `立石`, `天狗岩`, `烏帽子岩`, `舟石`, `鏡岩`, `不動岩`, `磐座`).
    3. **Geological Host-Rock Prior (AIST GSJ Seamless 1:200k Geological Map XYZ)**: Restrict/upweight Biotite Granite (`花崗岩` corestone belts: Rokkō, Mikawa/Ina/Ena, Kasagi/Kizu, Setouchi, Abukuma), welded tuff (`溶結凝灰岩`: Izu, Aso, Yabakei), and chert/limestone knolls (`チャート・石灰岩`).
    4. **Pre-Conifer 1945–50 `ort_USA10` Aerials**: Bright exposed rock albedo + hard cast shadows on grassy post-war hillsides before 1960s *sugi/hinoki* canopy closure.
- [ ] **Jōmon Astronomically/Ritually Aligned Megaliths & Gorge Rock Shelters (`縄文巨石遺構・岩陰遺跡`)**
  - **Signature**: Split/clustered granite & welded-tuff megalith alcoves (e.g., Gifu *Kanayama* `金山巨石群` archetype) and vertical `> 60°` cliff-foot overhang benches (`岩陰・洞穴遺跡`) facing south/southeast above mountain river confluences.
- [ ] **Sengoku–Early Edo Castle Megalith Quarries (`石丁場` / `残念石` / `修羅道`)**
  - **Signature**: Forested granite slopes (Izu `伊豆石丁場群`, Setouchi/Shōdoshima, Kasagi/Kizu, Mikawa) scarred by stepped extraction craters, abandoned `4–12 m` split megalith blocks, and straight downhill haulage chutes (`修羅道`) leading toward rivers or harbors.

---

## Tier 7 — Indigenous Fortifications (*Chashi* / *Gusuku*), Ritual Alignments, Warhorse Corrals, *Fūketsu* Silk Caves & Maritime Relics
- [ ] **Hokkaidō Ainu *Chashi* (`チャシ跡` — 16th–18th c. Trench-Cut Promontories)**
  - **Signature**: Semicircular, rectangular, or double arc trenches (`壕`, `15–80 m` wide, `1–4 m` deep) slicing across coastal/river bluff noses under dense *sasa* bamboo-grass & forest—completely unprinted on early maps, razor-sharp on `dem1a_png@z17`.
- [ ] **Ryūkyū *Gusuku* & Sacred *Utaki* (`グスク跡` / `御嶽` — Okinawa & Amami Subtropical Jungle)**
  - **Signature**: Curvilinear Ryūkyūan coral-limestone dry-stone ramparts (`石積城壁`) and cliff-alcove *Utaki* sanctuaries hidden beneath dense banyan/subtropical canopy.
- [ ] **Ritual Mound Micro-Architectures (`富士塚` Miniature Fujis, `十三塚` 13-Mound Lines, `経塚` Summit Sutra Mounds & `一里塚` Paired `3.93 km` Highway Mounds)**
  - **Signature**:
    - **`富士塚`**: `5–15 m` conical Edo *Fujikō* lava-rock mounds inside Kantō groves.
    - **`十三塚`**: Periodic linear rows of `13` small (`3–6 m`) mounds spaced `4–8 m` apart along medieval/Edo village boundaries (a literal 13-tooth spatial comb filter on `1 m` LiDAR).
    - **`一里塚`**: Paired `5–10 m` mounds flanking old highway (`旧街道`) alignments at `~3.93 km` (*1 ri*) intervals.
    - **`経塚`**: Compact `3–8 m` Heian stone/earthen sutra mounds crowning sacred mountain summits.
- [ ] **Shogunal Warhorse Pastures & Earthen Corrals (`牧` / `野馬土手` *Nomadote* & `捕込` *Uchikomi*)**
  - **Signature**: `2–5 m` tall linear earthen ramparts, V-ditches, and funnel-shaped stone/earth corrals built across Kantō (`小金牧` / `佐倉牧` / `嶺岡牧` on `Kanto_Rapid@z17` + `dem1a_png@z17`) and Tōhoku (`南部藩牧`) to herd semi-wild samurai warhorses, surviving fragmentarily inside suburban woods.
- [ ] **Meiji–Taishō Silkworm Cold-Storage Caves (`蚕種貯蔵風穴` / `氷穴`), Lava-Tube Skylights & Karst Dolines (`ドリーネ・鍾乳洞口`)**
  - **Signature**: Dry-stone walled cold-air talus vents (*fūketsu*) built during the `1870–1925` silk boom and abandoned in mountain forests, plus volcanic lava-tube collapse funnels (Mt. Fuji/Aso) and limestone karst sinkholes/cave mouths (Akiyoshidai, Hiraodai, Chichibu, Shikoku, Kitakami) that also host Paleolithic/Jōmon cave sites.
- [ ] **Cliff-Cut Chamber Tomb Galleries (`横穴墓群` / *Yokoanabo*)**
  - **Signature**: Periodic horizontal rows of scalloped forecourt ledges (`前庭部`) and talus fans cut into `35°–65°` tuff/sandstone bluffs (`6th–7th c.`, e.g., Tama, Bōsō, Musashi, Iwaki, Higo).
- [ ] **Feudal Naval Boat Basins (`御船入` / `舟入跡`), Prewar Salt Pans (`塩田跡`) & Stone Intertidal Fish Weirs (`石干見` *Ishihimi*)**
  - **Signature**: Rectangular silted castle/domain galley docks (`swale` + `2man` + `1 m` LiDAR) and `100–400 m` horseshoe stone tidal-flat fish traps visible in low-tide `ort_USA10` / `seamlessphoto` across Ariake, Setouchi, and Ryūkyū.

---

## Tier 8 — Pure Map + Multi-Epoch Aerial Discoveries (`Zero-LiDAR` — Flat, Paved, Submerged & Non-DEM1A Regions)
- [ ] **Plowed-Flat Buried Monuments via Cropmarks & Soilmarks (`削平古墳周濠` / `古代寺院・国府郡衙区画`)**
  - **Signature**: Zero surface relief (`0.0 m` on LiDAR), yet dark moisture-retaining keyhole moats (`周濠`) and cardinal-aligned (`N–S`) ancient temple/provincial-capital ditch compounds (`国分寺` / `郡衙`) appear sharply in pre-drainage `ort_USA10` (1945–50), `ort_old10` (1961–69), and `gazo1` (1974–78), reinforced by Meiji `2man` micro-toponyms (`堂ノ前`, `塔ノ本`, `大門`, `礎`).
- [ ] **1906–12 *Jinja Gōshi* Abolished Lowland Grove Shrines (`明治神社合祀の廃社跡`)**
  - **Signature**: Over `70,000` village shrines merged by state decree (`1906–12`): `⛩` printed on `1880–98` (`2man` / `Kanto_Rapid@z17`), absent by `1920` (`00`) and today, where a tiny flat remnant sacred camphor/cedar tree clump (*chinju-no-mori*) or stone shrine-corner survives in `seamlessphoto` amidst paddies or suburbs.
- [ ] **Urban Paved-Over Ghosts (`惣構え外堀` Filled Moats, `枡形・鍵の手` Castle Street Kinks, `遊廓` Walled Grids, `旧競馬場` Oval Tracks & `扇形機関庫` Roundhouses)**
  - **Signature**: Completely paved (`0 m` relief), detected by projecting `Tokyo5000@z17` / `2man` / `01` / `ort_USA10` onto modern `bvmap` parcel & street-curvature topology (curved moat alleys, L-shaped *masugata* traps, `1–1.6 km` elliptical prewar racecourse streets, turntable arcs, horse-drawn/human-pushed tramways `馬車鉄道・人車軌道`).
- [ ] **River Ferry Crossings (`渡船場` / `舟橋`) & Surviving Riverbank Stone Lanterns (`常夜燈` / `雁木`)**
  - **Signature**: `渡` / dashed ferry lines on `2man`/`00` + pre-bridge slipways on `ort_USA10` paired with surviving riverbank stone stairways (*gangi*) or tall stone *jōyatō* beacons in high-zoom ortho.
- [ ] **Multi-Epoch Surviving Pre-War Wooden Architecture (`1936 ort_riku10 -> 1947 ort_USA10 -> 1975 gazo1 -> 2026 Ortho`)**
  - **Signature**: Roof footprints & ridge orientations continuously unchanged across 90 years of aerials—automatically pinpointing uncataloged pre-war *machiya*, *kura* earthen storehouses, sake breweries, and wooden station/school buildings that survived both 1945 air raids and postwar scrap-and-build.
- [ ] **Shallow-Water & Drought-Exposed Relics (`沈船防波堤` Hull Breakwaters, `ダム湖底遺構`, Submerged Piers & Coastal Quarry Platforms)**
  - **Signature**: Near-IR topographic LiDAR (`1064 nm`) masks water as NoData `(128, 0, 0)`, whereas optical aerials (`ort_USA10`, `gazo1`, drought-year `nendophoto` / `seamlessphoto`) penetrate clear shallows (`0.5–6 m`) to reveal scuttled WWII concrete/steel ship-hull breakwaters (`沈船防波堤`), coastal wave-cut stone quarries (`海蝕台石切場`), Lake Biwa/Setouchi submerged ruins, and pre-inundation dam-floor bridges/villages.
- [ ] **Multi-Century Living Botanical Monuments (`鎮守の森` / `旧街道松並木・杉並木` / `屋敷林`)**
  - **Signature**: Canopy polygons continuously intact from `1880s Kanto_Rapid` through `1945 -> 1975 -> 2026` inside otherwise cleared plains.

---

## Tier 9 — Relational Landscape Graph & Cross-Class Discovery Engines (`Node A × Node B → Hidden Node C`)
- [ ] **1. Syncretic Stratigraphy ("Shrines as Time Capsules")**
  - **`Meiji Lowland ⛩` × `1 m Micro-Dome / 1945 Moat Cropmark` → `Unregistered Kofun (古墳神社)`**: Floodplain shrines (including `1906–12` abolished *Jinja Gōshi* groves) frequently sit atop unrecorded burial mounds spared from paddy leveling.
  - **`Terrace-less Mountain ⛩` × `Granite/Tuff Belt` → `Sacred Iwakura Megalith (磐座) or Prehistoric Solar Outcrop`**: When a historical `⛩` lacks any cut building pad in `1 m` LiDAR, search `30–80 m` upslope for a steep `>= 5 m` rock pinnacle serving as the *goshintai*.
- [ ] **2. Sengoku Viewshed Relay & Sacred Axial Ray-Casting (`Line-of-Sight & Azimuth Graphs`)**
  - **`⛫ Yamajiro A` ↔ `Blocked DEM Ridge` ↔ `⛫ Yamajiro B` → `Hidden Smoke-Signal Fort (狼煙台 / 繋ぎの城)`**: Compute `1 m` DEM intervisibility graphs across castle clusters; wherever two allied forts lack direct line-of-sight, test minimal-hop intermediate summits for `15–25 m` single-ditch beacon forts too subtle for blind wide-area thresholds.
  - **`⛩ Sandō Staircase Azimuth Ray` → `Forgotten Mountain Okumiya (奥宮) / Summit Kyōzuka (経塚) / Solstice Target`**: Project the vector of cut stone approaches (*sandō*) upslope from lowland *satomiya* shrines to locate lost upper sanctuaries along the ridge axis.
- [ ] **3. Paired Highland–Lowland Dual-Site Projection (`山城 ⛫` → `根小屋・居館 Valley-Mouth Manor`)**
  - Every wartime summit `⛫` *yamajiro* required a peacetime lord's residence (*negoya* / *kyokan*) at the ridge-toe slope break (`< 5°`, `300–900 m` downslope). Projecting down every newly discovered `1 m`-LiDAR `⛫` onto `ort_USA10` (1945–50) cropmarks + GSI `swale` recovers plowed-flat fortified manors (`方形館`) invisible in LiDAR alone.
- [ ] **4. Industrial Constellation Completion (`⚒ Mine` ↔ `⛩ Yama-Jinja` ↔ `炭窯 Charcoal Halo` ↔ `索道/軌道` ↔ `廃村/文`)**
  - Historic mines form a strict 5-node spatial grammar: adits/spoil (`⚒`) + uphill tutelary `山神社` (`⛩` above the portal) + `0.5–2 km` halo of `1 m`-LiDAR charcoal kiln pits (`炭窯`) + straight-line aerial ropeway pads (`索道`) / contour railway (`鉱山軌道`) + valley camp (`廃村` / `文`). Detecting any 2 nodes localizes the missing 3.
  - Similarly, link **`⛫ Castle Stone Walls` ← `舟入 Boat Dock` ← `修羅道 Slipway` ← `石丁場 Hidden Granite Quarry`** via river/slope least-cost paths.
- [ ] **5. Least-Cost Highway Interpolation + Periodic `3.93 km` Comb Filtering (`堀割道` + `渡船場` → `旧街道` + `一里塚` + `十三塚` + `関所`)**
  - Connect discontinuous `1 m`-LiDAR mountain holloways (`堀割道`) and Meiji river ferries (`渡`) via grade-constrained least-cost paths on `1 m` DEM, then run a `3.93 km` (*1 ri*) spatial comb filter along the reconstructed route to surface surviving uncataloged `一里塚` milestone mounds, pass barriers (`関所`), and boundary `十三塚`.
- [ ] **6. Micro-Climate & Paleo-Ecological Coupling (`桑畑 Mulberry Maps` × `Talus Funnels` → `風穴 Silk Cold-Caves`; `縄文海進 +3m` × `谷津頭 Springs` × `1945 CaCO₃ Soilmarks` → `Plowed-Flat Shell Rings`)**
  - Combine 1890s–1920s mulberry land-use density (`2man`/`00`) with north-facing volcanic/talus negative-openness pits on `1 m` LiDAR to pinpoint forgotten sericulture wind-storage caves (`蚕種貯蔵風穴`).
- [ ] **7. Reverse Geomorphology — Archaeoseismology (`Dated Ancient Grids/Mounds` × `1 m LiDAR Shear` → `Unmapped Paleo-Earthquake Fault Ruptures`)**
  - Invert the detector: measure `1–6 m` lateral kink offsets or vertical scarp steps slicing across dated straight `Jōri` field grids (7th–8th c.), `古代官道` highways, `Kofun` mounds, or Edo `野馬土手` ramparts to discover and date previously unmapped active fault ruptures (`考古地震学`).




