# PALIMPSEST — Theoretical & Algorithmic Specification (`THEORY.md`)

**Project:** PALIMPSEST — Airborne LiDAR Archaeological Prospection & *Seeing Space* WebGPU Bench  
**Study Zone:** Takatenjin West Ridge / Ryōgonjisan (`高天神城西尾根・楞厳地山`), Kakegawa, Shizuoka Prefecture, Japan  
**Status:** §1–4 Authored in Phase 1b; §5–9 Populated in Phase 3 Integration

---

## §1 Study Zone, Data Provenance & Coordinate Systems

### 1.1 Study Zone Selection Rationale

Six candidate *yamajiro* (mountain castle) zones across Shizuoka Prefecture were evaluated against three simultaneous criteria: (a) dense forest canopy (`> 70%` area with CHM $> 10\text{ m}$, `< 10%` ground return ratio), (b) total raw `.zip` bundle $\le 3.5\text{ GB}$ (fitting host disk budget after `.laz` compression), and (c) multi-era GSI historical aerial availability (`ort_USA10`, `ort_old10`, `gazo1`, `seamlessphoto`).

| Candidate Site | `ort_USA10` (1945–50) | `ort_old10` (1961–69) | `gazo1` (1974–78) | `seamlessphoto` | S3 2021 Original (35 tiles) | Decision |
|---|---|---|---|---|---|---|
| **Takatenjin West Ridge (`高天神城西尾根`)** | HTTP 404 | **HTTP 200** | **HTTP 200** | **HTTP 200** | **~3.1 GB** `.zip` (**1.482 GB** `.laz`, 35/35) | **SELECTED (Locked)** |
| Mariko Castle (`丸子城`) | HTTP 200 | HTTP 200 | HTTP 200 | HTTP 200 | 16.581 GB `.zip` (35/35) | Exceeds disk budget |
| Suwahara Castle (`諏訪原城`) | HTTP 404 | HTTP 200 | HTTP 200 | HTTP 200 | 4.73 GB `.zip` (35/35) | Exceeds disk + no USA10 |
| Koyama Castle (`小山城`) | HTTP 404 | HTTP 200 | HTTP 200 | HTTP 200 | 2.08 GB `.zip` (35/35) | Lowland/urban edge; no USA10 |
| Yamanaka / Nirayama / Kokokuji | HTTP 404 | HTTP 200 | — | — | 0/35 in `virtual-shizuoka` | No 2021/2025 coverage |
| Takane Castle (`高根城`) | HTTP 404 | HTTP 404 | — | — | 2/35 (2021) + 33/35 (2025, 13.53 GB) | Exceeds disk + no old aerials |

No candidate satisfied both `ort_USA10 == 200` and `total_zip <= 3.5 GB`. Furthermore, per-tile CHM profiling across Takatenjin showed that the easternmost valley columns (`X ∈ [-42800, -42000]`) drop onto open agricultural plain (`CHM > 10 m = 7%–42%`), lowering `[-44000, -42000]` to `57.4%`. Shifting the $2.0\text{ km} \times 2.1\text{ km}$ window $800\text{ m}$ West onto the continuous **Takatenjin West Ridge / Ryōgonjisan (`高天神城西尾根・楞厳地山`)** massif (`X ∈ [-44800, -42800], Y ∈ [-145500, -143400]`, immediately adjacent $214\text{ m}$ West of Takatenjin Castle main keep) achieves **`76.01%`** $\text{CHM} > 10\text{ m}$ canopy coverage (CSF-verified across all 35 tiles, well above the $> 70\%$ threshold) while preserving full 3-era GSI aerial coverage and rich ridge/mountain-castle earthwork context.

### 1.2 Coordinate Reference Systems & Grid Convention

- **Primary Projected CRS:** `EPSG:6676` — **JGD2011 / Japan Plane Rectangular CS Zone VIII** (`+proj=tmerc +lat_0=36 +lon_0=138.5 +k=0.9999 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs`).
  - *Note on VLR Provenance:* Raw `virtual-shizuoka` LAS 1.2 Point Format 3 headers have empty VLRs (`vlrs: []`). The CRS is uniquely determined by the Kokudo Kihonzu (国土基本図) `08` prefix in every tile ID (`08OC7888..08OC8942`).
- **Metric Study Bounding Box (`EPSG:6676`):**
  - $X \in [-44800.0, -42800.0]\text{ m}$ ($2000\text{ m}$ East–West)
  - $Y \in [-145500.0, -143400.0]\text{ m}$ ($2100\text{ m}$ North–South)
  - Total area: $4.20\text{ km}^2$ ($4000 \times 4200$ cells at $0.5\text{ m}$ spacing).
- **WGS84 Geographic Bounding Box (`EPSG:4326`):**
  - Latitude $\phi \in [34.687450^\circ, 34.706467^\circ]\text{ N}$, Longitude $\lambda \in [138.010940^\circ, 138.032879^\circ]\text{ E}$.
- **Canonical Raster & Azimuth Convention:**
  - Right-handed grid of shape `(ny, nx)`: `col` increases Eastward (`+X`), `row` increases Northward (`+Y`), with `(x0, y0)` at the SW outer corner.
  - Flow/aspect angles $\theta \in [0, 2\pi)$ are measured counter-clockwise from `+East` ($\theta = \operatorname{atan2}(v_y, v_x)$); geographic bearing CW from North is $(90^\circ - \theta_{\text{deg}}) \bmod 360^\circ$.

### 1.3 Data Provenance & Measured Canopy Coverage

- **Airborne LiDAR (`s3://virtual-shizuoka/`, anonymous HTTPS):**
  - 35 contiguous `400 m × 300 m` tiles (`2021/LP/Original/08/OC/78/08OC78{88,89,98,99}`, `79/08OC79{80..82,90..92}`, `88/08OC88{08..49}`, `89/08OC89{00..42}`), LAS 1.2 Point Format 3, up to 7 returns per pulse.
  - Total cached `.laz` size: **`1.482 GB`** (`195,951,253` raw points, mean density `46.66 pts/m²`, LAS class-2 ground ratio `6.46%`).
  - Measured CSF-verified canopy coverage ($1.0\text{ m}$ verification grid, $d_{\text{cloth}} = 1.0\text{ m}$, $R = 2$, $h_{\text{cc}} = 0.35\text{ m}$):
    - $\text{CHM} > 10\text{ m}$: **`76.01%`** (exceeds `> 70%` requirement)
    - $\text{CHM} > 5\text{ m}$: **`82.86%`**, $\text{CHM} > 2\text{ m}$: **`86.09%`**
    - Mean CHM: **`17.46 m`**, 95th-percentile CHM: **`34.88 m`**
    - CSF ground return ratio: **`7.96%`**, bare-earth DTM elevation range: **`[44.26, 212.93] m`**
- **GSI Historical Aerial Imagery (`cyberjapandata.gsi.go.jp/xyz/`, `国土地理院`):**
  - Cached at zoom levels $z \in \{14, 15, 16, 17\}$ (119/119 tiles per available layer):
    - `ort_old10` (1961–1969 B&W orthophoto, PNG)
    - `gazo1` (1974–1978 color aerial photo, JPG)
    - `seamlessphoto` (current composite orthophoto, JPG)
    - `ort_USA10` (1945–1950 US Army aerial, PNG): HTTP 404 across all 119 tiles (unavailable at this coordinate).
- **OSM & Wikipedia/Wikidata Historic Anchors:**
  - OpenStreetMap API v0.6 (`osm_features.json`): 12,873 nodes, 1,182 ways, 1,289 tagged features (116 historic/peak/natural features).
  - Key Reference Anchors (`historic_anchors.json`): in-zone ridge peaks `楞厳地山` (`node/9822741018`, `220.9 m`, `X=-43752, Y=-144334`) and `Peak 174 m` (`node/4525881945`, `X=-43431, Y=-145005`), plus `上土方嶺向` and adjacent (`214 m` East) Takatenjin Castle main keep (`高天神城跡`, `node/2501534782`, `高天神山`, `Q110911369`) and 22 Japanese Wikipedia geosearch entries.

---

## §2 First-Principles Terrain & Filtering Mathematics

### 2.1 Chunked Streaming & Memory Guardrail

To keep peak host RSS strictly $< 4\text{ GB}$ on 16 GiB hardware, the point cloud is processed in non-overlapping core chunks of $500\text{ m} \times 500\text{ m}$ expanded by a $50\text{ m}$ overlap halo ($600\text{ m} \times 600\text{ m}$ total read window per chunk). Only points within the core $[X_c, X_c+500) \times [Y_c, Y_c+500)$ are committed to the global $0.5\text{ m}$ grids (`dtm`, `dsm`, `chm`, `rho_gnd`), eliminating boundary artifacts from cloth simulation and horizon-angle rays while bounding peak memory to a single chunk.

### 2.2 Zhang et al. (2016) Cloth Simulation Filter (CSF) & Provenance Gate

Given raw chunk points $\mathbf{p}_i = (x_i, y_i, z_i)$, CSF inverts the point cloud ($z'_i = -z_i$) and simulates a damped mass-spring cloth over a regular grid of spacing $d_{\text{cloth}} \in [0.5, 1.0]\text{ m}$ (default $d_{\text{cloth}} = 0.75\text{ m}$):

$$m \frac{\partial^2 \mathbf{X}}{\partial t^2} = \mathbf{F}_{\text{ext}}(\mathbf{X}) + \mathbf{F}_{\text{int}}(\mathbf{X})$$

with steep-slope rigidness $R = 2$, slope post-processing enabled (`bSloopSmooth = True`) to conform across sharp *kuruwa* scarps and *horikiri* walls, time step $\Delta t = 0.65$, and $500$ iterations. After un-inverting the settled cloth surface $z_{\text{cloth}}(x, y)$, a point $\mathbf{p}_i$ is classified as **ground** iff:

$$|z_i - z_{\text{cloth}}(x_i, y_i)| \le h_{\text{cc}}, \qquad h_{\text{cc}} \in [0.25, 0.40]\text{ m} \text{ (default } 0.30\text{ m)}$$

From the classified returns, on every $0.5\text{ m} \times 0.5\text{ m}$ cell ($A_{\text{cell}} = 0.25\text{ m}^2$):
1. **Bare-earth DTM** $z_{\text{gnd}}(x, y)$: mean/median of ground returns in cell, with natural-neighbor / linear TIN interpolation only over empty cells.
2. **Canopy Height Model** $z_{\text{chm}}(x, y) = \max\big(0, z_{\text{first}}(x, y) - z_{\text{gnd}}(x, y)\big)$, where $z_{\text{first}}$ is the 98th-percentile / maximum return elevation per cell.
3. **Ground Return Density** $\rho_{\text{gnd}}(x, y)$ (`pts/m²`): smoothed local ground count per $\text{m}^2$ (e.g., $1\text{ m}$ radius or $2 \times 2$ cell count divided by area).
4. **Anti-Hallucination Provenance Gate (Non-Negotiable):** Any cell or candidate feature with $\rho_{\text{gnd}} < 0.5\text{ pts/m}^2$ (where TIN interpolation bridges canopy dropout into planar facets) is masked and penalized so synthetic TIN facets are never promoted as archaeological structures.

### 2.3 Multi-Scale Yokoyama et al. (2002) Topographic Openness

For radial search distance $L \in \{10, 25, 50\}\text{ m}$ and $N_{\text{az}} = 16$ equiangular azimuths $\alpha_k = 2\pi k / N_{\text{az}}$:

$$\beta_{L,k} = \max_{0 < d \le L} \arctan\!\left(\frac{z(x + d\cos\alpha_k, y + d\sin\alpha_k) - z(x, y)}{d}\right), \qquad \delta_{L,k} = \max_{0 < d \le L} \arctan\!\left(\frac{z(x, y) - z(x + d\cos\alpha_k, y + d\sin\alpha_k)}{d}\right)$$

The zenith ($\phi_{L,k} = \frac{\pi}{2} - \beta_{L,k}$) and nadir ($\psi_{L,k} = \frac{\pi}{2} - \delta_{L,k}$) angles average to **Positive Openness** $\Phi_L$, **Negative Openness** $\Psi_L$, and **Differential Openness** $I_L$:

$$\Phi_L = \frac{1}{N_{\text{az}}}\sum_{k=0}^{N_{\text{az}}-1} \phi_{L,k}, \qquad \Psi_L = \frac{1}{N_{\text{az}}}\sum_{k=0}^{N_{\text{az}}-1} \psi_{L,k}, \qquad I_L = \frac{\Phi_L - \Psi_L}{2}$$

Convex ridge crests and *dorui* (earthen ramparts) look out onto open sky above and drop steeply below ($\Phi_L > \frac{\pi}{2} > \Psi_L$), yielding positive differential openness $I_L > 0$. Conversely, incised *horikiri* trenches, ditches, and kiln pits are occluded overhead while remaining unoccluded from below ($\Phi_L < \frac{\pi}{2} \le \Psi_L$), yielding negative differential openness $I_L < 0$.

### 2.4 Chiba et al. (2008) Red Relief Image Map (RRIM)

Using topographic slope $\theta_{\text{slope}} = \arctan|\nabla z_{\text{gnd}}|$ and differential openness $I_L = (\Phi_L - \Psi_L)/2$ (at $L = 10\text{ m}$):
- **Slope saturation:** $S_{\text{norm}} = \operatorname{clip}(\theta_{\text{slope}} / \theta_{\max}, 0, 1)$ ($\theta_{\max} = 45^\circ$), mapped to Red chroma so steep scarps glow crimson.
- **Openness brightness:** $V_{\text{norm}} = \operatorname{clip}\big((I_L + I_{\text{clip}}) / (2 I_{\text{clip}}), 0, 1\big)$ ($I_{\text{clip}} = 0.5\text{ rad}$), modulating luminance so ridges stay bright and ditches/base-of-scarps darken without directional hillshade azimuth bias.

### 2.5 Zakšek et al. (2011) Sky-View Factor (SVF)

Sky-View Factor integrates the visible sky hemisphere above horizon elevation angles $\gamma_k = \max(0, \beta_{L,k})$ over $N_{\text{az}} = 16$ azimuths:

$$\text{SVF} = 1 - \frac{1}{N_{\text{az}}} \sum_{k=0}^{N_{\text{az}}-1} \sin\gamma_k \;\in [0, 1]$$

### 2.6 Hesse (2010) Local Relief Model (LRM)

To isolate decimeter-to-meter earthworks from macro-scale mountain relief:
1. Smooth $z_{\text{gnd}}$ with a low-pass Gaussian/circular kernel of radius $R_{\text{lrm}} = 15.0\text{ m}$ to obtain macro-trend $z_{\text{smooth}}$.
2. Compute initial residual $\Delta z_0 = z_{\text{gnd}} - z_{\text{smooth}}$, identify zero-crossing contours ($\Delta z_0 \approx 0$), and re-interpolate the purged background surface $z_{\text{purged}}$ across positive/negative local anomalies (or Gaussian-purged breakline trend) so $\text{LRM} = z_{\text{gnd}} - z_{\text{purged}}$ preserves true positive rampart heights and negative ditch depths without overshoot halos.

### 2.7 Kokalj & Somrak (2019) Visualization for Archaeological Topography (VAT)

VAT combines four complementary layers in a perception-balanced RGB stack (from bottom to top):
1. Analytical hillshade ($315^\circ$ azimuth, $35^\circ$ elevation) — base shading
2. Slope gradient (inverted grayscale, luminosity blend) — scarp crispness
3. Positive openness $\Phi_L$ (overlay/soft-light) — micro-ridge/rampart contrast
4. Sky-View Factor $\text{SVF}$ (multiply) — sunken ditch & pit legibility

### 2.8 Tarboton (1997) $D_\infty$ Flow Direction, Upslope Area & Drainage Violation

On each $3 \times 3$ neighborhood, 8 planar triangular facets $(e_0, e_1, e_2)$ share the center cell $e_0$. For each facet $m \in \{1..8\}$ with local side vectors of length $d_1 = \Delta x, d_2 = \Delta x$:

$$s_1 = \frac{z_0 - z_1}{d_1}, \qquad s_2 = \frac{z_1 - z_2}{d_2}, \qquad r = \arctan2(s_2, s_1)$$

If $r$ lies outside $[0, \arctan(d_2/d_1)]$, it is clamped to the nearest facet edge ($0$ or $\pi/4$) and slope magnitude is taken along that edge; otherwise $|\mathbf{s}| = \sqrt{s_1^2 + s_2^2}$. The facet with maximum downslope $s_{\max} > 0$ defines the continuous flow angle $\theta_{D\infty} \in [0, 2\pi)$ (CCW from `+East`), and **upslope contributing area** $A$ is propagated recursively in topological elevation order by splitting each cell's area proportionally between the two adjacent downslope neighbor cells bracketing $\theta_{D\infty}$.

**Drainage-Violation Score** $V_{\text{drain}} \in [0, 1]$ flags anthropogenic interruptions of natural hillslope runoff:
- **Flat-terrace violation:** Low local slope ($\theta_{\text{slope}} < 5^\circ$) embedded on a steep hillslope background ($\bar{\theta}_{\text{bg}} > 18^\circ$) where $D_\infty$ flow vectors diverge/deflect sharply around a bounded bench.
- **Transverse ridge-cut (*horikiri*) violation:** Sharp negative openness ($I_{10} < 0$) and concave profile whose axis runs $70^\circ\text{–}90^\circ$ transverse to the ridge/flow direction while carrying near-zero upslope contributing area ($A \ll$ natural gully threshold), distinguishing dry castle *horikiri* from fluvial ravines.

### 2.9 Benjamini & Hochberg (1995) Spatial FDR Control

Given $m$ candidate regions with calibrated local geomorphic $p$-values $p_{(1)} \le p_{(2)} \le \dots \le p_{(m)}$ (derived against the empirical null distribution of rugged forested hillslope background patches), the step-up cutoff at target false discovery rate $q = 0.05$ finds:

$$k^* = \max\left\{ k \in \{1,\dots,m\} \;\middle|\; p_{(k)} \le \frac{k}{m} q \right\}$$

All candidates $1 \dots k^*$ are retained; adjusted $q$-values are computed via monotone step-up clamping $q_{(k)} = \min_{j \ge k} \min\!\big(1, \frac{m}{j} p_{(j)}\big)$.

---

## §3 3-Morphology Detector, Geomorphic Falsification & Multi-Temporal Classification

### 3.1 Three Anthropogenic Morphologies

Every candidate must first pass the **Provenance Gate** ($\bar{\rho}_{\text{gnd}} \ge 0.5\text{ pts/m}^2$ and minimum interior $\rho_{\text{gnd}} \ge 0.5\text{ pts/m}^2$). Survivors are segmented and scored across three morphology classes:

1. **Terraced Pads & Retaining Walls (*kuruwa*, *tanada*, *haison*):**
   - Interior tread slope $|\nabla z_{\text{gnd}}| < 5^\circ$
   - Contiguous pad area $A_{\text{pad}} \in [15, 1500]\text{ m}^2$
   - Annular/adjacent mountain background slope $\bar{\theta}_{\text{bg}} > 18^\circ$
   - Crisp bounding riser/scarp with local slope $> 30^\circ$ and step height $\ge 0.5\text{ m}$
2. **Circular Mounds & Charcoal Kiln Pits (*kofun*, *sumigama*, pit dwellings):**
   - Equivalent radius $r \in [1.5, 25.0]\text{ m}$
   - High circularity ($4\pi A / P^2 \ge 0.65$) and closed annular rim in $\text{LRM} / I_{10}$
   - Strictly off active stream thalwegs (low upslope contributing area $A < 1500\text{ m}^2$ and high drainage-violation / rim closure)
3. **Ridge-Cutting Incisions (*horikiri*, ancient passes):**
   - Elongated negative-LRM / negative-$I_{10}$ trough intersecting a convex ridge crest
   - Axis oriented $70^\circ\text{–}90^\circ$ transverse to local ridge trend / $D_\infty$ downslope gradient
   - Near-zero upslope contributing area $A$ at the saddle flanks (proving non-fluvial origin)

### 3.2 Geomorphic & Infrastructure Falsifiers

Surviving FDR detections are tested against explicit rejection rules:
- **Forestry Cut-and-Fill Switchback Falsifier:** Rejects linear contour-following benches of uniform width $\approx 3.0\text{–}4.5\text{ m}$ with continuous longitudinal connectivity $> 60\text{ m}$, hairline switchback bends, or alignment with OSM `highway=track|path|service`.
- **Natural Slump / Fluvial Gully Falsifier:** Rejects depressions aligned parallel ($< 25^\circ$) to steepest downslope flow with high upslope contributing area ($A \ge 2000\text{ m}^2$) or open downslope outlet lacking an enclosing rim.
- **Modern OSM Infrastructure Falsifier:** Rejects features overlapping or buffered within $15\text{ m}$ of OSM-mapped buildings, paved roads, power transmission towers (`power=tower`), water tanks, or modern industrial clearings.

### 3.3 Time-Machine Diff Classification (Class A / B / C)

Cross-referencing surviving candidates against 1961–1969 (`ort_old10`), 1974–1978 (`gazo1`), current (`seamlessphoto`), current CHM, and OSM/Wikipedia historic anchors:
- **Class A (Pre-modern / Unmapped Canopy-Hidden):** Forested ($\text{CHM} > 5\text{ m}$) in both historical aerials and today, absent from OSM modern infrastructure and outside documented castle core tags — primary unmapped discovery targets.
- **Class B (Ghost Settlement / Abandoned Terraces):** Visible as open agricultural terraces, clearing, or structures in 1961–1978 aerials (`ort_old10` / `gazo1`), subsequently overgrown by forest ($\text{CHM} > 8\text{ m}$) today.
- **Class C (Known Reference Anchor):** Overlaps documented historic *yamajiro* features (`高天神城跡`, `高天神山`, `高天神社`, etc.), used for recall calibration.

---

## §4 Verification Protocol & Separation of Powers

Verification follows strict three-party separation of powers (`palimpsest/` vs. `tests/oracles/` & `verify_palimpsest.py` vs. `viewer/`):

1. **Tier 1 — Analytical & Firewall Oracles:**
   - Closed-form accuracy ($< 1\%$ error) of $\Phi_L$, $\Psi_L$, and $\text{SVF}$ on analytical paraboloid, V-trench, and cylindrical pit surfaces.
   - Tarboton $D_\infty$ flow azimuth on arbitrary tilted planes within $< 0.5^\circ$ of $-\nabla z / |\nabla z|$.
   - Provenance firewall: $20\text{ m}$ canopy-dropout blackout patch ($\rho_{\text{gnd}} = 0$ producing TIN facets) must yield `0` false detections.
   - Rejector firewall: synthetic $3.5\text{ m}$ contour-following forestry switchbacks and modern OSM-mapped transmission tower pad must achieve $\ge 95\%$ rejection.
2. **Tier 2 — Roering et al. (1999) Nonlinear Soil-Creep Benchmark:**
   - 45 synthetic ruins (15 terraces, 15 mounds/kiln pits, 15 *horikiri*) weathered under nonlinear slope-dependent creep:
     $$\frac{\partial z}{\partial t} = -\nabla \cdot \mathbf{q}_s, \qquad \mathbf{q}_s = \frac{-K \nabla z}{1 - (|\nabla z| / S_c)^2}, \qquad S_c \approx 1.25$$
     for ages $t \in \{100, 300, 800\}\text{ yr}$, plus 20 natural slump/gully decoys, injected directly into real `Takatenjin` raw LiDAR ground returns.
   - Evaluated against empirical Benjamini–Hochberg FDR $q \le 0.05$, logging Precision, Recall by morphology class and weathering age, and Recall vs. $\rho_{\text{gnd}}$.
3. **Tier 3 — Real-Basin Adversarial Audit & Resource Guardrails:**
   - Independent audit of surviving real-basin candidates against OSM vectors, historical GSI aerials, and raw ground-point counts; host peak RSS strictly $< 4\text{ GB}$; `ORACLE.sha256` integrity verification.

---

## §5 Analytical accuracy and firewall

The three terrain surfaces were tested at 10, 25 and 50 m. The table gives the largest relative error across those radii.

| Surface | Positive openness | Negative openness | Sky-view factor |
|---|---:|---:|---:|
| Paraboloid | 0.0072% | 0.5645% | 0.0081% |
| V-trench | 0.0059% | 0.3166% | 0.0000% |
| Cylindrical pit | 0.4288% | 0.0000% | 0.6995% |

Across 7 tilted planes, the maximum D∞ flow-direction error was 0.00421°. The 22 m canopy blackout had 0 overlapping survivors. Switchbacks retained 0.0% of their footprint. Tower pads retained 0 of 4. [Locked report](data/output/verify_report.json)

For raw returns, CSF first removes a broad terrain trend derived from the local lower envelope on a world-aligned grid. The fine cloth classifies original measured returns in that local height frame. The coarse surface contributes no observations to ground density. The same time step applies at all crop sizes.

## §6 Soil-creep calibration

Scale-space peaks seed local regressions. Each fit compares a smooth hillslope with a bounded change in tread grade, a compact central mound or rimmed pit, or a finite transverse cut. The response is smoothed terrain elevation at density-supported cells. Every fitted cell and the candidate centre must have local ground density of at least 0.5 pts/m². Density is a neighborhood estimate, so individual supported DTM cells can still contain interpolated elevations. The local search over widths and supported centres carries a multiplicity penalty. The BH family counts every density-supported search centre in each scale and response channel. Unselected tests enter with p = 1. Candidate banks and the eight sectors surrounding the footprint also undergo a native-grid support check. For a transverse cut, the measured banks must support a crest and the fitted background fall line must run predominantly across its floor when bank grades resolve an aspect. The p-values use an approximate spatial effective sample size.

The detector recovered **13 of 45** injected sites and missed 32. It hit 0 of 20 decoys and produced 0 novel background detections. Precision was **100.00%**, recall **28.89%** and empirical FDR **0.00%**. The largest survivor BH-adjusted q was 0.014432.

| Group | Recovered | Recall |
|---|---:|---:|
| terrace | 4/15 | 26.7% |
| mound / pit | 2/15 | 13.3% |
| horikiri | 7/15 | 46.7% |
| Age, 100 years | 6/15 | 40.0% |
| Age, 300 years | 4/15 | 26.7% |
| Age, 800 years | 3/15 | 20.0% |
| Ground density, [0.5, 1.0) pts/m² | 0/11 | 0.0% |
| Ground density, [1.0, 2.5) pts/m² | 4/11 | 36.4% |
| Ground density, [2.5, 5.0) pts/m² | 4/12 | 33.3% |
| Ground density, >= 5.0 pts/m² | 5/11 | 45.5% |

The locked oracle credits the nearest injected site within 14 m regardless of the predicted morphology. The morphology rows group sites by injected type. Pre-existing baseline hits away from the injected sites are excluded from empirical FDR. The same fixed benchmark informed calibration, so this precision cannot be transferred to unlabelled basin sites. [Locked report](data/output/verify_report.json)

## §7 Real-basin audit and attrition

| Stage | Count |
|---|---:|
| Scale-space peaks | 176,299 |
| Peaks with ground support | 161,914 |
| Distinct shape candidates | 1,734 |
| Passing BH | 315 |
| After geomorphic checks | 257 |
| After infrastructure and canopy checks | 106 |
| Independent raw-elevation confirmation | 104 |
| Exported survivors | 104 |

The audit verified 6 oracle hashes, 498 cached files, 116 packs and 312 aerial textures. Independent raw-return counts passed for 104 survivors. The lowest accepted audit density was 0.580 pts/m² using the stronger of the LAS class-2 and independent CSF counts. The auditor found 0 modern-infrastructure violations in Class A/B. All 104 GPX waypoints matched, with maximum coordinate discrepancy 0.007 m.

The streaming export ran in one process. Its kernel peak RSS was 2.011 GiB (2.160 GB). Full verification peaked at 1.648 GiB (1.770 GB). [Basin export](data/output/candidates.json) · [Locked report](data/output/verify_report.json)

Across all 86 Class A centroids, the nearest cached OSM track was 15.33 m away. Minimum recorded footprint CHM was 5.6 m. The lowest independent 8 m circular mean CHM from the binary packs was 5.03 m.

## §8 Dead ends and rejected candidates

The November 23 export assigned IDs by rank. The following IDs refer to that export only.

| Earlier observation | What went wrong | Correction |
|---|---|---|
| Single empty 0.5 m cells under canopy | Counting an empty pixel as zero local ground density fragmented narrow treads. Smoothing the support mask a second time could also admit cells below the actual density cutoff. | Estimate density from classified returns over a neighborhood. Use the supplied density grid directly for every fitted observation, candidate centre and exported footprint. |
| Eastern field, former PLMP-0001 (34.6997136, 138.0314762) | The previous Class A record itself reported CHM of 1.4 m. The fallback accepted an unmapped open field. | Require measured canopy at the footprint and its surroundings. Historical brightness alone cannot establish canopy cover today. |
| Southern track, former PLMP-0020 (34.6875393, 138.0281513) | The exported centre lay 3.969 m from OSM way 689670376, tagged `highway=track`. Its record reported CHM of 0.1 m. | Apply the 15 m infrastructure buffer before assigning a historical class. A nearby historical anchor cannot excuse a track match. |
| Contour-following forestry benches | A bend or break in a narrow road can resemble an isolated level platform. | Check the width and connected extent of the surrounding tread, and check mapped tracks and paths. |
| High relief on natural hillslopes | The old score rewarded vertical elevation range across a sloping collar. An open channel or displaced slump lobe could produce a high score. | Compare the local relief with a fitted hillslope and test the shape on ground-supported sectors. |

In the real-basin export, the detector revisits raw returns in a 30 m window for every provisional survivor. It counts survey-classified ground within the equal-area feature disk, with a minimum radius of 4 m. A confirming return must agree with the DTM elevation to within 0.60 m. Where survey labels give insufficient density, a local cloth fitted in the original elevation frame provides a second estimate. A candidate with neither estimate at or above 0.5 pts/m² is recorded as a ground-density rejection.

The final ledger records 1419 fdr rejected, 132 osm modern, 40 forestry switchback, 19 modern open clearing, 18 natural thalweg, 2 low rho gnd. Earlier stages discard unsupported peaks before candidate IDs are assigned. [Candidate ledger](data/output/candidates.json)

## §9 Field prospection dossier

The audited export contains **86 Class A**, **18 Class B**, **0 Class C**. Class A indicates canopy cover and no modern or historical clearing match in the cached layers. Class B records a historical clearing signal. Class C requires a mapped historic anchor. Field inspection is needed to establish origin and age.

Aerial review of the eight leading automated Class A centres found current canopy at their marked positions. PLMP-0003 lies in a 1970s terraced landscape. PLMP-0006 and PLMP-0007 lie near the margin of a worked clearing. All three carry a field hold and are excluded from the shortlist. The catalog retains the automated classes to keep the photointerpretation auditable. [Aerial review ledger](data/output/imagery_review.json) · [Reviewed aerials](data/output/imagery_review.html)

The following field leads passed the aerial review and are ordered by exported confidence. Wall height is the fitted tread-edge offset, mound amplitude or trench depth. Scarp slope is the upper collar slope. Density is the mean over the ground-supported footprint.

| Candidate | Type and class | Latitude, longitude (WGS84) | Wall (m) | Scarp | Ground pts/m² | Maps |
|---|---|---|---:|---:|---:|---|
| PLMP-0001 | horikiri, Class A | 34.7008358, 138.0260608 | 9.94 | 61.2° | 2.71 | [Google Maps](https://www.google.com/maps/search/?api=1&query=34.7008358,138.0260608) · [GSI Maps](https://maps.gsi.go.jp/#17/34.7008358/138.0260608/) |
| PLMP-0002 | horikiri, Class A | 34.6931737, 138.0239106 | 3.48 | 47.6° | 2.80 | [Google Maps](https://www.google.com/maps/search/?api=1&query=34.6931737,138.0239106) · [GSI Maps](https://maps.gsi.go.jp/#17/34.6931737/138.0239106/) |
| PLMP-0004 | horikiri, Class A | 34.6973831, 138.0319092 | 2.92 | 54.3° | 4.25 | [Google Maps](https://www.google.com/maps/search/?api=1&query=34.6973831,138.0319092) · [GSI Maps](https://maps.gsi.go.jp/#17/34.6973831/138.0319092/) |
| PLMP-0005 | horikiri, Class A | 34.6956120, 138.0215390 | 3.70 | 61.8° | 4.91 | [Google Maps](https://www.google.com/maps/search/?api=1&query=34.695612,138.021539) · [GSI Maps](https://maps.gsi.go.jp/#17/34.695612/138.021539/) |
| PLMP-0008 | horikiri, Class A | 34.7034504, 138.0237863 | 7.06 | 61.5° | 2.38 | [Google Maps](https://www.google.com/maps/search/?api=1&query=34.7034504,138.0237863) · [GSI Maps](https://maps.gsi.go.jp/#17/34.7034504/138.0237863/) |

The GPX contains every survivor. [Field waypoints](data/output/palimpsest_waypoints.gpx) · [Complete candidate ledger](data/output/candidates.json) · [Viewer evidence](data/output/screenshots/)

The rebuilt WebGPU bench displayed PLMP-0001 and the rejected switchback PLMP-0107 in headless Chrome with Metal requested. The five field views and the additional coverage view completed with zero console or page errors. The caliper line crosses a zero-density stretch visible in its profile. Treat the relief across that stretch as interpolated. The candidate’s support summary refers to its own centre and 16 m review square. [Screenshots](data/output/screenshots/) · [Viewer verification](data/output/viewer_verification.json)

### Ground support and blank terrain

The coverage map answers two separate field questions. Is there enough ground evidence to search here? How often did the detector recover known targets at comparable density? A blank in adequately sampled terrain records a search with no surviving detection. Even the densest calibrated band missed known features. In the sparsest eligible band, a blank carries little evidence about the presence of an earthwork. A blackout is excluded terrain. High density can occur on open land or mapped infrastructure, where other gates also suppress waypoints. The map describes ground observation and the final catalog, so interpretation must also consider those exclusions.

The production pipeline counts only CSF-classified raw returns per 0.5 m cell, divides by the cell area, and averages across a 7 × 7 neighborhood. TIN interpolation fills elevation gaps. It contributes no returns to density. The native density enters the detector firewall and is exported as plane 2 (zero-based) of every PLMP pack. Each review square retains all cells, including blackout cells. Its mean and the fraction below the firewall complement the candidate record’s mean over the supported feature footprint.

On the map, native density below 0.5 pts/m² takes precedence. The other colors show the 16 m square mean around each cell, clipped to the study boundary. A context below 0.5 with an eligible centre lies outside the calibrated bands. The locked calibration also stratifies by a 16 m mean, but smooths raw counts with a Gaussian of one metre standard deviation. The held-out trial uses the production box average. The field export and held-out trial apply OSM, aerial and independent elevation checks that the locked injection benchmark does not supply. These differences and the terrain mix limit transfer of individual recovery rates.

| Ground pts/m² | Calibration recovered | Recall | Exact 95% binomial interval |
|---|---:|---:|---:|
| [0.5, 1.0) | 0/11 | 0.0% | 0.0%–28.5% |
| [1.0, 2.5) | 4/11 | 36.4% | 10.9%–69.2% |
| [2.5, 5.0) | 4/12 | 33.3% | 9.9%–65.1% |
| >= 5.0 | 5/11 | 45.5% | 16.7%–76.6% |

These intervals illustrate sampling uncertainty under an independent, common-probability binomial model. Sites share four landscapes, and the same 45 injections informed calibration. In particular, 0/11 allows a two-sided 95% upper limit of about 28.5% under that model. These counts cannot establish a sharp density threshold for archaeological absence. [Locked calibration](data/output/verify_tier2.json)

| Coverage class | Area (km²) | Share of mapped terrain |
|---|---:|---:|
| Blackout | 1.1598 | 27.6% |
| Below calibrated context | 0.0512 | 1.2% |
| 0.5–<1 | 0.1715 | 4.1% |
| 1–<2.5 | 0.8210 | 19.5% |
| 2.5–<5 | 0.8558 | 20.4% |
| ≥5 | 1.1407 | 27.2% |

The support catalog covers 1,734 candidate records, including rejected records without a 3D pack. The WebGPU coverage layer reads the same categorical raster as the basin map, using nearest-cell lookup. It keeps blackout boundaries visible even beside high-density cells. [Basin map](data/output/coverage_map.html) · [GIS coverage](data/output/ground_coverage.tif) · [Two-scale ground density](data/output/ground_density.tif) · [Per-candidate support](data/output/field_support.json)

The exported browser codes agree cell-for-cell with the georeferenced raster across 16,800,000 native cells. All 116 pack density planes match the corresponding grid cutouts exactly, and the unmasked band counts were independently recomputed for all 1,734 candidates.

On the basin map, windows L and H are both under present canopy and lack an exported waypoint within 28 m. L averages 0.54 pts/m² at (-43375.75, -145403.75) in EPSG:6676. Its blank has little demonstrated sensitivity. H averages 7.28 pts/m² at (-43423.75, -145403.75). Record an adequately observed window with no surviving detection there. The densest calibration band still missed 6 of 11 injected sites.

### Blinded raw-return challenge

Tile 08OC8819 was held out of the four-tile calibration. Synthetic terraces, rimmed pits and transverse cuts were introduced into its near-surface raw elevations alongside curved, unmapped forestry-track benches. Canopy returns stayed in place. The randomized layout and modified input were hash-committed before prediction. Separate prediction runs received the original or challenge tile and the cached map context, with the detector, provenance filters and BH threshold fixed. Repeatable ground elevations from the survey or local cloth were required for field waypoints in both runs.

| Ground pts/m² | Features found | Recall | Forestry tracks hit | FP alerts | Track / duplicate / novel alerts | Pre-existing alerts |
|---|---:|---:|---:|---:|---:|---:|
| < 0.5 | 0/0 | untested | 0/0 | 0 | 0 / 0 / 0 | 0 |
| [0.5, 1.0) | 0/3 | 0.0% | 0/1 | 0 | 0 / 0 / 0 | 0 |
| [1.0, 2.5) | 1/3 | 33.3% | 0/2 | 1 | 0 / 0 / 1 | 2 |
| [2.5, 5.0) | 1/3 | 33.3% | 0/2 | 1 | 0 / 0 / 1 | 1 |
| >= 5.0 | 1/3 | 33.3% | 0/2 | 0 | 0 / 0 / 0 | 0 |

The frozen method recovered 3/12 held-out features (25.0%), hit 0/7 tracks, and produced 2 counted false alerts. Under the specified scoring the false-discovery fraction was 2/5 (40.0%). The calibration FDR therefore cannot serve as a field error bound. A site allocation shortfall reflects insufficient eligible unused plots. The design did not replace them after prediction.


Each target receives at most one positional match within 14 m, independent of the predicted shape label. A track alert falls within its physical bench plus a 4 m buffer. The remaining new unmatched alerts count conservatively as false positives. Alerts matching unlabelled baseline relief are reported separately because their ground truth is unknown. Tiny denominators on a single held-out tile describe this run. A zero-hit row with no tracks provides no track-specific evidence. [Unsealed trial map](data/output/blind_trial/trial_map.html) · [Predictions and counts](data/output/blind_trial/results.json) · [Pre-prediction commitment](data/output/blind_trial/commitment.json)

**Field interpretation.** Challenge plot-05 at 34.696576, 138.015694 contained an injected terrace. The candidate map showed no survivor within 14 m. Its 16 m ground-density mean was 0.55 pts/m², a band with 0/11 calibration recoveries. A negative archaeological entry would have been wrong here. Record “no detection at this support” and retain the location for independent review if other evidence warrants it. The coordinates identify a simulated test feature. [Revealed plot](data/output/blind_trial/unsealed_truth.json)

### Where the pilot lost the pits

We replayed the original and altered raw returns for tile 08OC8819 and reproduced both sets of committed survivor coordinates, IDs and labels. The table follows the four injected pits and the one novel pit alert. Elevation change is challenge minus original. The raw column uses near-surface returns within 3 m of the plot centre. The terrain column uses the median change across cells with native density ≥0.5 pts/m² in both reconstructions. These medians describe different samples. [Per-fit ledger and radial measurements](data/output/paired_trial/pilot_diagnosis.json)

| Pilot location | Near-surface returns | Raw change, m | Terrain change, m | Supported core cells | Last stage reached within 14 m |
|---|---:|---:|---:|---:|---|
| Plot 13 | 16 | −1.44 | −1.23 | 49/109 | The fitted core had 49% coverage and only 2/8 sectors were half supported. The gate requires 60% core coverage and six such sectors. |
| Plot 14 | 38 | −1.29 | −1.10 | 77/109 | Both proposals spanned a 3.54 m support gap, above their scale-dependent limits of 3.13 m and 2.50 m. |
| Plot 15 | 118 | −1.04 | −1.03 | 109/109 | The search tried 75 centre/width fits. None passed the combined shape and fit criteria. |
| Plot 16 | 274 | −1.22 | −1.16 | 109/109 | A pit proposal reached multiple-testing correction, with p = 0.000645 and adjusted q = 1. |
| Pilot alert PLMP-0007 | 225 | 0.00 | 0.00 | 109/109 | A pit at the same coordinates had q = 0.0563 on the original tile and q = 0.0279 on the challenge tile. |

The reconstructed terrain preserved a central depression at every injected pit and a positive median change in the 7–9 m ring. Sparse observations still limited which sides of a fitted feature could be checked. Plot 15 demonstrates a separate failure with full core support. At the background alert, the unadjusted p-values were almost identical (5.44 × 10⁻⁷ and 5.41 × 10⁻⁷). A tile-wide change in the multiple-testing adjustment moved that proposal across the fixed cutoff. The trial correctly counts it as a novel *alert*. Its field origin is unknown.

### Paired evaluation on two additional tiles

Tiles 08OC7981 and 08OC8838 occupy separate parts of the cached basin. Neither was a locked calibration tile or the opened pilot. Both had previously contributed to the basin export. Each received a fresh, sealed layout and synthetic near-surface earthworks and track benches. We compared the production Gaussian core with one bounded core, fitting the rim separately in both arms. Both methods used identical original and altered returns, proposal scales, acceptance thresholds, multiple-testing correction and provenance checks. Prediction hashes for both arms and both tiles were recorded before either layout was scored. The prespecified adoption rule required more correctly classified pits, preservation of the other classes' correct recoveries, and no increase in track hits or novel-alert density. [Model change](palimpsest/experiments/compact_floor.patch) · [Joint prediction commitment](data/output/paired_trial/paired_prediction_commitment.json)

The two arms produced identical challenge alert locations, labels and outcomes. The table therefore applies to each arm. Eligible area here counts pre-injection cells with native density ≥0.5 pts/m², assigned by the 16 m context mean. This denominator includes open ground and tile margins. “Novel/km²” counts novel alert centres in that same area. A context mean below 0.5 can occur at a locally supported cell. Locally blacked-out cells are excluded from the area column.

| Context, pts/m² | Recovered / placed | Correct class | Track hits / placed | Counted FP | Pre-existing alerts | Eligible km² | Novel/km² |
|---|---:|---:|---:|---:|---:|---:|---:|
| <0.5 | untested | — | untested | 0 | 0 | 0.00255 | 0 |
| 0.5–<1 | 0/2 | 0/2 | untested | 0 | 0 | 0.01101 | 0 |
| 1–<2.5 | 0/6 | 0/6 | 0/4 | 1 | 0 | 0.05969 | 16.75 |
| 2.5–<5 | 0/6 | 0/6 | 0/4 | 0 | 0 | 0.05163 | 0 |
| ≥5 | 1/6 | 1/6 | 0/3 | 0 | 1 | 0.04131 | 0 |
| **Total** | **1/20** | **1/20** | **0/11** | **1** | **1** | **0.16619** | **6.02** |

On 08OC7981 both methods recovered one ridge cut among ten features and produced zero novel alerts. On 08OC8838 both missed all ten features and produced one novel ridge-cut alert. Across tiles, correct recoveries were 0/6 pits, 0/6 terraces and 1/8 ridge cuts. The lowest calibrated band contained only ridge cuts. The remaining class-by-band cells contained just two examples each. The single novel alert determines the entire measured alert rate. These samples support retaining the production model. They leave the frequency of false alerts and sensitivity on other terrain uncertain. [Tile 08OC7981 map](data/output/paired_trial/08OC7981/trial_map.html) · [Tile 08OC8838 map](data/output/paired_trial/08OC8838/trial_map.html) · [Per-tile, density and morphology results](data/output/paired_trial/comparison.json)

### Field checks for candidates and blank terrain

The walkover packet covers the five imagery-retained ridge-cut leads and two previously selected blank windows, 48 m apart. All seven await independent inspection. An observer receives the coded waypoints and sheet. The coordinator retains the key until the observer has recorded the terrain form, visibility and inspection extent. These purposively selected stations can test individual interpretations. They cannot estimate basin-wide prevalence or precision. [Observer instructions](data/output/paired_trial/walkover/observer.md) · [Field sheet](data/output/paired_trial/walkover/field_sheet.csv) · [Coded GPX](data/output/paired_trial/walkover/stations.gpx) · [Coordinator key](data/output/paired_trial/walkover/coordinator_key.csv)

At the sparse blank, a 16 m mean of 0.54 pts/m² puts the waypoint in a band with zero recoveries in all three exercises (0/11 calibration, 0/3 pilot, 0/2 on the new tiles). Its blank should remain unresolved during desk review. At the adjacent blank, 7.28 pts/m² supports the entry “adequately observed terrain, no surviving detection.” Five of six features in this dense band were missed on the new tiles, so a field reviewer still records what is visible at the station. [Basin coverage map](data/output/coverage_map.html)

After the paired experiment, the production detector passed all five locked verification gates. Verification peaked at 1.380 decimal GB. The recheck also passed all 27 unit tests and validated the 498 cached-input hashes. [Production verification](data/output/paired_trial/verify_production.json)
