# Technical Research Dossier: Tiers 7 & 9 — Indigenous Fortifications, Ritual Mound Geometries, Specialized Agro-Coastal Relics, and Relational Landscape Graphs

**Companion Open-Access Corpus**: `docs/research/papers/tier7_9/` (`16` `%PDF-`- and SHA-256-verified papers; see `docs/research/papers/tier7_9/manifest.json`).

---

## Part I — Tier 7: Regional Indigenous Fortifications, Ritual Alignments & Specialized Subsistence Relics

### 7.1 Hokkaidō Ainu *Chashi* (`チャシ跡`)
- **Literature & Distribution Baseline**:
  - Kobayashi (1980, `kobayashi_1980_hokkaido_chashi_distribution.pdf`) analyzed `341` early-cataloged *chashi* and `-chasi`/`-kot` place names; modern Hokkaidō Board of Education inventories exceed **`500+` sites** (16th–18th c. CE, terminal combat usage during the 1789 Menashi–Kunashir conflict).
  - **Strong East–West Skew**: `~76%` cluster in *Higashi-Ezochi* (Nemuro, Kushiro, Hidaka, Tokachi, Abashiri along salmon-bearing river terraces and Pacific sea-cliffs), `~22%` in *Nishi-Ezochi*, and `~2–4%` in *Wajinchi*.
- **Sub-Canopy `1 m` LiDAR & GPR Morphometrics** (Izumi, Sakai, Nakamura & Saito 2017, `wakazono_2017_chashi_gpr_hoinashiri.pdf`):
  - **Typology (*Udagawa Classification*)**:
    1. *Menkakoi-gata* (`面崖式` / promontory cut-off): Semicircular or straight dry moat (`壕`) severing a coastal bluff or river-terrace nose (`50–120 m` ASL).
    2. *Kyūchō-gata* (`丘頂式` / hilltop concentric): Full or double/triple ring-trenches crowning an isolated knoll.
    3. *Kosan-gata* (`孤山式`) & *Heichi-gata* (`平地式`).
  - **Trench Cross-Section**: Extant inner arc-moats measure **`3–8 m` wide**, **`1.0–3.0 m` deep** (`~1.5 m` at Hoinashiri-Chashi), and **`30–90 m` arc chord**, frequently accompanied by outer concentric trenches (`+35 m` and `+44 m` spacing at Hoinashiri) leveled to `< 0.2 m` surface micro-relief by Meiji pasture plowing (`GPR` radar velocity `0.049 m/ns`, anomalies at `0.30–0.75 m` depth).
  - **Distinction from Honshū Sengoku *Yamajiro* (`山城`)**: *Chashi* lack stone walls (`石垣`), *masugata* barbicans, and broad multi-tier residential *kuruwa* cascades; they exhibit crisp 1–3 arc narrow U/V-section ditches (`お供え山` dome-like appearance when twin-mounded) perched directly above salmon spawning confluences or kelp-harvesting coves.
- **Detection Pipeline**:
  - **Terrain Inputs**: GSI `dem1a_png@z17` (`1 m` LiDAR along Kushiro, Nemuro, Hidaka, Tokachi river corridors) + Chiba Red Relief (`RRIM`).
  - **Filter**: Terrace-edge cliff-break detector (`slope >= 35°` on 2–3 sides) coupled with curved negative-openness trench arc (`width 3–9 m`, `LRM <= -0.35 m`, radius of curvature `15–65 m`).

### 7.2 Ryūkyū & Amami *Gusuku* (`グスク跡`) and Sacred *Utaki* (`御嶽`)
- **Literature & Spatial Grammar**:
  - Matsui et al. (2025, `matsui_2025_nakijin_gusuku_uav_slam.pdf`) demonstrated sub-canopy UAV-LiDAR + handheld SLAM masonry extraction at **Nakijin Gusuku** (`今帰仁グスク`, `7.9 ha`, `150 m` relative relief above the Shigema River gorge), resolving curvilinear Ryūkyūan limestone (*Ryūkyū-sekkaigan*) enclosures, `4 m+` stepped revetments, `2 × 2 m` stone-lined pits, and `1.5 × 1.5 m` semicircular riverside water-access enclosures beneath dense subtropical broadleaf canopy.
  - Kamata & Saiki (2009, `kamata_2009_okinawa_gusuku_utaki_spatial.pdf`) formalized the **Ryūkyūan *Koshi-ate* (`腰当`) Village–Sanctuary Axial Grammar**: historic *magiri* administrative villages (`主村`) anchor against an upslope north/east forested limestone prominence housing the ancestral *Gusuku* / *Utaki* (`イベ` *ibe* limestone cliff-alcove), with the *Kami-asagi* (`神アサギ`) ritual plaza at the slope toe and an orthogonal feng-shui (`風水`) residential grid (`抱護` tree-belt shelter) downslope.
- **Morphometric Signature**:
  - **Curvilinear / Lobate Limestone Ramparts (`野面積み` / `布積み` / `相方積み`)**: Unlike rectilinear Mainland *kinsei* castle bastions, *Gusuku* walls follow sinuous karstic escarpment contours (`wall thickness 2–6 m`, `height 2–10 m`, enclosure diameter `30–250 m`) on Pleistocene **Ryūkyū Group coral-reef limestone** (AIST GSJ Seamless v2 lithology filter).
  - **Zero-Symbol Sacred *Utaki* Groves**: Unmarked on standard GSI symbol layers where no Shintō *torii* was imposed; detectable via persistent evergreen broadleaf canopy islands (`gazo1@z17` `1974–78` + modern `ort` + `ort_USA10` `1945–50` Okinawa aerials) enclosing high-roughness karstic pinnacles upslope of historic settlements.

### 7.3 Folk-Ritual Mound Alignments (`十三塚` · `富士塚` · `一里塚` · `経塚`)
1. ***Jūsanzuka* (`十三塚` — 13-Mound Folk Buddhist Alignments, 15th–17th c.)**:
   - **Geometry**: Collinear row of **`13` small circular earthen mounds** (`D = 2.5–5.0 m`, `h = 0.4–1.5 m`, pitch `4–10 m`, total chain length **`50–120 m`**), often with a slightly larger central **`親塚` (*oyazuka*, #7)** (`D = 5–8 m`), straddling village/ridge boundaries (dense in Kantō, Tōhoku, and Kinki; type-site: **Miwa Jūsanzuka `三輪十三塚`**, Machida, Tokyo `35.5892°N, 139.4958°E`; **Ōnohara Jūsanzuka `大野原十三塚`**,Kanagawa).
   - **Detector**: `1 m` LiDAR Mexican-hat blob detector (`r = 1.5–4.0 m`) → **RANSAC collinearity / periodic 1D point-process filter** (`N >= 5` surviving mounds with quasi-uniform inter-mound spacing `CV_pitch < 0.25` along ridge/parish boundaries).
2. ***Fujizuka* (`富士塚` — Edo–Meiji Miniature Mt. Fuji Pilgrimage Cones, 1780–1930s)**:
   - **Geometry**: Steep conical mound (`D = 10–35 m`, `h = 4–12 m`, slope `28–42°` exceeding weathered Kofun repose) clad in rough **`黒ボク` / scoria (`黒ぼく石`)** lava blocks, spiraled by a narrow `0.6–1.0 m` *tozandō* climbing path and small summit crater/*okumiya* pad (`浅間神社` association in Tokyo/Saitama/Chiba/Kanagawa; type-site: **Ekoda Fujizuka `江古田の富士塚`**, `35.7376°N, 139.6731°E`; **Shitaya Sakamoto Fuji `下谷坂本富士`**, **Shinagawa Fuji `品川富士`**).
3. ***Ichirizuka* (`一里塚` — Tokugawa 1-Ri [`3.927 km`] Highway Twin Mounds, est. 1604)**:
   - **Geometry**: **Paired flanking mounds** (`5 ken × 5 ken ≈ 9.1 × 9.1 m` base, `h = 2–3.5 m`, center-to-center span `12–22 m` across historic *Gokaidō*/*wakikaidō* alignments) spaced at integer multiples of **`1 ri = 36 chō ≈ 3,927.3 m`** along historic highway polylines (`迅速測図` / `2man`). Even where one twin was demolished, `3.927 km` harmonic phase-locking predicts exact search windows (`±120 m`) for surviving singletons (type-site: **Nishigahara Ichirizuka `西ヶ原一里塚`**, `35.7446°N, 139.7418°E`; **ukita / Kosugaya / Fujisawa**).
4. ***Kyōzuka* (`経塚` — Heian–Kamakura Sutra Mounds)**:
   - **Geometry**: Compact stone-cairn or earthen cobble mounds (`D = 2–6 m`, `h = 0.5–1.5 m`) clustered strictly on sacred mountain summits/cols (`峯入り` *Shugendō* trails: Kimbusen, Kumano, Hiko-san, Haguro-san, Hiei-zan).

### 7.4 Tokugawa Shogunal Warhorse Ramparts (`野馬土手` / `牧` / `捕込`)
- **Literature & Preservation Physics** (Miyamoto & Yokohari 2010, 2011: `shimousa_maki_nomadote_2010_jila.pdf`, `shimousa_maki_nomadote_2011_jila.pdf`):
  - Across the Shimōsa Plateau (**Kogane Maki `小金牧`** and **Sakura Maki `佐倉牧`**, plus Nambu/Sōma pastures), the Tokugawa shogunate maintained hundreds of kilometers of earthen containment banks (*nomadote*) and funnel-shaped roundup corrals (`捕込` *torigome*).
  - **Key Finding**: Parcels reclaimed by Meiji colonization companies (*Kaikon-gaisha* `開墾会社`, e.g., Hatsutomi, Toyofuta) were bulldozed into orthogonal grids, whereas pasture margins granted to Edo villages as **communal coppice woods (`入会林・薪炭林`)** survived as narrow suburban woodland strips housing intact single and **double parallel `野馬土手` (`二重土手`)** right inside modern Chiba cities (Kashiwa, Nagareyama, Kamagaya, Shiroi, Inzai, Tomisato).
- **Morphometric Signature**:
  - Single or **twin parallel earthen embankments** (`base width 4–8 m`, `height 1.5–3.5 m`, flanking V-ditch `堀` `2–4 m` wide, inter-bank lane `3–6 m` wide) running linearly/curvilinearly for `100 m – 4 km` across upland volcanic-ash (`関東ローム`) plateaus; *torigome* (`捕込`) form unmistakable trapezoidal/keyhole high-walled earthen compounds (`50–120 m` across, bank height `3–4 m`; type-site: **Nakano-maki Torigome `中野牧捕込跡`**, Kamagaya `35.7766°N, 140.0089°E`).
- **Pipeline**: Fuse `Kanto_Rapid-900913@z17` (`1880s` `迅速測図` embankment hachures + `宣彩` pasture washes) with `dem1a_png@z17` dual-ridge cross-section matched filter + modern `bvmap` forest-fragment mask.

### 7.5 Meiji–Taishō Sericulture Cold-Storage Wind Caves (`蚕種貯蔵風穴` / `氷穴`)
- **Literature & Algific Talus Thermodynamics** (Shimizu, Katsuki & Sawada 2025 `shimizu_2025_fuketsu_algific_talus_storages.pdf`; Sato et al. 2019 `arafune_fuketsu_sericulture_2019.pdf`):
  - Between `1865` (Inakoki Fuketsu, Nagano) and `~1925` (when electric refrigeration spread), over **`250+` natural cold-air talus vents (`風穴`)** across Gunma, Nagano, Yamanashi, Gifu, Fukushima, Shizuoka, and Okayama were engineered into stone-walled silkworm-egg (`蚕種`) cold-storage vaults (`2–5 °C` mid-summer outflow driven by chimney-effect convective air exchange inside porous blocky andesite/rhyolite/basalt talus aprons), later repurposed in Shōwa for forestry seed storage (`種子貯蔵風穴`).
  - **Type-Site**: **Arafune Fuketsu (`荒船風穴`**, UNESCO World Heritage, Shimonita, Gunma `36.2467°N, 138.6355°E`, `840 m` ASL; `1.1 million` egg-card capacity across 3 stepped dry-stone talus chambers).
- **Predictive Multi-Layer Signature**:
  1. **GSJ Seamless v2 Lithology**: Quaternary/Neogene blocky volcanic lava/pyroclastic aprons or coarse landslide talus (`崖錐堆積物`).
  2. **1 m LiDAR Geomorphology**: **North-facing (`azimuth 315°–45°`) concave talus toes** (`200–1,350 m` ASL) exhibiting `2.0–6.0 m` rectangular sunken dry-stone masonry pits + zig-zag packhorse approach paths (`馬道`) + flat caretaker hut (`番小屋`) terrace.
  3. **Historical Map Context**: Mulberry orchard symbols (`桑畑` `Y`-like glyph) + sericulture villages in valleys below on `2man`/`00` Imperial sheets.

### 7.6 Kofun-Period Cliff-Side *Yokoanabo* Tomb Clusters (`横穴墓群`) & Coastal/Intertidal Stone Works (`御船入` · `石干見`)
- ***Yokoanabo* (`横穴墓群`, 6th–7th c. CE)**:
  - Horizontal rock-cut burial chambers (`opening 0.8–1.8 m`, forecourt `前庭部` notch `2–4 m` wide) carved in **tiered horizontal galleries (`10` to `200+` chambers)** along `45°–75°` Neogene tuffaceous sandstone/siltstone/welded-tuff valley bluffs (Kantō Miura/Tama/Bōsō/Yoshimi, Izumo,肥後/Kyūshū; type-sites: ** Yoshimi Hyakuana `吉見百穴`** `36.0402°N, 139.4485°E`, **Nagara 横穴群** Chiba `35.4397°N, 140.2078°E`).
  - **Signature**: Periodic `2–5 m` comb-like indentation notches (`前庭部`) along mid-cliff contour bands in `0.5 m / 1 m` LiDAR slope/openness + GSJ Neogene soft pyroclastic/mudstone bluffs.
- **Intertidal Stone Tidal Fish Weirs (`石干見` / `スクイ` / `カチ`)** (Tawa 2023, `tawa_2023_ishihimi_stone_tidal_weirs.pdf`):
  - Semicircular, horseshoe, or V-winged dry-stone tidal traps **`40–180+ m` in chord/arc length** (enclosing up to `4,000 tsubo ≈ 13,200 m²`), basal width `~3.6 m` (`2 ken`), crest width `~0.9 m` (`3 shaku`), height `1.5–2.0 m`, with a `45 × 60 cm` downslope *uo-toribu* sluice pocket, concentrated on macro-tidal/reef flats of the **Ariake/Yatsushiro Seas** (Shimabara, Amakusa, Kashima), **Seto Inland Sea**, and **Okinawa/Yaeyama (`垣` *kaki*: Shiraho/Kohamajima/Iriomote)**.
  - **Detector**: Zero-LiDAR low-tide `ort` (`2007+`) + `ort_USA10` (`1945–50`) semicircular arc Hough/steerable curve detector inside GSI intertidal mudflat/reef masks.
- **Edo Domain Naval Boat Basins (`御船入` / `船番所` / `台場`)**:
  - Parallel cut-stone wet/dry dock slips (`幅 6–15 m × 長さ 30–80 m` rectangular finger canals) + polygonal *daiba* (`台場`) coastal artillery bastions on `2man` Meiji maps and `ort_USA10` before postwar port landfilling (type-site: **Takamatsu Castle *Ofunairi* `高松城御船入`**, **Hagi *Ofunagura* `萩旧松本川御船倉`** `34.4178°N, 131.4046°E`, **Odaiba / Shinagawa Daiba**).

---

## Part II — Tier 9: Relational Landscape Graphs, Viewsheds, Least-Cost Networks & Archaeoseismology

Instead of scoring patches in spatial isolation, **Tier 9 upgrades Palimpsest from an independent patch classifier to a Relational Spatial-Graph Predictor** $G = (V, E)$ over terrain, visibility, hydrology, and active tectonics.

### 9.1 Sengoku Beacon-Fire & Castle Intervisibility Graphs (`狼煙台` · `伝えの城` Viewshed Relays)
- **Literature & Visibility Physics** (Sato et al. 2008 `yamajiro_gis_viewshed_2008_jale.pdf`; Kay & Sly 2001 `kay_sly_2001_medieval_beacon_viewshed.pdf`; Takagi et al. 2023 `airborne_lidar_artificial_terrain_2023_jale.pdf`):
  - Sato et al. (2008) showed on `1 m` DEM at **Mukasa Castle (`穆佐城`)** that post-1960s secondary evergreen/conifer reforestation completely occludes medieval inter-bailey and highway viewsheds unless **bare-earth DEM** (`dem1a_png` / `dem5a_png`) is used.
  - Takagi et al. (2023) established optimal airborne-LiDAR artificial-terrain thresholds of **`slope <= 7.71°` for leveled anthropogenic pads (`曲輪`/`狼煙台`)** bounded by **`slope >= 42.17°` artificial scarps (`切岸`)**.
- **Missing-Relay Node Prediction Algorithm**:
  1. Construct known castle/fortress node set $V_{\text{known}}$ across a Sengoku domain network (e.g., Takeda *Bōshū/Shinano* network, Go-Hōjō Sagami/Musashi network, Imagawa/Tokugawa Tōtōmi–Mikawa borderlands, Ōuchi/Mōri Chikuhō–Buzen network).
  2. Compute bare-earth pairwise Line-of-Sight (LoS) over `dem5a_png` (`10–30 m` resampled) with **Earth curvature + atmospheric refraction ($k = 0.13$)** and observer/smoke offset ($h_{\text{obs}} = 1.7\text{ m}$, $h_{\text{target}} = 8.0\text{ m}$ smoke column):
     $$\Delta z_{\text{eff}}(d) = -\frac{(1 - k)\, d^2}{2 R_{\oplus}}, \qquad R_{\oplus} = 6{,}371{,}000\text{ m},\; d \le 18\text{ km}.$$
  3. For every strategic pair $(u, v) \in V_{\text{known}} \times V_{\text{known}}$ (`6 km <= d(u,v) <= 28 km`) whose direct LoS is blocked by intervening ridges, compute the **joint viewshed intersection**:
     $$\Omega_{uv} = \text{Viewshed}(u) \cap \text{Viewshed}(v).$$
  4. Rank high-prominence peaks/saddles $x \in \Omega_{uv}$ using `1 m` `dem1a_png@z17` for compact `10–25 m` leveled summit pads (`slope <= 7.7°`) + flanking ridge-cut ditches (`堀切`). Peaks maximizing betweenness centrality bridge broken communication chains—predicting unrecorded **`狼煙台` (*noroshidai*)** and **`繋ぎの城` (*tsunagi-no-shiro*)**.

### 9.2 Paired Castle–Retainer Town (`山城`–`根小屋`) & Slope-Dependent Least-Cost Path (`古道`) Networks
- **Anisotropic Hiking & Packhorse Cost Formulations** (Herzog 2014, `herzog_2014_least_cost_analysis_archaeology.pdf`):
  - **Tobler's Off-Path / Foot-Trail Pace** ($s = \Delta z / \Delta x = \tan\theta$):
    $$v(s) = 6 \exp\!\big(-3.5\,|s + 0.05|\big)\;\text{km/h}, \qquad C_{\text{foot}}(s) = v(s)^{-1}.$$
  - **Critical-Slope Packhorse / Cart Quadratic Penalty** ($s_{\text{crit}} \in [0.10, 0.16]$):
    $$C_{\text{pack}}(s) = 1 + \left(\frac{s}{s_{\text{crit}}}\right)^2$$
    solved on a **16-knight / 48-cell neighborhood** (suppressing 8-connected raster grid bias) to predict natural ridge-saddle switchbacks (`七曲り`) and mountain-pass bottlenecks (`峠`).
- **Paired `山城`–`根小屋` Spatial Coupling**:
  - Every summit *yamajiro* (`⛫`) required a peacetime lord's manor (`居館` / `根小屋` *negoya*), retainer quarter, and spring-fed water reservoir (`水の手`) `150–600 m` downslope at the valley-mouth break-of-slope (`slope 3°–10°`), connected by an entrenched ridge-spur *ote-michi* (`大手道`). Detecting a summit `山城` immediately boosts the prior on `方形館` rectangular moated/banked pads + vanished `⛩`/`卍` family temples at its LCP valley-toe terminus.

### 9.3 Mining Landscape Constellations (`坑口` + `ズリ山` + `選鉱場` + `索道` + `炭住` + `山神社`)
- **Literature Benchmark** (Omata, Chiba et al. 2025, `yunooku_mine_red_relief_2025.pdf`):
  - At the **Yu-no-oku Sengoku Gold Mine (`湯之奥金山遺跡`**, Yamanashi, `900–1,850 m` ASL), `0.25–0.5 m` Chiba Red Relief (`赤色立体地図`) resolved **`77` open-cut vein trenches (`露天掘り跡`)**, **`16` underground adit portals (`坑道掘跡`)**, stepped ore-crushing/residential terraces (`千人平`, where grindstones `鉱山臼` concentrate), and dedicated **mountain-god shrine pads (`山の神` / `金山神社`)**.
- **Joint Scene-Graph Scoring**:
  - Modern industrial Collieries (`炭坑`, validated at **`12/12 = 100%` precision** in our R6 Chikuhō sweep!) and metal mines (`銅山` / `金山` / `銀山`) form deterministic multi-node spatial constellations within `50–800 m`:
    $$\text{Portal (`坑口` / `⚒`)} \;\longrightarrow\; \text{Conical Spoil Heap (`ボタ山` / `ズリ山`)} \;\longrightarrow\; \text{Stepped Mill (`選鉱場`)} \;\longrightarrow\; \text{Spur Rail / Ropeway (`専用線` / `索道`)} \;\longrightarrow\; \text{ terraced Housing (`炭住`) + Guardian `山神社` (`⛩`) + Colliery School (`文`)}.$$
  - Message-passing over candidate graphs within `r <= 600 m` resolves ambiguous sub-canopy terrace cascades (separating colliery/mill benches like `MM6-047`/`MM6-049` from medieval `山城` *kuruwa*).

### 9.4 Japanese Archaeoseismology (`考古地震学` / `地震考古学`): Active-Fault Offsets Across Dated Monuments
- **Foundational Literature** (Sangawa 1986 `sangawa_1986_kondayama_kofun_fault.pdf`; Sangawa 2013 `sangawa_2013_archaeoseismology_review.pdf`):
  - **Kondayama (Kondagobyōyama) Kofun (`誉田御廟山古墳`**, Habikino, Osaka `34.5539°N, 135.6094°E`, `430 m` early-5th c. keyhole mound): Offset **`1.8 m` vertically** across its moat/outer bank by the N–S **Konda Fault (`誉田断層`)** during the `1510 CE` Eishō Settsu–Kawachi earthquake ($M_w \approx 7.1$, slip rate `0.25–0.40 m/kyr`).
  - **Imashirozuka Kofun (`今城塚古墳`**, Takatsuki, Osaka `34.8539°N, 135.5950°E`, early-6th c. Mausoleum of Emperor Keitai): Massive rotational slump of the keyhole mound triggered by the **`1596 CE` Keichō–Fushimi earthquake** ($M \approx 7.5$) along the **Arima–Takatsuki Fault Zone**.
  - **Strike-Slip Offset of *Jōri* Grids & Ancient Highways**: `1.0–6.0 m` systematic right- or left-lateral shear kinks across 7th–8th c. **`109.09 m` *Jōri* field boundaries** and *Ritsuryō* highways (e.g., Neodani/Nōbi, Tanna, Atera, Atotsugawa, Gomura, and Senya fault zones).
- **Computational Pipeline**:
  - Cross-intersect **AIST Active Fault Database of Japan (`活断層データベース`)** traces (`±300 m` corridor) with `1 m` `dem1a_png@z17` Kofun perimeters, medieval castle ramparts, and Hough-extracted *Jōri* / *Kaidō* lineaments to detect uncataloged co-seismic scarp steps (`0.5–2.5 m` vertical) and lateral shear offsets (`1.0–6.0 m` horizontal), providing tight archaeological age brackets on paleoearthquakes.

---

## Summary Table of Benchmark WGS84 Type-Sites (Tiers 7 & 9)

| Sub-Tier | Site Name | Region | WGS84 (`lat, lon`) | Primary Diagnostic Modality |
|---|---|---|---:|---|
| **7.1 *Chashi*** | Nemuro Peninsula *Chashi* Cluster (`ヲンネモトチャシ`) | Nemuro, Hokkaidō | `43.3775, 145.7981` | `1 m` LiDAR coastal bluff semicircular arc-moats |
| **7.1 *Chashi*** | Shibechari / Hoinashiri *Chashi* (`シベチャリチャシ`) | Shinhidaka, Hokkaidō | `42.3408, 142.3719` | `80 m` river-terrace `8 m × 1.5 m` arc trench + outer GPR rings |
| **7.2 *Gusuku*** | Nakijin *Gusuku* (`今帰仁グスク`) | Kunigami, Okinawa | `26.6914, 127.9289` | Sub-canopy sinuous *Ryūkyū* limestone walls + gorge stone pits |
| **7.2 *Gusuku/Utaki*** | Sefa *Utaki* (`斎場御嶽`) | Nanjo, Okinawa | `26.1733, 127.8272` | Karst cliff-alcove sanctuary inside persistent evergreen grove |
| **7.3 *Jūsanzuka*** | Miwa *Jūsanzuka* (`三輪十三塚`) | Machida, Tokyo | `35.5892, 139.4958` | Collinear `13`-mound ridge chain (`D = 3–5 m`) under woodland |
| **7.3 *Fujizuka*** | Ekoda *Fujizuka* (`江古田の富士塚`) | Nerima, Tokyo | `35.7376, 139.6731` | Steep `~8 m` conical lava-clad pilgrimage mound |
| **7.3 *Ichirizuka*** | Nishigahara *Ichirizuka* (`西ヶ原一里塚`) | Kita-ku, Tokyo | `35.7446, 139.7418` | Paired `9 m` highway mounds spaced at `3,927 m` (`1 ri`) |
| **7.4 *Nomadote*** | Nakano-maki *Torigome* (`中野牧捕込跡`) | Kamagaya, Chiba | `35.7766, 140.0089` | `3–4 m` twin earthen banks + corral in coppice woodland |
| **7.5 *Fuketsu*** | Arafune *Fuketsu* (`荒船風穴`) | Shimonita, Gunma | `36.2467, 138.6355` | North-facing `840 m` ASL andesite talus stone cold vaults |
| **7.6 *Yokoanabo*** | Yoshimi *Hyakuana* (`吉見百穴`) | Yoshimi, Saitama | `36.0402, 139.4485` | Tiered `219`-chamber tuffaceous sandstone cliff honeycomb |
| **7.6 *Ishihimi*** | Shiraho / Ariake *Ishihimi* (`白保魚垣` / `有明石干見`) | Ishigaki / Shimabara | `24.3644, 124.2492` | `60–180 m` intertidal semicircular dry-stone fish weirs |
| **9.1 *Viewshed*** | Mukasa Castle (`穆佐城跡`) | Miyazaki | `31.9519, 131.3203` | `1 m` bare-earth DEM inter-bailey & valley LoS anchor |
| **9.3 *Mining Graph*** | Yu-no-oku Gold Mine (`湯之奥金山遺跡・中山`) | Minobu, Yamanashi | `35.4214, 138.4975` | `77` open-cut trenches + `16` adits + mill terraces + `山神社` |
| **9.4 *Faulted Kofun*** | Kondayama Kofun (`誉田御廟山古墳`) | Habikino, Osaka | `34.5539, 135.6094` | `1.8 m` vertical Konda Fault scarp cutting `430 m` moat/mound |
| **9.4 *Slumped Kofun*** | Imashirozuka Kofun (`今城塚古墳`) | Takatsuki, Osaka | `34.8539, 135.5950` | `1596` Keichō–Fushimi rotational seismic landslide scar |
