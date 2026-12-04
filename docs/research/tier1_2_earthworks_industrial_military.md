# Tiers 1 & 2 Deep Research Dossier: Sub-Canopy Linear/Enclosure Earthworks & Vanished Industrial/Military/Transport Infrastructure

## 1. Foundational Topographic Visualization Physics (`赤色立体地図` & GSI `DEM1A`)

### 1.1 Chiba Red Relief Image Map (RRIM / `赤色立体地図`)
- **Primary Literature**:
  - Chiba, T., Kaneta, S., & Suzuki, Y. (2008). *Red Relief Image Map: New Visualization Method for Three Dimensional Data*. ISPRS Archives, XXXVII(B2), 1071–1076.
  - Chiba, T. (2007). 航空レーザ測量と赤色立体地図による都市部の活断層把握について (*Active Fault Identification in Urban Areas Using Airborne LiDAR and Red Relief Image Maps*). *Journal of the Japan Society of Photogrammetry and Remote Sensing*, 46(1), 2–7. (`papers/tier1_2/08_chiba_jp_2007.pdf`)
  - Iki, S., Chiba, T., & Hiramatsu, T. (2013). 海陸赤色立体地図 (*Seamless Land-Sea Red Relief Image Map*). *JSPRS*, 52(4), 156–161. (`papers/tier1_2/06_chiba_jp_2013.pdf`)
  - Chiba, T., & Hasi, B. (2016). *Ground Surface Visualization Using Red Relief Image Map for a Variety of Map Scales*. ISPRS Archives, XLI-B2, 393–397. (`papers/tier1_2/01_chiba_rrim_2016.pdf`)
  - Shimoda, I., Haraguchi, T., Chiba, T., & Shimoda, M. (2016). *The Advanced Hydraulic City Structure of the Royal City of Angkor Thom and Vicinity Revealed through a High-Resolution Red Relief Image Map*. *Archaeological Discovery*, 4(1), 22–36. (`papers/tier1_2/03_chiba_rrim_2016.pdf`, `05_chiba_rrim_2016.pdf`)
  - Tzvetkov, J. (2018). *Relief visualization techniques using free and open source GIS tools*. *Polish Cartographical Review*, 50(2), 61–71. (`papers/tier1_2/04_chiba_rrim_2018.pdf`)
  - Chiba, T., Kaneta, S., & Ohashi, M. (2019). *Digital Terrain Representation Methods and Red Relief Image Map, A New Visualization Approach*. *Proceedings of the ICA*, 2, 17. (`papers/tier1_2/02_chiba_rrim_2019.pdf`)
- **Mathematical Formulation (Yokoyama et al., 2002 Topographic Openness + Chiba HSV Composite)**:
  - For radial search distance $L$ (`15–50 m` for micro-topography on `1 m` DEM) across $8$ compass azimuths $D \in \{0^\circ, 45^\circ, \dots, 315^\circ\}$:
    - Zenith angle along azimuth $D$ at radius $r \in [1, L]$: $\theta_D(r) = 90^\circ - \arctan\left(\frac{z(x_r) - z(x_0)}{r}\right)$.
    - **Positive Openness (`地上開度`, $\Phi_L$)**: $\Phi_L = \frac{1}{8}\sum_{D} \min_{r \le L} \theta_D(r)$ (high on convex ridges, *kuruwa* rims, *dorui* banks, and *kofun* crowns).
    - **Negative Openness (`地下開度`, $\Psi_L$)**: $\Psi_L = \frac{1}{8}\sum_{D} \min_{r \le L} (180^\circ - \theta_D^*(r))$ where $\theta^*$ is nadir angle (high inside *horikiri* trenches, sunken *horiwari* holloways, charcoal pits, and moats).
    - **Differential Ridge–Valley Index (`尾根谷度`, $I_L$)**: $I_L = \frac{\Phi_L - \Psi_L}{2} \in [-45^\circ, +45^\circ]$ — invariant to illumination azimuth and macro-hillside tilt!
    - **HSV Mapping**: Hue $H = 0^\circ$ (pure red), Saturation $S \propto \text{clip}(\tan\text{slope})$ (steeper scarps = deeper crimson), Value $V \propto \text{clip}(I_L)$ (ridges/rims bright white-pink, trenches/pits dark charcoal-black).

### 1.2 GSI `dem1a_png@z17` & `swale` (`明治期の低湿地`) Specifications
- **XYZ Tile Endpoint**: `https://cyberjapandata.gsi.go.jp/xyz/dem1a_png/{z}/{x}/{y}.png` (`z=17` native `~0.95 m/px` at `35°N`, `24-bit` signed integer elevation in `0.01 m` units; NoData/water RGB `(128, 0, 0)` where `val == (1 << 23)`).
- **Water-Moat Boundary Physics**: Topographic `1064 nm` LiDAR absorbs in water-filled *kofun* and *yakata* moats (`周濠` / `水堀`), producing `(128, 0, 0)` masks. Filling compact internal NoData rings via Euclidean Distance Transform + `-0.45 m` water depression preserves the inner moat-scarp contrast instead of zeroing slopes across masked pixels.
- **GSI Historical Wetland Layer (`swale`)**: `https://cyberjapandata.gsi.go.jp/xyz/swale/{z}/{x}/{y}.png` (`z=10..16`), digitized from Meiji 1:20,000 *Jinsoku Sokuzu* / *Kyūhanzu* marshes, backswamps, old river channels (`旧河道`), and wet castle/manor moats.

---

## 2. Tier 1 — Sub-Canopy Linear & Enclosure Earthworks

### 2.1 Ancient Imperial Highways (`古代官道`: *Tōsandō*, *Tōkaidō*, *San'indō*) & Medieval Holloways (`鎌倉街道` / `堀割道`)
- **Key Literature**:
  - Kinoshita, R. (`木下良`, 1976; 1988; 2009). 『事典 日本古代の道と駅』 (*Encyclopedia of Ancient Japanese Roads and Post Stations*). Yoshikawa Kōbunkan; 「古代道路遺構の研究」 (*Geographical Review of Japan*).
  - Nakamura, T. (`中村太一`, 1996; 2000). 『日本の古代道路を探す — 律令国家のアウトバーン』 (*Searching for Japan's Ancient Roads: Autobahns of the Ritsuryō State*). Heibonsha.
  - Gunma / Tochigi / Gifu Prefectural Archaeological Research Reports on *Tōsandō* (`東山道駅路`, e.g., Misaka Pass `神坂峠`, Nitta驛家,芳賀郡官道遺構).
- **Physical & LiDAR Morphology**:
  - **Imperial *Ritsuryō* *Ekirei* Highways (`7th–10th c.`)**:
    - Planned as **ruler-straight point-to-point alignments (`直線道路`)** up to `10–30 km` per sightline segment across terraces and low hills.
    - **Roadbed width (`路面幅`)**: `9.0–12.0 m` (`3–4 jō` in early Nara period), narrowed to `6.0–9.0 m` in Heian period, flanked by **parallel side-ditches (`側溝`, `1.0–2.5 m` wide, `0.3–0.8 m` deep)** or low earthen side-berms (`土塁状盛土`), yielding total disturbance corridor `12–18 m`.
    - Through hill crests, cut as straight **`切通し` (*kiridōshi*) / `堀割` (*horiwari*)** trenches `2–6 m` deep with `30°–50°` side scarps.
  - **Medieval *Kamakura-kaidō* Holloways (`堀割道` / `七曲り`, `12th–16th c.`)**:
    - Narrower sunken tracks: **bottom width `1.8–3.6 m` (`1–2 ken`), top rim width `5–10 m`, depth `1.5–5.0 m`**, frequently forming **braided parallel holloway bundles (`複線状堀割道`, `3–8` parallel ruts across `30–80 m`)** where packhorses shifted tracks as trenches eroded into Kantō Loam (`関東ローム層`) or weathered granite (*masado*).
- **Detector & Veto Design**:
  - Multi-scale Steger / directional Gabor / Radon trench filter on `dem1a_png@z17` negative openness $\Psi_{15\text{m}}$ (`width = 5–16 px`, `length >= 120 m` straightness $> 0.92$ for `官道`; braided parallel trenches for `鎌倉街道`).
  - **Hard Vetoes**: GSI `experimental_bvmap` modern roads/forest roads (`rdCtg`, `rnkWidth`), high-voltage transmission corridor clearings, and natural V-gullies (distinguished via D8 flow accumulation: holloways cross local watershed divides or run obliquely across contours rather than monotonically increasing catchment area).
- **Benchmark Type-Sites**:
  - *Kamakura-kaidō Kami-tsu-michi* `お伊勢山・七国山堀割遺構` (Machida, Tokyo: `35.5714, 139.4375`) & Arashiyama `武蔵嵐山館跡・堀割` (`36.0358, 139.3175`).
  - *Tōsandō* `神坂峠・阿智駅路切通し` (Nagano/Gifu border: `35.4710, 137.6320`) & `東山道武蔵路` (Kokubunji, Tokyo: `35.6965, 139.4740`).

### 2.2 Edo-Period Domain Border Mounds (`藩境塚`), Boar Walls (`猪垣` *Shishigaki*), & Pass Barriers (`関所跡`)
- **Key Literature**:
  -盛岡市教育委員会 / 北上市教育委員会 (2004–2018). 『国指定史跡 南部伊達藩境塚 調査報告書』 (*National Historic Site Nambu–Date Domain Boundary Mounds Survey Reports*, Iwate Prefecture).
  - Takahashi, S. (`高橋春成`, 1995; 2001). 『猪垣とシシ垣の地理学』 / studies on Edo agricultural wildlife walls across Setouchi, Kii, Izu, and Tamba.
- **Physical & LiDAR Morphology**:
  - **`藩境塚` (*Hankyōzuka*, e.g., Nambu–Date `130 km` border settled `1641–1642`)**:
    - Paired **`挟み塚` (*hasamizuka*)** straddling major roads/passes + **periodic ridgeline chains of conical mounds** (`diameter 4.0–10.0 m`, `height 1.0–3.0 m`, occasionally ringed by quarry ditches) spaced every **`30–120 m`** along watershed ridgelines (`分水嶺`).
  - **`猪垣` (*Shishigaki* / `鹿垣`, `17th–19th c.`)**:
    - Continuous dry-stone or earthen rampart-and-ditch walls (`width 1.5–2.5 m`, `height 1.2–2.2 m`, length `1–30+ km`) running along the exact **forest–arable piedmont contour break (`山裾境界`)** around villages.
- **Benchmark Type-Sites**:
  - Nambu–Date `藩境塚` (Kitakami/Kanegasaki ridge, Iwate: `39.2422, 141.0158`).
  - Shōdoshima / Izu / Kinokawa `猪垣群` (e.g., Higashiizu `シシ垣`: `34.8195, 139.0525`).

### 2.3 Lowland Medieval Fortified Manors (`方形館` / `環濠屋敷`) & *Jōri* / *Mambō* Hydraulic Relics
- **Key Literature**:
  - Murata, S. (`村田修三`, 1987) & Senda, Y. (`千田嘉博`, 2000). 『城館調査ハンドブック』 / 『織豊系城郭の構造』 (typology of medieval `方形居館` square manors).
  - Kinda, A. (`金田章裕`, 1985; 1993). 『条里と村落の歴史地理学研究』 (*Historical Geography of Jōri Grids and Settlements*, Taimeidō) & *Ancient Japanese Landscape* (Kyoto Univ. Press, 2010).
  - Kayane, I. (`榧根勇`) & Okada (`岡田篤正`) studies on Mie/Gifu/Shiga **`マンボ` (*Mambō*)** qanat-like subterranean groundwater galleries.
- **Physical & Multimodal Signatures**:
  - **`方形館` (*Hōkei-yakata*, `12th–16th c.`)**:
    - Orthogonal square/rectangular enclosure **`50–120 m` (`0.5–1 chō`) per side** (élite *shugo* complexes like Ōuchi/Takeda `150–220 m`), enclosed by an earthen **`土塁` (*dorui* rim, `4–10 m` wide, `1.0–3.5 m` tall)** and outer **`堀` (moat, `5–15 m` wide)**.
    - Where postwar paddy consolidation (*kōchi-seiri*) bulldozed the *dorui*, fusion of **`dem1a_png@z17` `±0.20 m` detrended relief + `1945–50 ort_USA10` rectangular moat soilmarks + `kjmapw` `2man` square bamboo/moat enclosures + GSI `swale`** recovers leveled compounds.
  - **`条里制遺構` (*Jōri* Grid, `7th–10th c.`)**:
    - Exact **`1 chō ≈ 109.09 m` (`60 bu`)** orthogonal `坪` (*tsubo*) grid subdivided into ten `~10.9 m` strips (*nagare-chi* or *haori-chi*), arranged in `6 × 6 chō` (`~654.5 m`) `里` (*ri*) blocks. Detected via 2D FFT spectral peaks at spatial frequency $f = 1/109.1\,\text{m}^{-1}$ along dominant basin strike $\theta_0$ and $\theta_0 + 90^\circ$.
  - **`マンボ` (*Mambō* / `マブ` Subterranean Irrigation Galleries, `17th–early 20th c.`, Suzuka/Ise/Nōbi/Ōmi alluvial fans)**:
    - Qanat-style horizontal groundwater tunnels (`100 m–2 km` long) excavated via **linear chains of vertical air/spoil shafts (`掘抜井戸` / `息抜き穴`, `1.5–3.5 m` diameter crater rims spaced `10–30 m` apart)** down `1°–3°` diluvial fans—forming periodic pit-beads in `1 m` LiDAR.
- **Benchmark Type-Sites**:
  - Nitta Manor `新田荘・江田館跡` / `反町館跡` (Ōta, Gunma: `36.2798, 139.3134`); Nagai `荒川館` / Sugaya `菅谷館` (`36.0365, 139.3220`).
  - Suzuka/Kameyama `マンボ遺構群` (Mie: `34.8980, 136.4920`).

---

## 3. Tier 2 — Vanished Industrial, Military & Transport Infrastructure

### 3.1 Abandoned Forest & Mine Railways + Aerial Ropeways (`森林鉄道` / `鉱山軌道` / `索道跡`)
- **Key Literature**:
  - Nishita, N. (`西田紀子`, 2008). 高知県中芸地区の森林鉄道遺産 (*Forest Railway Heritage in the Chūgei District, Kōchi*). Nabunken Repository. (`papers/tier1_2/11_forest_railway_2008.pdf`)
  - Ogawa, I. (`小川功`, 2018a, 2018b). 共栄土地専用軌道 & 中部山岳横断山林軌道 studies. *Hikone Ronsō*, Shiga University. (`papers/tier1_2/12_forest_railway_2018.pdf`, `13_forest_railway_2018.pdf`)
  - Yabe, S. (`矢部三雄`, 1997–2015). 『近代化遺産 日本の森林鉄道』;全国森林鉄道データベース (`762 mm` narrow-gauge network exceeding `10,000 km` before 1960s truck conversion).
- **Physical & Multimodal Signatures**:
  - **Cartographic Branch (`00`/`01`/`02`)**: Dashed/ticked narrow-gauge tramway (`特殊鉄道・軌道`) lines following mountain gorges that disappear by `03`/modern `bvmap`.
  - **LiDAR Branch (`dem1a_png@z17`)**: Continuous **`2.5–4.5 m` wide constant-grade (`<= 40–50‰`, i.e. `<= 2.9°`) contour bench cuts**, minimum curve radii `R >= 15–30 m`, switchback Z-spurs, opposing masonry bridge-abutment notches across side-ravines, and straight ridge-crossing **`索道` (*sakudō*)** concrete pylon pads spaced `80–250 m` apart.
- **Benchmark Type-Sites**:
  - Tenryū / Senzu / Misakubo Forest Railways (`千頭森林鉄道` / `水窪森林鉄道`, Shizuoka: `35.1580, 138.1250`); Yanase `魚梁瀬森林鉄道` (Kōchi: `33.5320, 134.0950`).

### 3.2 *Tatara* Ironworks (`たたら製鉄` / `鉄穴流し` *Kanna-nagashi*), Charcoal Kiln Pits (`炭窯跡`), & Climbing Kilns (`登り窯`)
- **Key Literature**:
  - Akagi, Y. (`赤木祥彦`, 1960; 1982). 中国山地の鉄穴流しによる地形変貌 (*Geomorphic Transformation by Kanna-nagashi Iron-Sand Sluicing in the Chūgoku Mountains*). *Geographical Review of Japan*.
  - Tokunaga, Y., & Kobori, N. / Shimane Univ. Tatara Archaeological LiDAR Studies (2015–2023) on `たたら製鉄遺跡` & `鉄穴流し跡` in Okuizumo / Unnan / Nichinan.
  - Trier, Ø. D., Pilø, L. H., & Schneider, A. / Risbøl et al. / Raab et al. (2015–2022). Deep-learning & morphological detection of relict charcoal kiln platforms/pits in airborne LiDAR DEMs.
- **Physical & LiDAR Morphology**:
  - **`鉄穴流し` (*Kanna-nagashi* Iron-Sand Hydraulic Mining, `17th–early 20th c.`)**:
    - Massive anthropic amphitheater headwall cuts (`鉄穴切羽`, `20–80 m` deep) carved into weathered granite (*masado*) ridges paired with **`2–6 m` wide, `1–4 m` deep contour sluicing canals (`走り` / `井手`)** spanning kilometers across Chūgoku ridges.
  - **`炭窯跡` (*Sumigama* Charcoal Kiln Pits)**:
    - Swarms of oval/keyhole sunken pits or cut-and-fill slope platforms (**diameter `3.5–8.0 m`**, **depth/scarp `0.4–1.5 m`**, downslope flue notch `焚口`) on `15°–35°` forested hillsides—appearing as crisp black pinpoint craters on `dem1a_png@z17` RRIM.
  - **`登り窯` / `連房式登り窯` (Stepped Climbing Pottery Kilns)**:
    - Linear upslope trench/mound scars **`15–50 m` long, `4–10 m` wide** running straight up `15°–25°` hillsides in ceramic districts (Seto, Mino, Tokoname, Shigaraki, Bizen, Hagi, Karatsu, Arita).

### 3.3 WWII Homeland Defense Fortifications (`本土決戦陣地` / `掩体壕` / `高射砲陣地` / `地下軍需工場`) & Meiji Watermills (`水車`)
- **Key Literature**:
  - Kikuchi, M. (`菊池実`, 2005; 2018). 『近代日本の戦争遺跡 — 戦跡考古学のすすめ』 (*War Remains Archaeology of Modern Japan*, Yoshikawa Kōbunkan).
  - Takamura, S. (`高村聡史`) & Nabunken `戦争遺跡調査` guidelines (airfield aircraft revetments `掩体壕`, B-29 flak batteries `高射砲陣地`, coastal *Shinyō*/*Kaiten* caves, underground factory adits).
  - Endō, S. /Suisha-mura historical geography studies on Meiji Imperial Survey **`水車` (`⚙️` cogwheel symbol)** distributions (`1880s–1920s`).
- **Physical & Multimodal Signatures**:
  - **Censorship Invariant**: `1937–45` Imperial Survey maps (`01`) deliberately **erased airfields, flak batteries, and arsenals as blank woods/fields** under the Military Secrets Protection Law (`軍機保護法`), whereas **1945–50 US `ort_USA10` reconnaissance aerials** + **`dem1a_png@z17` LiDAR** capture them at `1 m` fidelity:
    - **Open Earthen Aircraft Revetments (`無蓋掩体壕`)**: U-shaped / horseshoe earthen blast walls (**inner span `16–28 m` for fighters, `32–45 m` for bombers; wall height `2.5–4.5 m`**) dispersed `300–1,500 m` into pine woods around wartime airfields (e.g., Mikatagahara `三方原`,磐田,筑波,知覧,新田原).
    - **AA Flak Batteries (`高射砲陣地`)**: **Hexagonal / circular clusters of `6` gun pits (`diameter 7–11 m` each)** arranged symmetrically around a central fire-control director mound (`指揮所`), plus rectangular rangefinder berms.
  - **Meiji–Taishō Watermills (`水車` `⚙️`)**:
    - `6`-toothed wheel glyph along `1°–6°` mountain stream diversions on `Kanto_Rapid@z17` / `2man` / `00`, paired with narrow `1–2.5 m` contour headrace channels (`水路`) on `1 m` LiDAR.

---

## 4. Quantitative Detector Specification Matrix (Tiers 1 & 2)

| Target Class | Primary Sensor Fusion | Footprint (`m`) | Relief / Depth (`m`) | `dem1a_png@z17` Openness / Slope Gate | Principal Confounders & Vetoes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`古代官道`** (*Ritsuryō* Highway) | `dem1a_png@z17` + `ort_USA10` | `9–15 m` wide × `>150 m` straight | `-0.5` to `-5.0 m` cut; `+0.4 m` side berms | Parallel $\Psi_{15\text{m}}$ trench + straightness `> 0.92` | Modern `bvmap` roads, powerline clearings, pipelines |
| **`鎌倉街道・堀割道`** | `dem1a_png@z17` | `3–10 m` single; `25–70 m` braided | `-1.5` to `-5.0 m` sunken | Multi-rut negative openness $\Psi_{10\text{m}}$ crossing divides | Natural erosion gullies (veto via high D8 catchment area) |
| **`藩境塚` / `猪垣`** | `dem1a_png@z17` + `2man` `国界` | Mounds `4–10 m` @ `30–120 m` pitch; walls `2 m` × `km` | `+1.0` to `+3.0 m` | Periodic ridgeline $\Phi_{10\text{m}}$ peaks; contour-edge wall | Triangulation cairns, forestry firebreaks (`防火線` width `> 8 m`) |
| **`方形館` / `環濠屋敷`** | `dem1a_png@z17` + `swale` + `ort_USA10` + `2man` | `50–120 m` square compound | `+0.3` to `+3.5 m` *dorui*; `-0.5` to `-2 m` moat | Orthogonal 4-sided rim/moat template @ `0.2 m` detrend | Modern rectangular reservoirs/factories (veto via `bvmap` + `1945` photo) |
| **`条里制` / `マンボ`** | `ort_USA10` + `2man` + `dem1a_png@z17` | `109.1 m` (`1 chō`) grid; `2–3.5 m` pits @ `15 m` pitch | `0.0–0.4 m` levees; `-0.8` to `-2.5 m` shaft craters | 2D FFT peak @ `109.1 m`; colinear crater-chain detector | Postwar `100 m` *kōchi-seiri* grids (discriminate `109.1 m` vs `100.0 m`!) |
| **`森林鉄道・鉱山軌道・索道`** | `00`/`01`/`02` Map + `dem1a_png@z17` | `2.5–4.5 m` bench; grade `<= 5%` | `1–4 m` cut/fill bench | Constant-grade contour bench tracker + `01` rail glyph | Modern paved forest roads (`林道` in `bvmap` `rdCtg`) |
| **`たたら鉄穴流し・炭窯・登り窯`** | `dem1a_png@z17` + GSJ Granite + `2man` | Kilns `4–8 m` oval; *kanna* `30–100 m` scars | `-0.5` to `-1.5 m` pits; `20–60 m` amphitheaters | High-density $\Psi_{6\text{m}}$ crater clusters on `15°–35°` slopes | Landslide head-scarps (lack contour sluice canals & slag terraces) |
| **`本土決戦・掩体壕・高射砲`** | `ort_USA10` (1945–50) + `dem1a_png@z17` | `16–45 m` horseshoe; `6 × 9 m` hex pits | `+2.0` to `+4.5 m` blast berms | Horseshoe / 6-fold rotational template within `2 km` of `1945` airfields | Modern golf bunkers (veto via `ort_USA10` 1945 presence!) |
| **`明治水車` (`⚙️`)** | `Kanto_Rapid` / `2man` / `00` + `dem1a_png@z17` | `12–18 px` map cog + `1.5 m` headrace | `-0.5` to `-1.5 m` millrace | `⚙️` glyph CNN + stream-adjacent contour channel | Modern small hydro intakes (`bvmap` structures) |
