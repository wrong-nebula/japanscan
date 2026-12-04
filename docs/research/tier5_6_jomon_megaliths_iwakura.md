# Tier 5 & Tier 6 Technical Research Dossier: Prehistoric Jōmon (`縄文`) Signatures, Sacred *Iwakura* Megaliths (`磐座・巨石`), Rock Shelters (`岩陰遺跡`), and *Ishichōba* Quarries (`石丁場`)

> **Scope & Corpus**: Quantitative remote-sensing, geomorphological, spectral, and airborne LiDAR filtering dossier supporting **Tier 5** (Prehistoric Jōmon & Yayoi earthen/shell/mining signatures) and **Tier 6** (Giant boulders, tors, sacred *Iwakura*, Jōmon rock shelters, and Sengoku–Early Edo castle megalith quarries) of `Palimpset`. Backed by 12 open-access peer-reviewed and statutory archaeological/geological PDFs archived in `docs/research/papers/tier5_6/` (`manifest.json`).

---

## 1. Executive Parameter Matrix (Tier 5 & Tier 6 Detection Targets)

| Target Subclass | Japanese Term | Planform Scale ($D$ or $L \times W$) | Relief / Depth ($\Delta z$) | Optimal Modality & Minimum Resolution | Primary Diagnostic Signature |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Horseshoe / Ring Shell Midden** | `馬蹄形貝塚` / `環状貝塚` | $D = 80\text{–}240\text{ m}$ (rim width $15\text{–}45\text{ m}$) | $+0.5\text{ to }+3.0\text{ m}$ (`4.5 m` coastal mounds) | `0.5–1 m` LiDAR + `10 m` Sentinel-2 / `0.2 m` Ortho + Paleocoastline DEM | Annular/U-shaped terrace-rim bank + high-albedo `CaCO₃` soilmark ($\Delta\rho_{\text{vis}}/\rho_{\text{bg}} \ge +200\%$) on dark *Kuroboku* above `+2–4 m` TP Jōmon sea stand |
| **Circular Earthwork Cemetery** | `周堤墓` (`環状土籬`) | Outer $D = 18\text{–}83\text{ m}$; inner pit $10\text{–}43\text{ m}$ | Crest-to-floor $1.0\text{–}5.4\text{ m}$ (bank $+0.8\text{–}4.7\text{ m}$) | `0.5–1 m` Airborne LiDAR (`>= 4 pts/m²`) | Doughnut-shaped raised earthen bank enclosing a sunken circular burial court with 1–2 radial entrance gaps (`開口部`) |
| **Circular Earthwork Mound** | `環状盛土遺構` | Outer $D = 120\text{–}170\text{ m}$; central hollow $60\text{–}90\text{ m}$ | Bank $+1.0\text{–}2.5\text{ m}$ | `0.5–1 m` Airborne LiDAR + LRM / RRIM | Segmented ring of redeposited loam/anthrosol mounds surrounding an artificially scraped central plaza (`中央窪地`) |
| **Unplowed Pit-Dwelling Cluster** | `竪穴住居跡群の窪み` | Circular/oval/sub-rectangular $D = 3.5\text{–}12.0\text{ m}$ (longhouses to $32 \times 10\text{ m}$) | Bowl depression $-0.20\text{ to }-1.50\text{ m}$ | `0.5 m` LiDAR (`>= 8–12 pts/m²` under deciduous/conifer canopy) | Swarms ($10\text{–}800+$) of closed concave micro-basins ($I = (O_p - O_n)/2 < -3^\circ$, negative LRM) on river/coastal terraces |
| **Ceremonial *Morido* Mound** | `盛土遺構` | Elongated / arcuate / `く`-shaped $40\text{–}190\text{ m} \times 20\text{–}60\text{ m}$ | $+1.2\text{ to }+2.6\text{ m}$ | `0.5–1 m` LiDAR + Multispectral / Soil SAR | Smooth convex artificial lobe flanking leveled central plazas or stone circles (`環状列石`) |
| **Obsidian Mining Pit-Field** | `黒曜石採掘址群` | Field $4.5\text{–}10\text{ ha}$; individual craters $D = 3\text{–}15\text{ m}$ | Crater $-0.3\text{ to }-2.0\text{ m}$ (buried shafts $-2.5\text{ m}$); spoil $+1\text{–}2\text{ m}$ | `0.25–0.5 m` LiDAR + GSJ Rhyolite/Felsic Host Mask | High-density pockmarked crater-and-spoil texture (`195+` pits at Hoshikuso Pass) restricted to felsic obsidian domes |
| **Giant Tors & Sacred *Iwakura*** | `磐座` / `巨石` / `トア` | Block $D = 4\text{–}30\text{ m}$ (clusters $20\text{–}150\text{ m}$) | Protrusion $+2.0\text{ to }+18.0\text{ m}$ | Raw `LAS/LAZ` (`>= 4–10 pts/m²`) or Archaeological DEM (ADEM) + GSJ Lithology | Steep-walled solid rock protrusion ($\text{slope} > 55^\circ$, single-return `NumberOfReturns == 1`, planar $\lambda_3/\lambda_1 \ll 0.05$) frequently **erased** in civil bare-earth DTMs |
| **Jōmon Rock Shelters & Caves** | `岩陰遺跡` / `洞穴遺跡` | Overhang / cliff bench $L = 8\text{–}40\text{ m}$, talus apron $5\text{–}20\text{ m}$ | Cliff wall $5\text{–}30\text{ m}$ above $15\text{–}35^\circ$ colluvial bench | `0.5–1 m` LiDAR Slope/Aspect + Hydrological Buffer + GSJ Chert/Limestone/Tuff Mask | S- to SE-facing ($120^\circ\text{–}225^\circ$) vertical bedrock scarp ($\text{slope} > 50^\circ$) immediately above river terrace (`<= 150 m` from perennial stream) |
| ***Ishichōba* Megalith Quarries** | `石丁場` (`矢穴石・残念石・修羅道`) | Extraction pits $5\text{–}25\text{ m}$; blocks $1.5\text{–}5.0\text{ m}$; chutes $W = 2.5\text{–}5.0\text{ m}$ | Pits $-1.0\text{ to }-4.0\text{ m}$; blocks $+0.8\text{–}2.5\text{ m}$ | `0.25–0.5 m` ALS or `0.05–0.15 m` UAV-LiDAR + Granite/Andesite Mask (`<= 3 km` of coast/river) | Co-occurrence of stepped bench cuts, angular prism boulders (`角石`), and constant-grade valley/slope haulage tracks (`石曳道・修羅道`) |

---

## 2. Tier 5: Prehistoric Jōmon (`縄文`) Geomorphological, LiDAR & Spectral Signatures

### 2.1 Horseshoe & Ring Shell Middens (`馬蹄形貝塚` / `環状貝塚`)

#### 2.1.1 Morphometrics & Stratigraphy
Approximately **2,400–2,500** Jōmon shell middens are documented across Japan, with ~25% (~600+ sites, and ~100 large ring/horseshoe middens) concentrated in Chiba Prefecture and the margins of Tokyo Bay (Horikoshi 2018; Kita City Board of Education 2018). Middle-to-Late Jōmon (`約5,000–3,000 BP`, Katsusaka / Kasori E through Horinouchi / Kasori B phases) nucleated bluff-top villages produced monumental annular (`環状`) or horseshoe-shaped (`馬蹄形`) shell-and-loam rings enclosing a leveled central plaza (`中央広場`):

* **Kasori Shell Midden (`加曽利貝塚`, Chiba City)**: Twin conjoined figure-8 middens on a `~28–30 m` TP Shimōsa Pleistocene terrace overlooking the Miyakogawa *yato* valley.
  * **North Midden (`北貝塚`, Middle Jōmon)**: Closed circular ring measuring **$160\text{ m} \times 140\text{ m}$** outer axes (inner diameter ~$80\text{–}90\text{ m}$), shell bank thickness **$1.5\text{–}2.5\text{ m}$**.
  * **South Midden (`南貝塚`, Late Jōmon)**: Horseshoe ring open to the SW valley head, **$190\text{ m} \times 150\text{ m}$**, maximum shell thickness **$2.0\text{–}2.3\text{ m}$**, estimated shell volume **$\sim 5,465\text{ m}^3$** (Kita City Board of Education 2018).
* **Soya Shell Midden (`曽谷貝塚`, Ichikawa City)**: Largest single horseshoe shell midden in Japan on a `22–25 m` TP upland; **$240\text{ m}$ (N–S) $\times 210\text{ m}$ (E–W)** (`50,217 m²` designated area), opening northward toward an incised *yato* tributary, enclosing a saucer-shaped central depression ringed by pit-dwellings.
* **Horinouchi Shell Midden (`堀之内貝塚`, Ichikawa City)**: Late–Final Jōmon type-site horseshoe midden on a `21–25 m` TP promontory; **$210\text{ m} \times 110\text{ m}$** U-shaped arc.
* **Nakazato Shell Midden (`中里貝塚`, Kita-ku, Tokyo)**: Specialized Middle Jōmon (`勝坂〜加曽利E3式`) coastal shell-processing mound (`干し貝加工場`) built directly on a Holocene wave-cut bench at the base of the Musashino Upland (`~5–7 m` TP) rather than on the terrace top. Excavations documented stratified pure shell beds (`純貝層` of *Crassostrea gigas* `マガキ` and *Meretrix lusoria* `ハマグリ`) reaching **$4.3\text{–}4.5\text{ m}$ maximum thickness** across a $30\text{–}40\text{ m}$ wide E–W ridge, with an estimated total shell volume of **$\sim 92,700\text{ m}^3$** (~17$\times$ Kasori South; Kita City Board of Education 2018).

#### 2.1.2 Optical / Multispectral Physics: White `CaCO₃` Soilmarks on *Kuroboku* (`黒ボク土`)
Even where modern plowing (`耕作削平`) flattens the `0.5–2.5 m` topographic rim of an upland shell midden, tillage brings crushed biogenic aragonite and calcite ($\text{CaCO}_3$, $95\text{–}98\text{ wt\%}$ of bivalve shells) to the surface of volcanic-ash **Andosols (*Kuroboku* `黒ボク土`)**, creating one of the highest-contrast archaeological soilmarks (`ソイルマーク`) on Earth:

1. **Background *Kuroboku* Matrix**: Japanese Pleistocene tephra-derived Andosols (`関東ローム` + humic `黒ボク表層`) contain **$5\text{–}15\text{ wt\%}$ soil organic carbon (SOC)** bound in stable Al/Fe–humus complexes plus abundant pyrogenic micro-charcoal (`微粒炭`), yielding moist Munsell colors of `7.5YR 1.7/1` to `10YR 2/1` and exceptionally low bare-soil reflectance:
   $$\rho_{\text{Kuroboku}}(\text{Blue } 490\text{ nm}) \approx 0.02\text{–}0.04, \quad \rho_{\text{Kuroboku}}(\text{Red } 665\text{ nm}) \approx 0.04\text{–}0.07, \quad \rho_{\text{Kuroboku}}(\text{NIR } 842\text{ nm}) \approx 0.08\text{–}0.14$$
2. **Crushed Shell (`CaCO₃`) Admixture**: Bleached shell fragments (`1–30 mm` clasts + Silt-sized carbonate flour) exhibit flat, panchromatic visible-to-NIR high albedo ($\rho_{\text{shell}}(450\text{–}900\text{ nm}) \approx 0.55\text{–}0.78$). Under linear areal/intimate mixing at $f_{\text{shell}} = 0.15\text{–}0.45$ in bare winter/spring plowed fields (`12月–4月` in Kantō dry-field `畑地` rotation), composite pixel reflectance jumps to $\rho_{\text{vis}} \approx 0.16\text{–}0.38$, producing a relative brightness anomaly:
   $$C_{\text{vis}} = \frac{\rho_{\text{midden}} - \rho_{\text{Kuroboku}}}{\rho_{\text{Kuroboku}}} \approx +2.0 \text{ to } +4.5 \quad (+200\% \text{ to } +450\%)$$
3. **Spectral Discrimination Against Non-Shell Bright Soils (Exposed Kanto Loam / Pumice)**: Subsoil Kanto Loam (`立川・武蔵野ローム`, `10YR 4/6–7.5YR 4/6`) brought up by deep plowing is rich in $\text{Fe}^{3+}$ oxyhydroxides (goethite/ferrihydrite), exhibiting strong charge-transfer absorption in the Blue band ($\rho_{\text{Red}} / \rho_{\text{Blue}} \ge 2.2$). By contrast, biogenic $\text{CaCO}_3$ is spectrally neutral in visible wavelengths ($\rho_{\text{Red}} / \rho_{\text{Blue}} \approx 1.05\text{–}1.35$) and displays a diagnostic $\text{CO}_3^{2-}$ vibrational overtone absorption band centered at **$\lambda = 2325\text{–}2350\text{ nm}$** (SWIR-2 / hyperspectral continuum-removed band depth $D_{2335} > 0.03$).
   * **Actionable Sentinel-2 / Aerial Ortho Shell-Soilmark Index (`SSMI`)** (evaluated on bare-soil pixels where $\text{NDVI} < 0.25$ in multi-winter composites):
     $$\text{SSMI} = \left(\frac{\rho_{\text{B02}} + \rho_{\text{B03}} + \rho_{\text{B04}}}{3}\right) \cdot \left(\frac{\rho_{\text{B02}}}{\rho_{\text{B04}}}\right)^{0.5}$$
     Combined with annular ring template matching ($R \in [35\text{ m}, 130\text{ m}]$), high local $\text{SSMI}$ ($z\text{-score} > +2.5$ within a $500\text{ m}$ upland window) separates white `CaCO₃` rings from brownish-orange exposed loam scars.

#### 2.1.3 *Jōmon Marine Transgression* (`縄文海進`) & Paleocoastline Reconstruction
Shell midden prospection across Japanese coastal plains fails completely if constrained by the **modern** coastline. Postglacial eustatic sea-level rise and hydro-isostatic adjustment drove the **Jōmon Marine Transgression (`縄文海進` / *Yūrakuchō* transgression)** (Matsushima 1984; Kosugi 1989):

* **Chronology & Sea-Level Stand**:
  * **Transgressive ria phase (`10,000–6,500 BP`, Incipient–Early Jōmon)**: Rapid drowning of Late Glacial Maximum incised valleys (`埋没谷`), creating deeply crenulated ria-like embayments (`リアス状溺れ谷`; Kosugi 1989).
  * **Maximum Highstand (`海進最盛期`, `6,500–5,300 BP` / calibrated `~7,300–6,000 cal BP`, Early Jōmon Kurohama–Moroiso phases)**: Relative sea level reached **$\text{RSL} = +2.0\text{ to }+4.0\text{ m}$ TP** across Kantō and most tectonically stable/uplifting Japanese coasts (`0.0 to +3.5 m` TP marine upper limit documented in inner Tokyo Bay diatom/molluscan cores; Matsushima 1984; Kosugi 1989; Horikoshi 2018).
  * **Paleo-Okutōkyō Bay (`古奥東京湾`)**: At maximum stand, marine waters penetrated **$> 50\text{–}65\text{ km}$ inland** up the Arakawa–Tonegawa–Nakaagawa lowland to **Tatebayashi (Gunma) and Koga (Ibaraki)**, while Paleo-Kinu Bay (`古鬼怒湾` / Paleo-Kasumigaura) simultaneously flooded deep into southern Ibaraki and Chiba.
  * **Regressive progradation (`5,300–2,500 BP`, Middle–Final Jōmon)**: Alluvial delta progradation and slight sea-level fall replaced inner-bay oysters (*Crassostrea gigas*) with broad sandy tidal flats (*Meretrix lusoria*, *Mactra veneriformis*) that supported the giant Middle–Late Jōmon horseshoe middens along Shimōsa/ōmiya terrace bluffs, followed by brackish *Corbicula japonica* (`ヤマトシジミ`) lagoons in Final Jōmon.
* **DEM Paleocoastline Prior Formulation**:
  Because Holocene deltaic/alluvial aggradation (`沖積層`, $2\text{–}15\text{ m}$ of post-6,000 BP fluvial mud/peat in inner lowlands) has raised modern floodplain surfaces slightly above the 6,000 BP sea floor, reconstructing the ~6,000 BP coastline from a modern DEM (`GSI 5m DEM`) uses a **dual elevation + landform mask**:
  1. Flood all connected lowland pixels with $z_{\text{DEM}} \le z_{\text{highstand}} + \Delta z_{\text{aggrad}}(d_{\text{inland}})$, where $z_{\text{highstand}} = +3.0\text{ m}$ TP at the modern bayhead and $\Delta z_{\text{aggrad}}$ tapers from $0\text{ m}$ at coastal terraces to $+3.0\text{–}6.0\text{ m}$ (`TP 6–9 m` floodplain floor) $50\text{ km}$ inland (or intersect directly with GSI *Landform Classification Map for Flood Control* `治水地形分類図` alluvial lowland / drowned-valley `谷底平野・氾濫平野` polygons).
  2. Extract the **Pleistocene terrace bluff rim (`洪積台地縁辺`)**: upland pixels with elevation $z \in [12\text{ m}, 45\text{ m}]$ TP, local slope $< 8^\circ$, located within **$d_{\text{bluff}} \le 350\text{ m}$** of the reconstructed drowned-*yato* shoreline (`谷津頭` heads are highest-probability nodes due to spring-water `湧水` emergence at the Kanto Loam / Narita Group sand contact).

---

### 2.2 Late Jōmon Circular Earthwork Cemeteries (`周堤墓` / `環状土籬`) & Ring Mounds (`環状盛土遺構`)

#### 2.2.1 Hokkaidō *Shūteibo* (`周堤墓`)
Built exclusively during the second half of the Late Jōmon (`縄文時代後期後葉`, ~3,200 BP / ~1,200 BCE) across central and eastern Hokkaidō (over **70 rings** across 10+ sites, >80% clustered in the Chitose–Ishikari lowland margin; Bunkachō 2020), a *shūteibo* is constructed by excavating a circular pit into volcanic pumice/loam (`支笏・樽前系テフラ`) and piling the spoil radially into a monumental annular embankment enclosing communal burial pits (`土坑墓` with red ochre `ベンガラ` and standing-stone markers `立石`):

* **Kiusu Earthwork Burial Circles (`キウス周堤墓群`, Chitose City — UNESCO ID 013)**: 9 preserved rings (8 exceeding $30\text{ m}$ outer diameter) on a gentle $15\text{–}21\text{ m}$ TP forested slope:
  * **Kiusu Mound 1 (`1号周堤墓`)**: Outer diameter **$83.0\text{ m}$**, inner basin diameter **$36.0\text{ m}$**, embankment basal width **$23.5\text{ m}$**, bank height **$2.8\text{ m}$**, SW entrance depression (`開口部`).
  * **Kiusu Mound 2 (`2号周堤墓`)**: Outer diameter **$73.0\text{–}75.0\text{ m}$**, inner basin diameter **$30.0\text{ m}$**, bank width **$21.5\text{ m}$**, bank-crest-to-pit-floor vertical relief **$4.7\text{–}5.4\text{ m}$**, total excavated/heaped earth volume **$\sim 3,000\text{ m}^3$**, NE entrance gap (Bunkachō 2020).
  * **Kiusu Mounds 3 & 4**: Outer diameters **$51.0\text{ m}$** (height $0.8\text{ m}$) and **$79.0\text{ m}$** (inner $43.0\text{ m}$, height $1.5\text{ m}$, W causeway).
  * **Standard *Shūteibo* Mode** (e.g., Shari *Shuen* `朱円周堤墓群`, Eniwa *Kashiwagi-gawa*, *Nokanannan*): Outer diameter **$10\text{–}35\text{ m}$**, bank relief **$0.4\text{–}1.8\text{ m}$**.

#### 2.2.2 Eastern Honshū *Kanjō Morido* (`環状盛土遺構`)
In Kantō and Tōhoku during the Late–Final Jōmon (`約4,000–2,500 BP`), large bluff-top settlements constructed monumental circular/horseshoe earthen embankments (`環状盛土遺構` / `中央窪地型環堤集落`; Takanashi 2009) without shell layers:
* **Terano-Higashi (`寺野東遺跡`, Oyama, Tochigi)** & **Inonagawari (`井野長割遺跡`, Sakura, Chiba)**: Central plazas ($D_{\text{inner}} \approx 75\text{–}85\text{ m}$) were deliberately scraped down into Pleistocene Kanto Loam (`ローム層削平`) and piled around the perimeter into segmented embankment arcs of **$D_{\text{outer}} \approx 160\text{–}165\text{ m}$**, bank width **$15\text{–}30\text{ m}$**, and preserved thickness **$1.5\text{–}2.5\text{ m}$**, pierced by radial sunken pathways (`道路状遺構`).

#### 2.2.3 LiDAR Radial Profile Signature
On a `0.5–1.0 m` Local Relief Model ($\text{LRM} = z - \text{Gaussian}_{r=25\text{ m}}(z)$), both *shūteibo* and *kanjō morido* exhibit an unmistakable **Mexican-hat radial elevation profile** $h(r)$ centered at the basin centroid:
$$h(r) \approx -d_0 \exp\!\left(-\frac{r^2}{2\sigma_c^2}\right) + h_b \exp\!\left(-\frac{(r - R_b)^2}{2\sigma_b^2}\right)$$
with $d_0 \in [0.3, 2.5]\text{ m}$, $h_b \in [0.4, 3.5]\text{ m}$, $R_b \in [8, 42]\text{ m}$ (*shūteibo*) or $[55, 85]\text{ m}$ (*kanjō morido*), and mass-conservation ratio $V_{\text{bank}} / V_{\text{pit}} \approx 0.85\text{–}1.25$ (accounting for tephra/humus bulking and post-abandonment infill), cleanly distinguishing them from volcanic maars, sinkholes ($h_b \approx 0$), or Kofun burial mounds ($d_0 < 0$ is external moat `周溝`, whereas central $h(0) \gg 0$ is a positive tumulus!).

---

### 2.3 Unplowed Forested Pit-Dwelling Depressions (`竪穴住居跡群の窪み`) & Ceremonial *Morido* (`盛土遺構`)

#### 2.3.1 Unplowed Pit-Dwelling Clusters (`竪穴群`)
Where post-medieval wet-rice leveling or deep tractor plowing has not occurred—particularly across **Hokkaidō river/coastal terraces and dunes**, **northern Tōhoku**, and **Chūbu montane forests**—Jōmon, Epi-Jōmon (`続縄文`), and Satsumon (`擦文`) semi-subterranean pit-houses (`竪穴建物`) survive on the modern forest floor as dense clusters of saucer-to-bowl depressions:
* **Scale & Density**: Individual depressions measure **$D = 3.5\text{–}10.0\text{ m}$** (circular/oval in Jōmon; square $4\text{–}9\text{ m}$ in Satsumon; up to **$32\text{ m} \times 10\text{ m}$** for Middle Jōmon communal longhouses at Sannai-Maruyama, and $>1.5\text{–}2.2\text{ m}$ deep dug floors at **Ōfune `大船遺跡`** in Hakodate; Bunkachō 2020). Preserved surface relief ranges from **$\Delta z = -0.20\text{ to }-1.50\text{ m}$** (`-0.15 m` detection floor on `0.5 m` LiDAR). Single terrace complexes routinely contain **50 to 800+ depressions** (e.g., `796` unplowed depressions recorded at Onrui / Okoppe–Shari–Kushiro coastal terrace complexes in eastern Hokkaidō).
* **LiDAR Detection Requirements**: Requires leaf-off airborne LiDAR with ground echo density **$\rho_g \ge 6\text{–}10\text{ pts/m}^2$** (`0.5 m` grid). In Red Relief Image Maps (`RRIM`; Chiba et al. 2008), pit-houses appear as crisp white/pale concave rings ($I = (O_p - O_n)/2 < -2.5^\circ$ at kernel radius $L = 5\text{–}10\text{ m}$) rimmed by subtle red slope halos ($5^\circ\text{–}18^\circ$). False positives from windthrow tree-throw pits (`根返りマウンド・ピット`) are rejected by checking: (i) **aspect symmetry** (windthrows exhibit asymmetric crescent mound-pit dipoles aligned with prevailing typhoon winds, whereas pit-dwellings are radially symmetric or surrounded by a uniform low wall bank `周堤`), and (ii) **diameter mode** ($D \ge 4.0\text{ m}$ vs. $1.5\text{–}3.0\text{ m}$ for tree-throws).

#### 2.3.2 Ceremonial *Morido* Mounds (`盛土遺構`) & Stone Circle Terraces (`環状列石`)
* **Sannai-Maruyama (`三内丸山遺跡`, Aomori — UNESCO ID 006, ~5,900–4,200 BP)**: Across its `25 ha` terrace (`23.5 ha` core), deliberate repetitive dumping and horizontal leveling of excavated loam, ash, burned soil, ~2,000 clay figurines (`土偶`), and jadeite ornaments created three monumental mounds flanking a $12\text{ m} \times 420\text{ m}$ sunken road (Aomori Pref. Board of Education 2010; Bunkachō 2020):
  * **West Morido (`西盛土`)**: Largest mound, **`く`-shaped (elbow-plan) measuring $\sim 100\text{ m}$ (N–S) $\times 60\text{ m}$ (E–W)**, stratified anthropogenic thickness up to **$1.80\text{ m}$**.
  * **North Morido (`北盛土`) & South Morido (`南盛土`)**: Oval/elongated lobes ($\sim 70\text{–}85\text{ m} \times 35\text{–}50\text{ m}$), standing **$2.0\text{–}2.6\text{ m}$** above the surrounding plaza.
* **Goshono (`御所野遺跡`, Ichinohe, Iwate — UNESCO ID 008, ~4,500–4,000 BP)**: On a $190\text{–}210\text{ m}$ TP river terrace above the Mabechi River, central plaza leveling generated long ritual *morido* mounds (spanning up to **$190\text{ m}$** in cumulative arc length, $0.8\text{–}1.8\text{ m}$ thick) rich in calcined mammal bone and nuts flanking a central stone-circle cemetery (Bunkachō 2020).
* **Komakino (`小牧野遺跡`, Aomori — UNESCO ID 010, ~4,000 BP)**: Cut-and-fill hillslope terracing (`削平・盛土造成`) creating a flat amphitheater for a **$55\text{ m}$** triple/quadruple concentric stone circle (`環状列石`; individual stones $0.3\text{–}1.2\text{ m}$ are sub-grid in `1 m` ALS, making the **$55\text{–}70\text{ m}$ artificial cut-and-fill terrace step** the primary airborne LiDAR proxy!).

---

### 2.4 Jōmon Obsidian Mining Pit-Fields (`黒曜石採掘址群`)

* **Hoshikuso Pass (`星糞峠黒曜石原産地遺跡`, Nagawa, Nagano — National Historic Site)**: Documented by Meiji University excavations and 3D airborne/terrestrial laser scanning (Ambiru et al. 2001):
  * **Geomorphic Setting**: NNW-facing forested slope of Mt. Mushikura (`虫倉山`, elevation **$1,470\text{–}1,515\text{ m}$** TP) in the Kirigamine–Wada Pass rhyolitic volcanic province (`1.1–0.7 Ma` felsic volcanism; Oikawa et al. 2016). No natural obsidian cliff crops out today; instead, Jōmon miners from the Incipient Jōmon (`草創期後半`) through Late Jōmon (`加曽利B1式`) sank vertical/inclined shafts (`竪坑`) through tephra/loam to reach primary hydrothermal white clay veins bearing child-head-sized obsidian nodules.
  * **Exact LiDAR / Excavation Metrics** (Ambiru et al. 2001): Core mining pit-field covers **$\sim 45,000\text{ m}^2$ ($4.5\text{ ha}$; $6.6\text{ ha}$ designated zone)** containing **$195+$ overlapping crater-like surface depressions (`クレーター状の凹み地形`)**. Individual surface craters measure **$D = 3.0\text{–}15.0\text{ m}$** with preserved depths of **$0.3\text{–}2.0\text{ m}$**, surrounded by coalescing downslope spoil aprons (`採掘排土`) **$1.0\text{–}2.0\text{ m}$ thick**; subsurface shafts reach **$\sim 2.5\text{ m}$** below the modern ground surface.
* **Other Primary Jōmon Obsidian Mining Districts**:
  1. **Kirigamine / Wada-tōge Cluster (`霧ヶ峰・和田峠・男女倉・星ヶ台`, Nagano)**: Primary rhyolite domes and perlite/obsidian margins mapped by Oikawa et al. (2016).
  2. **Shirataki (`白滝遺跡群`, Engaru, Hokkaidō)**: Mt. Akaishiyama (`赤石山`, elevation `1,147 m`) Late Miocene rhyolitic obsidian lava (~2.2 Ma) hosting both Paleolithic workshops and Jōmon extraction slopes.
  3. **Kōzushima (`神津島・恩馳島・砂糠崎`, Izu Islands, Tokyo)**: Maritime-traded rhyolitic obsidian domes exploited from the Late Paleolithic (~30,000 BP) throughout the Jōmon period.
* **LiDAR Texture Signature**: High spatial-frequency isotropic roughness ($\sigma_{\text{LRM}, r=10\text{ m}} > 0.25\text{ m}$) + dense local minima packing ($\ge 30\text{–}60\text{ closed pits/ha}$) on $10^\circ\text{–}30^\circ$ forested slopes strictly inside a `<= 1.5 km` buffer of mapped felsic rhyolite/dacite lava domes.

---

## 3. Tier 6: Giant Boulders, Tors, Sacred *Iwakura* (`磐座`), Rock Shelters & *Ishichōba* Quarries

### 3.1 Airborne LiDAR Ground-Filtering Physics: Why Standard Bare-Earth DTMs Erase *Iwakura* & Boulders

A critical failure mode in archaeological prospection using off-the-shelf national DEMs (such as GSI `基盤地図情報 5m メッシュ (標高) 5A` or standard municipal forestry DTMs) is **systematic algorithmic decapitation of giant boulders, tors, and standing stones (`磐座・立石`)**.

#### 3.1.1 Mathematical Mechanics of Ground-Filter Decapitation
Standard civil-engineering ground-classification algorithms are parameterized to produce a smooth hydrologically continuous *bare-earth DTM sensu stricto* (Doneus et al. 2020) rather than an **Archaeological Digital Elevation Model (ADEM)**:

1. **Progressive TIN Densification (`lasground` / TerraScan; Axelsson 2000)**:
   * Initializes a coarse triangulated irregular network (TIN) from local minimum seed points within grid cells of size $W_{\text{step}}$ (typically $W_{\text{step}} = 5\text{–}25\text{ m}$ in forestry/urban presets).
   * Candidate return $p_i$ is accepted into Class 2 (`Ground`) **only if** its perpendicular offset $d_i$ above its enclosing TIN facet and maximum angle $\alpha_i$ to the three facet vertices satisfy:
     $$d_i \le d_{\max} \quad (\text{typically } 0.5\text{–}1.4\text{ m}) \qquad \text{and} \qquad \alpha_i \le \theta_{\max} \quad (\text{typically } 6^\circ\text{–}10^\circ \text{ flat, } 15^\circ\text{–}25^\circ \text{ forest})$$
   * **Consequence for Boulders (`>= 4–30 m` wide, `2–15 m` tall)**: Because a granite corestone, welded-tuff tor, or *iwakura* megalith has near-vertical sidewalls ($\alpha_i = 55^\circ\text{–}90^\circ \gg \theta_{\max}$) and a crest height $H = 2\text{–}15\text{ m} > d_{\max}$ while spanning less than one coarse seed cell ($D < W_{\text{step}}$), the seed TIN bridges *underneath* the boulder base from adjacent *masado* soil returns. Every return on the boulder's flanks and summit violates $\alpha_i \le \theta_{\max}$ and $d_i \le d_{\max}$, classifying the entire megalith as **Class 1 (`Unclassified`) or Class 6 (`Building`)** and interpolating a flat phantom soil patch across its footprint!
2. **Cloth Simulation Filter (`CSF`; Zhang et al. 2016)**:
   * Inverts the point cloud ($z' = -z$) and drapes a mass-spring cloth of grid spacing $\Delta_{\text{cloth}}$ and rigidness $R \in \{1, 2, 3\}$. Under standard forestry settings ($\Delta_{\text{cloth}} = 1.5\text{–}2.0\text{ m}$, $R = 2\text{–}3$, classification threshold $h_{cc} = 0.5\text{ m}$), the inverted boulder becomes a deep narrow pit ($D = 4\text{–}12\text{ m}$) into which the stiff cloth cannot sag; points deeper than $h_{cc} = 0.5\text{ m}$ (i.e., the upper $1.5\text{–}14\text{ m}$ of the boulder!) are rejected as non-ground.
3. **Morphological Filters (`PMF` / `SMRF`; Zhang et al. 2003; Pingel et al. 2013)**:
   * Apply grayscale morphological opening $(z \ominus B_w) \oplus B_w$ with increasing window radius $w_k$ and slope-dependent elevation threshold $dh_{\max}(w_k) = s \cdot w_k + dh_0$ (typically $s = 0.15\text{–}0.20$). Any feature whose height-to-width aspect ratio exceeds $H / (D/2) > s$—which includes **every** standing stone, corestone boulder ($H/D \approx 0.4\text{–}1.2$), and narrow tor—is stripped away as an above-ground object.
4. **Sub-2 m Resolution Floor**: Conversely, boulders with $D < 1.5\text{–}2.0\text{ m}$ receive only $1\text{–}4$ ground-level hits at typical Japanese regional ALS densities ($2\text{–}4\text{ pts/m}^2$), making them statistically indistinguishable from shrub/stump clutter (`切り株・低木`) without `>= 15–40 pts/m²` UAV-LiDAR. Thus **isolated boulders and *iwakura* in the $D \in [4\text{ m}, 30\text{ m}]$, $H \in [2\text{ m}, 18\text{ m}]$ regime represent the exact sweet spot for airborne prospection—provided raw `LAS/LAZ` or an ADEM-tuned filter is used**.

#### 3.1.2 Two-Stage ADEM & Point-Cloud Megalith Extraction Pipeline
Following Doneus et al. (2020) and Chiba et al. (2008):
1. **Branch A — When Raw `LAS/LAZ` Point Clouds Are Available (Optimal)**:
   * Compute both a standard bare-earth $\text{DTM}_{\text{strict}}$ and a **Solid-Surface ADEM** using CSF with flexible cloth ($\Delta_{\text{cloth}} = 0.5\text{ m}$, `rigidness = 1`, `slope_smoothing = true`, $h_{cc} = 0.35\text{ m}$) or multi-pass hierarchical robust interpolation (`SCOP++` open-vs-dense vegetation fusion at `6 veg pts/cell`; Doneus et al. 2020) restricted to **last/single returns**.
   * Separate **solid rock boulders** from **dense evergreen shrubs / small buildings** within candidate protrusions ($\Delta z = z_{\text{pt}} - \text{DTM}_{\text{strict}} \in [1.5\text{ m}, 20\text{ m}]$, footprint $12\text{–}900\text{ m}^2$) using four 3D point-cloud invariants in a $r = 1.5\text{ m}$ spherical neighborhood:
     1. **Echo Penetration Ratio**: Solid rock is impermeable; require fraction of single-return pulses $f_{\text{single}} = N(\text{NumberOfReturns}=1)/N_{\text{total}} \ge 0.80$ under leaf-off conditions (or last-return impenetrability: zero echoes inside the interior volume of the boulder hull, unlike tree crowns).
     2. **Local Covariance Planarity / Surface Roughness**: From eigenvalues $\lambda_1 \ge \lambda_2 \ge \lambda_3$ of the 3D neighborhood covariance matrix, scatter $\mathcal{S} = \lambda_3 / \lambda_1 < 0.04$ on rock facets (vs. $\mathcal{S} > 0.12$ in foliage) while global facet normal dispersion across the whole object is non-orthogonal (rejecting modern rectangular huts/sheds where normals cluster at $90^\circ$ azimuths and planar roof pitch).
     3. **Radiometric Laser Intensity ($I_{1064\text{ nm}}$)**: Fresh/lichen-coated dry granite, rhyolite, and chert exhibit high, low-variance NIR laser retro-reflectance compared to multi-scattering canopy returns.
2. **Branch B — When Only Pre-Filtered `0.5–1 m` DEMs Are Available**:
   * Detect surviving bedrock tors, rock-shelter cliffs, and partly truncated boulder plinths via **Red Relief Image Map (`RRIM`; Chiba et al. 2008)** differential openness:
     $$I_L(x, y) = \frac{O_p(x, y; L) - O_n(x, y; L)}{2}, \qquad L \in \{5\text{ m}, 15\text{ m}, 25\text{ m}\}$$
     where positive openness $O_p$ and negative openness $O_n$ are averaged across 8 azimuths. Tors and *iwakura* boulders peak sharply at $I_{L=10\text{ m}} > +12^\circ$ coupled with perimeter slope $> 40^\circ$, whereas truncation scars (where civil filtering sliced off a boulder!) manifest as anomalous flat polygonal plateaus ringed by a steep residual basal collar.

---

### 3.2 Japanese Host-Rock Weathering Physics & AIST GSJ Seamless Geological Map v2 Integration

Sacred *Iwakura* (`磐座` — Shintō/prehistoric rock-descent seats of *kami*, frequently associated with Jōmon/Yayoi ritual pottery deposits at their base, e.g., Ōmiwa-jinja `大神神社` on Mt. Miwa, Koshikiiwa-jinja `越木岩神社` on Mt. Rokkō, Kanayama Megaliths `金山巨石群`) and Jōmon rock shelters (`岩陰・洞穴遺跡`) are **strictly controlled by bedrock lithology and joint-weathering mechanics**:

#### 3.2.1 Four Primary Megalithic & Rock-Shelter Host Lithologies in Japan
1. **Granitoids (`花崗岩・花崗閃緑岩`: Late Cretaceous–Paleogene Sanyō, Ryōke, Abukuma & Kitakami Belts)**:
   * Coarse-grained biotite/hornblende granites develop orthogonal tectonic and unloading sheet joints (`方状節理・シーティング節理`) spaced at **$1\text{–}12\text{ m}$**. Warm humid monsoon groundwater hydrolyzes plagioclase and biotite along joint planes into friable sandy saprolite (**_masado_ `真砂土`**). Subsequent fluvial/slope stripping removes the *masado* matrix, exhuming fresh unweathered **corestones (`コアストーン・玉石`, $D = 2\text{–}15\text{ m}$)**, balanced rocking stones (`ゆるぎ岩`), and ridge-crest **tors (`トア・岩塔`, $H = 4\text{–}20\text{ m}$)** (Linton 1955 two-stage model). Prime *iwakura* & *ishichōba* belts: **Mt. Rokkō (Hyōgo)**, **Setouchi / Shōdoshima / Kurahashi / Inujima**, **Asuka /笠置 / Kizugawa (Nara–Kyōto)**, **Mikawa–Mino**, **ōmi / Tanakami-yama**, and **Saga Kyoseki Park**.
2. **Felsic Welded Tuffs / Ignimbrites (`溶結凝灰岩・大規模火砕流堆積物`)**:
   * Thick cooling units of Late Cretaceous rhyolitic/dacitic ignimbrites—most famously the **Nōhi Rhyolite (`濃飛流紋岩` / Kanayama ash-flow sheet)** in Gifu—and Quaternary caldera ignimbrites (**Aso-4 `阿蘇溶結凝灰岩`**, **Ata**, **Aira/Ito**, **Tōya/Shikotsu**) develop vertical **columnar joints (`柱状節理`)** and sub-horizontal welding-foliation partings (`板状節理`). Frost wedging (`凍結破砕`) and valley incision detach massive angular blocks ($4\text{–}20\text{ m}$) with narrow linear clefts (producing solar-aligned slit shadows as investigated at **Kanayama Megaliths / Iwaya Rock Shelter `金山巨石群・岩屋岩蔭遺跡`**) and cliff-foot overhang shelters (e.g., Kyūshū/Honshū tuff shelters).
3. **Accretionary Bedded Chert (`チャート`) & Mafic Schist (`緑色岩・泥質片岩`)**:
   * Jurassic–Permian accretionary complexes (Mino–Tamba, Chichibu, Sambagawa belts) contain ultra-resistant siliceous chert and metabasite slabs interbedded with weaker mudstone/phyllite. Differential river-undercutting along gorged valleys forms stable S-facing overhangs occupied during the **Incipient–Early Jōmon (`約15,000–8,000 cal BP`)**, exemplified by **Kamikuroiwa Rock Shelter (`上黒岩岩陰遺跡`, Ehime)** and **Hashidate Rock Shelter (`橋立岩陰遺跡`, Chichibu)**.
4. **Paleozoic–Mesozoic Marine Limestone (`石灰岩`) & Miocene Calcareous Sandstone**:
   * Karst dissolution along Chichibu, Akiyoshidai, Taishakukyō (`帝釈峡遺跡群`, Hiroshima), and Kitakami (**Iwate cave cluster**: Karinba /女神洞 /蛇王洞) creates dry phreatic cave mouths and cliff shelters with alkaline $\text{CaCO}_3$-buffered sediments preserving Jōmon human skeletons and bone tools, alongside **Fukui Cave (`福井洞穴`, Sasebo — Miocene Ainoura Group sandstone overhang)**.

#### 3.2.2 AIST GSJ Seamless Digital Geological Map of Japan 1:200,000 V2 (`API v1.3.1`)
Published by AIST Geological Survey of Japan under Government of Japan Standard Terms of Use v2.0 (CC-BY compatible attribution; Nishioka & Nagatsu 2018; API `v1.3.1` live since 2023-10-06), Seamless V2 provides unified nationwide lithological priors across **2,416 `original` units** (plus simplified `level4` ~400 units, `level2` 14 units, `level1` 6 units):

* **XYZ Raster Tile Endpoint** (Web Mercator `EPSG:3857`, zoom `z = 0..13`, identical tile grid to GSI `地理院タイル`):
  ```text
  https://gbank.gsj.jp/seamless/v2/api/1.3.1/tiles/{z}/{y}/{x}.png?layer=g&type=original
  ```
  * `layer`: `'g'` (geology polygons only — **use `layer=g` for machine RGB-to-symbol lookup** so fault `'f'`, boundary `'l'`, and label `'s'` lines do not corrupt pixel RGB values!), `'glf'` (geology + boundaries + faults), `'glfs'` (default composite).
  * `type`: `'original'` (2,416 units, exact unique 24-bit hex `value` per unit), `'level4'` (~400 units), `'level2'` (14 units), `'level1'` (6 units).
* **Point & Bounding-Box REST Legend Lookup Endpoints**:
  ```text
  # Exact lithology JSON at a WGS84 (lat, lon) coordinate:
  https://gbank.gsj.jp/seamless/v2/api/1.3.1/legend.json?point={lat},{lon}&type=original

  # All lithology units intersecting a (south, west, north, east) bounding box:
  https://gbank.gsj.jp/seamless/v2/api/1.3.1/legend.json?box={south},{west},{north},{east}&type=original

  # Full 2,416-unit national lookup table (JSON or TSV):
  https://gbank.gsj.jp/seamless/v2/api/1.3.1/legend.json
  ```
* **Live-Verified GSJ Seamless V2 `original` Symbol Prefix & Hex `value` Rules for Automated Prior Masking**:

| Target Archaeological Context | GSJ V2 `symbol` Regex / Prefix | Live-Verified Benchmark Examples (`symbol` \| `#value` \| `lithology_ja`) |
| :--- | :--- | :--- |
| **Massive / Gneissose Granitoids** (*Iwakura* tors, corestones, *Ishichōba* quarries) | `.*_pam_.*` (massive granite), `.*_pan_.*` (gneissose granite), `level4`: `.*_pf` | `K22_pam_a` \| `#dd9bad` (`花崗岩 塊状` at **Higashi-Rokkō**)<br>`K21_pam_a` \| `#db8ba8` (`花崗岩 塊状` at **Shōdoshima**)<br>`K12_pbg_a` \| `#a1116f` (`斑れい岩` at **Mt. Miwa**) |
| **Felsic Welded Tuffs / Ignimbrites** (*Iwakura* cleft megaliths, tuff rock shelters) | `.*_vas_ap` (dacite & rhyolite large-scale pyroclastic flows), `.*_vis_ap` (andesite pyroclastic flows) | `K21_vas_ap` \| `#ffd3fa` (`デイサイト・流紋岩 大規模火砕流` — Nōhi Rhyolite at **Kanayama Megaliths**)<br>`Q31_vas_ap` \| `#ffd0d7` (Aso welded tuff) |
| **Obsidian-Bearing Felsic / Calc-Alkaline Volcanics** (Tier 5d mining pit-fields) | `Q.*_vas_al` (Quaternary rhyolite/dacite lava), `N.*_vas_al`, `Q12_vis_al` (Kirigamine/Yatsugatake margin) | `Q12_vis_al` \| `#e7a100` (Pleistocene lava/pyroclastics at **Hoshikuso Pass** contact; combine with Meiji COLS obsidian dome polygons) |
| **Andesite / Dacite Castle Quarry Lavas** (Izu *Ishichōba*) | `Q1.*_vis_al`, `Q2.*_vis_al`, `N3.*_vis_al` | `Q12_vis_al` \| `#e7a100` (`安山岩・玄武岩質安山岩 溶岩・火砕岩` at **Usami / Izu Ishichōba**) |
| **Accretionary Chert & High-P/T Schist** (Jōmon cliff overhangs / rock shelters) | `.*_soh_.*` (bedded chert), `.*_mrch_.*` (metachert), `.*_mscpe_.*` / `.*_mscba_.*` (Sambagawa schists) | `C13-J22_soh_J2` \| `#f49800` (`チャート` Mino belt)<br>`K122-Pg12_mscpe_hc` \| `#428cd6` (Sambagawa schist at **Kamikuroiwa**) |
| **Marine Limestone** (Jōmon karst caves & shelters) | `.*_sol($\|_.*)` (marine limestone, sedimentary or accretionary) | `C13-P2_sol_P2` \| `#0064e9` (**Akiyoshidai**)<br>`P12-J_sol_J3` \| `#008ce9` (**Chichibu / Bukō**) |

---

### 3.3 Sengoku–Early Edo Castle Megalith Quarries (`石丁場`, `矢穴石・残念石`, `修羅道`)

During the *Tenka-bushin* (`天下普請`, 1604–1636) state-mobilized reconstructions of **Edo Castle** and **Tokugawa Ōsaka Castle**, feudal *daimyō* squads (`丁場割`) quarried tens of thousands of dressed megaliths from coastal and mountainside boulder fields:

* **Three Canonical *Ishichōba* Complexes**:
  1. **Izu Peninsula & Seishō (`江戸城石垣石丁場跡`, Shizuoka/Kanagawa — National Historic Site)**: Over **170 documented quarry sites** (Usami, Inatori, Hokkawa, Atami, Manazuru) exploiting Early–Middle Pleistocene pyroxene andesite/dacite lava flows and talus boulder aprons within `0.2–3.0 km` of Sagami Bay ports.
  2. **Higashi-Rokkō (`大坂城石垣石丁場跡 東六甲石丁場跡`, Nishinomiya/Ashiya/Kōbe, Hyōgo — National Historic Site, 2018)**: Six *kokuin* (`刻印` daimyō emblem) clusters (`甲山・北山・越木岩・岩ヶ平・奥山・城山刻印群`) exploiting Late Cretaceous Rokkō Granite corestones. Nishinomiya City's 2012–2016 3D airborne LiDAR (`赤色立体地図`) + ground validation survey across `>64,110 m²` mapped open-cut extraction pits (`露天掘り採掘坑`), split corestones, and stone-hauling roads (`石曳道`).
  3. **Shōdoshima (`大坂城石垣石丁場跡 小豆島石丁場跡`, Kagawa — National Historic Site)**: Late Cretaceous granite quarries (`天狗岩・八人石・南谷・豆腐石・大部丁場`) where mountain rock faces connect via valley-floor chutes directly to coastal staging yards (`磯丁場` measuring **$25\text{ m} \times 30\text{ m}$ to $50\text{ m} \times 40\text{ m}$**; Takata / Nabunken 2016).

* **Quantitative Physical Signatures on `0.25–0.5 m` ALS & `0.05–0.15 m` UAV-LiDAR**:
  1. **Abandoned Dressed Megaliths (*Zannenseki* `残念石` / *Kadoishi* `角石` / *Ya-ana-ishi* `矢穴石`)**: Rectangular prism blocks up to **$3.90\text{–}4.00\text{ m} \times 1.50\text{–}1.53\text{ m} \times 1.43\text{–}1.44\text{ m}$** (~$22\text{–}23\text{ metric tons}$, up to $5\text{–}8\text{ m}$ for giant *kagami-ishi*; Nabunken 2016). Iron-wedge splitting slots (**_ya-ana_ `矢穴`**) cut along the upper edge measure **$9\text{–}13\text{ cm}$ mouth length** (`11 cm` mean at Murotsu/Shōdoshima), $5\text{–}8\text{ cm}$ width, $6\text{–}12\text{ cm}$ depth, spaced every $15\text{–}22\text{ cm}$—resolvable directly in `<= 2 cm` UAV photogrammetry/TLS, while in `0.5 m` airborne LiDAR the block itself registers as a **sharp-edged planar prism** (high planarity $\mathcal{P} = (\lambda_2 - \lambda_3)/\lambda_1 > 0.65$) sitting inside an **annular extraction pit (`採掘坑`, $D = 5\text{–}20\text{ m}$, depth $1.0\text{–}4.0\text{ m}$)** dug to expose the buried corestone!
  2. **Sledge Haulage Roads (*Ishibikimichi* `石曳道` / *Shuradō* `修羅道`)**: Heavy timber Y-sledges (`修羅`) rolling on hardwood logs (`コロ`) required **uncurved or wide-radius ($R_{\text{curve}} > 25\text{ m}$), monotonic downslope chutes** of width **$W = 2.5\text{–}5.0\text{ m}$**, incised **$0.3\text{–}1.5\text{ m}$** into valley thalwegs or mid-slope contours at sustained longitudinal gradients of **$5^\circ\text{–}18^\circ$**, terminating at river/coastal embarkation yards (`磯丁場・船積場`). Detecting linear negative-openness corridors linking mid-slope boulder/pit clusters to a paleo-shoreline or navigable river within `<= 3.5 km` powerfully discriminates *ishichōba* quarries from natural talus slopes.

---

## 4. Geodetically Verified Japanese Benchmark Type-Sites (WGS84)

All coordinates below are verified in WGS84 decimal degrees against the UNESCO World Heritage nomination table (Bunkachō 2020), Agency for Cultural Affairs (`国指定文化財等データベース`), and GSI Japan (`地理院地図`):

| Site Name | Japanese Name | Tier / Subclass | WGS84 Lat, Lon | Elev. (TP) | Key Ground-Truth Dimensions & GSJ V2 Lithology |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Kasori Shell Midden** | `特別史跡 加曽利貝塚` | Tier 5a (`環状・馬蹄形貝塚`) | `35.6265, 140.1636` | `28 m` | North ring `160×140 m`, South horseshoe `190×150 m`, shell `2.0–2.5 m` thick on *Kuroboku*/Shimōsa terrace |
| **Soya Shell Midden** | `史跡 曽谷貝塚` | Tier 5a (`馬蹄形貝塚`) | `35.7472, 139.9364` | `24 m` | `240×210 m` horseshoe opening N to *yato* valley; largest single horseshoe midden in Japan |
| **Horinouchi Shell Midden** | `史跡 堀之内貝塚` | Tier 5a (`馬蹄形貝塚`) | `35.7581, 139.9125` | `23 m` | `210×110 m` Late Jōmon type-site horseshoe shell midden overlooking Kokubun valley |
| **Nakazato Shell Midden** | `史跡 中里貝塚` | Tier 5a (`低地純貝層貝塚`) | `35.7454, 139.7530` | `6 m` | Coastal processing ridge; `4.3–4.5 m` pure oyster/clam shell bed (`~92,700 m³` volume) |
| **Kitakogane Shell Midden** | `史跡 北黄金貝塚` | Tier 5a (`貝塚・水場遺構`) | `42.4022, 140.9117` | `25 m` | `14.4 ha` Early Jōmon upland shell mounds (`5` middens up to `2 m` thick) above Uchiura Bay |
| **Kiusu Earthwork Burial Circles** | `史跡 キウス周堤墓群` | Tier 5b (`周堤墓群`) | `42.8867, 141.7167` | `18 m` | `9` circular burial embankments; Mound 1 `D=83 m`, Mound 2 `D=73–75 m`, relief `4.7–5.4 m` |
| **Terano-Higashi Site** | `史跡 寺野東遺跡` | Tier 5b (`環状盛土遺構`) | `36.3145, 139.8008` | `43 m` | `~165 m` N–S circular earthen mound (`15–30 m` wide, `~2 m` high) around scraped central plaza |
| **Inonagawari Site** | `史跡 井野長割遺跡` | Tier 5b (`環状盛土遺構`) | `35.7220, 140.1422` | `26 m` | `~160 m` outer ring of `5+` earthen mounds around `~80 m` scraped loam central plaza |
| **Sannai-Maruyama Site** | `特別史跡 三内丸山遺跡` | Tier 5c (`盛土遺構・大型集落`) | `40.8103, 140.6989` | `22 m` | `23.5 ha`; West *Morido* `100×60 m` (`1.8 m` thick), North/South *Morido* (`~2.0–2.6 m` high), `32×10 m` longhouse |
| **Goshono Site** | `史跡 御所野遺跡` | Tier 5c (`盛土・配石墓群`) | `40.1981, 141.3058` | `200 m` | `5.5 ha` terrace; central stone-circle cemetery flanked by ritual *morido* (`~190 m` cumulative arc) |
| **Komakino Stone Circle** | `史跡 小牧野遺跡` | Tier 5c (`環状列石・造成盛土`) | `40.7375, 140.7278` | `145 m` | `55 m` concentric stone circle on artificial Jōmon cut-and-fill hillslope terrace |
| **Ōfune Site** | `史跡 大船遺跡` | Tier 5c (`大型深掘り竪穴群`) | `41.9575, 140.9250` | `35 m` | `100+` overlapping deep pit-dwellings (`1.5–2.2 m` dug floor depth) + ritual *morido* |
| **Hoshikuso Pass Obsidian Mine** | `史跡 星糞峠黒曜石原産地遺跡` | Tier 5d (`黒曜石採掘址群`) | `36.1364, 138.1567` | `1,490 m` | `4.5–6.6 ha` slope; `195+` mining craters (`D=3–15 m`), `1–2 m` spoil, `2.5 m` shafts (`Q12_vis_al` / rhyolite margin) |
| **Kanayama Megaliths (Iwaya)** | `金山巨石群・岩屋岩蔭遺跡` | Tier 6a/b (`巨石・岩陰遺跡`) | `35.7595, 137.1595` | `370 m` | `7–12 m` angular welded-tuff blocks & solar slit passages + Jōmon shelter; GSJ `K21_vas_ap` (`濃飛流紋岩`) |
| **Koshikiiwa-jinja (*Koshikiiwa*)** | `越木岩神社・甑岩（磐座）` | Tier 6a (`花崗岩磐座`) | `34.7569, 135.3081` | `145 m` | `~10 m` high, `~40 m` circumference Rokkō Granite tor worshiped as *iwakura* & scarred by Edo *ya-ana* wedges (`K22_pam_a`) |
| **Kamikuroiwa Rock Shelter** | `史跡 上黒岩岩陰遺跡` | Tier 6b (`縄文草創期岩陰`) | `33.6503, 132.9569` | `400 m` | Incipient Jōmon (~14,500 cal BP) SSW-facing overhang beside Kuma River; GSJ `K122-Pg12_mscpe_hc` / mafic-chert cliff |
| **Higashi-Rokkō *Ishichōba*** | `史跡 大坂城石垣石丁場跡 東六甲` | Tier 6c (`花崗岩石丁場`) | `34.7755, 135.3185` | `240 m` | `6.4 ha` designated core (Kabutoyama *kokuin* cluster); ALS-mapped quarry pits, *ya-ana* boulders & haulage paths (`K22_pam_a`) |
| **Shōdoshima *Ishichōba* (Tenguiwa)** | `史跡 大坂城石垣石丁場跡 小豆島` | Tier 6c (`花崗岩石丁場`) | `34.5142, 134.3397` | `120 m` | Late Cretaceous granite (`K21_pam_a`) mountain quarry + valley *shuradō* + Iwatani coastal *isochōba* |
| **Izu Inatori / Usami *Ishichōba*** | `史跡 江戸城石垣石丁場跡` | Tier 6c (`安山岩石丁場`) | `35.0150, 139.0750` | `180 m` | >170 Edo Castle quarries in Pleistocene andesite lavas/talus (`Q12_vis_al`, `Q33-H_sfd`) with *shuradō* & *zannenseki* |

---

## 5. Multimodal Algorithmic Pipeline Recommendations for `Palimpset`

1. **Tier 5a Shell-Midden Detector (`DEM Paleocoastline + Bare-Soil SSMI + LRM Ring`)**:
   * Mask candidate terrain to Pleistocene upland rims (`z = 12–45 m` TP, slope `< 8°`) within `350 m` of the reconstructed `+3.0 m` TP *Jōmon Transgression* drowned-valley (*yato*) boundary.
   * Fuse multi-winter bare-soil (`NDVI < 0.25`) Sentinel-2 / aerial ortho **Shell-Soilmark Index (`SSMI`)** anomalies with `0.5–1 m` LiDAR LRM (`r = 40 m`) annular/horseshoe matched filters ($D \in [70\text{ m}, 250\text{ m}]$).
2. **Tier 5b/c/d Forested Earthwork & Pit-Field Detector (`RRIM + Multi-Scale DoG / Mexican-Hat Bank`)**:
   * Compute Chiba et al. (2008) `RRIM` differential openness $I_L = (O_p - O_n)/2$ at $L = 5\text{ m}$ (pit-houses $D=4\text{–}10\text{ m}$, obsidian craters $D=3\text{–}15\text{ m}$) and $L = 25\text{–}50\text{ m}$ (*shūteibo* $D=18\text{–}83\text{ m}$, *kanjō morido* $D=120\text{–}170\text{ m}$, ceremonial *morido*).
   * Intersect dense crater-swarm detections ($\ge 30\text{ pits/ha}$, $\sigma_{\text{LRM}} > 0.25\text{ m}$) with GSJ Seamless V2 felsic volcanic / rhyolite boundaries to isolate Jōmon obsidian/siliceous-shale mines from WWII bomb craters or charcoal kilns (`炭焼窯`).
3. **Tier 6a/b/c Lithology-Guided Megalith, Rock-Shelter & *Ishichōba* Detector (`GSJ v2 API + Raw LAS / ADEM`)**:
   * Query AIST GSJ Seamless V2 (`layer=g&type=original`) to construct host-rock probability priors (`.*_pam_.*` / `.*_pan_.*` granitoids, `.*_vas_ap` welded tuffs, `.*_soh_.*` cherts, `.*_sol.*` limestones, `Q.*_vis_al` Izu/Setouchi lavas).
   * **Never rely solely on civil bare-earth DTMs for boulder/*iwakura* detection**: ingest raw `LAS/LAZ` (or ADEM refiltered with CSF $\Delta_{\text{cloth}} = 0.5\text{ m}$, `rigidness = 1`) and score $4\text{–}30\text{ m}$ single-return planar protrusions ($f_{\text{single}} \ge 0.80$, $\lambda_3/\lambda_1 < 0.04$).
   * Flag ***Ishichōba* complexes** where ADEM angular block clusters (`1.5–6 m`) co-occur with negative-relief extraction pits (`5–20 m`) and linear constant-grade ($5^\circ\text{–}18^\circ$) valley/slope haulage grooves (`石曳道・修羅道`) within `3.5 km` of navigable water.

---

## 6. References & Archived Open-Access Corpus (`docs/research/papers/tier5_6/`)

1. **Ambiru, M., Shimada, K., & Takayama Site Cluster Research Group** (2001). 星糞峠縄文時代黒耀石採掘鉱山の研究 — 長野県鷹山遺跡群 [Study of the Hoshikuso Pass Jōmon Period Obsidian Mine]. *Nihon Kōkogaku (Journal of the Japanese Archaeological Association)*, 8(11), 123–139. DOI: `10.11215/nihonkokogaku1994.8.11_123`. (`ambiru_2001_hoshikuso_obsidian_mine.pdf`)
2. **Aomori Prefectural Board of Education** (2010). *特別史跡三内丸山遺跡 年報14* [Special Historic Site Sannai-Maruyama Annual Report Vol. 14: West, North, and South *Morido*]. Aomori Prefecture, 82 pp. (`aomori_2010_sannai_maruyama_morido_nenpo14.pdf`)
3. **Axelsson, P.** (2000). DEM generation from laser scanner data using adaptive TIN models. *Int. Arch. Photogramm. Remote Sens.*, 33(B4/1), 110–117.
4. **Bunkachō [Agency for Cultural Affairs, Japan]** (2020). *北海道・北東北の縄文遺跡群 世界遺産推薦書* [Jōmon Prehistoric Sites in Northern Japan: UNESCO World Heritage Nomination Dossier]. Government of Japan, 349 pp. (`bunkacho_2020_jomon_world_heritage_nomination_ja.pdf`)
5. **Chiba, T., Kaneta, S., & Suzuki, Y.** (2008). Red Relief Image Map: New visualization method for three dimensional data. *Int. Arch. Photogramm. Remote Sens. Spatial Inf. Sci.*, XXXVII(B2), 1071–1076. (`chiba_2008_red_relief_image_map_lidar.pdf`)
6. **Chitose City Board of Education** (2020). *史跡キウス周堤墓群保存活用計画書* [Preservation and Utilization Plan for the Historic Site Kiusu Earthwork Burial Circles]. Chitose City, Hokkaidō.
7. **Doneus, M., Mandlburger, G., & Doneus, N.** (2020). Archaeological ground point filtering of airborne laser scan derived point-clouds in a difficult Mediterranean environment. *Journal of Computer Applications in Archaeology*, 3(1), 92–108. DOI: `10.5334/jcaa.44`. (`doneus_2020_als_filtering_standing_stones_outcrops.pdf`)
8. **Horikoshi, M.** (2018). 日本列島の貝塚と加曽利貝塚 [Shell middens of the Japanese archipelago and Kasori Shell Midden]. *Kaizuka Hakubutsukan Kiyō*, 44, 1–24.
9. **Kita City Board of Education** (2018). *史跡中里貝塚保存活用計画書* [Preservation and Utilization Plan for the Historic Site Nakazato Shell Midden]. Kita-ku, Tokyo, 46 pp. (`kita_2018_nakazato_shell_midden.pdf`)
10. **Kosugi, M.** (1989). 完新世における東京湾の海岸線の変遷 [Coastline evolution of Tokyo Bay during the Holocene]. *Geographical Review of Japan, Ser. A*, 62(5), 359–374. DOI: `10.4157/grj1984a.62.5_359`. (`kosugi_1989_paleo_okutokyo_bay_jomon_transgression.pdf`)
11. **Matsushima, Y.** (1984). 日本列島における後氷期の浅海性貝類群集 [Shallow marine molluscan assemblages of Postglacial period in the Japanese Islands]. *Bulletin of the Kanagawa Prefectural Museum (Natural Science)*, 15, 37–109. (`matsushima_1984_jomon_transgression_shell_assemblages.pdf`)
12. **Nishioka, Y., & Nagatsu, J.** (2018). 日本シームレス地質図V2 Web APIの開発と公開 [Development and publishing of the Seamless Geological Map of Japan V2 Web API]. *Geoinforum 2018 Abstracts*, 13, 25–26; API `v1.3.1` docs at `https://gbank.gsj.jp/seamless/v2/api/1.3.1/`. (`nishioka_nagatsu_2018_gsj_seamless_v2_api.pdf`)
13. **Oikawa, Y., Suda, Y., Takamura, Y., et al.** (2016). 長野県霧ヶ峰地域における黒曜石原産地の研究 [Study on obsidian sources in the Kirigamine region, Nagano Prefecture]. *Natural Resource Environment and Humans (資源環境と人類)*, 6, 15–36. (`oikawa_2016_kirigamine_obsidian_sources.pdf`)
14. **Pingel, T. J., Clarke, K. C., & McBride, W. A.** (2013). An improved simple morphological filter for the terrain classification of airborne LIDAR data. *ISPRS J. Photogramm. Remote Sens.*, 77, 21–30.
15. **Štular, B., Lozić, E., & Eichert, S.** (2021). Airborne LiDAR-derived digital elevation model for archaeology. *Remote Sensing*, 13(9), 1855. DOI: `10.3390/rs13091855`.
16. **Takata, Y. / Nara National Research Institute for Cultural Properties [Nabunken]** (2016). *大坂城石垣石丁場跡小豆島石丁場跡の海中残石分布調査 第4章 考察* [Shōdoshima *Ishichōba* Quarry Survey, Ch. 4]. Nabunken Repository `11177/6672`, 25–37. (`nabunken_2016_shodoshima_ishichoba_quarry.pdf`)
17. **Takanashi, T.** (2009). 環状盛土遺構を有する遺跡の解釈 [Interpretation of sites with circular earthwork mounds]. *Bull. Nat. Hist. Mus. & Inst., Chiba - Humanities*, 11(1), 51–65. (`takanashi_2009_kanjo_morido_circular_mounds.pdf`)
18. **Zhang, W., Qi, J., Wan, P., Wang, H., Xie, D., Wang, X., & Yan, G.** (2016). An easy-to-use airborne LiDAR data filtering method based on cloth simulation. *Remote Sensing*, 8(6), 501. DOI: `10.3390/rs8060501`.
