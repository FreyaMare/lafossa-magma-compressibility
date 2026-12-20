# Data sources and provenance

Every default value in the notebook is traced below to a specific table or statement in a published source. Values were extracted from the source documents programmatically; recalculated analyses were checked to sum to 100.00 ± 0.02 wt%.

## 1. Melt compositions (cell 4)

Gioncada et al. (1998), *Bull. Volcanol.* 60, 286–306, **Table 1** — bulk-rock analyses of the same samples used for the melt-inclusion volatile data. All iron is reported as Fe₂O₃ in the source and converted to FeO(tot) = 0.8998 × Fe₂O₃(tot) for EVo.

| Oxide (wt%) | Rhyolite | Trachyte | Latite | Shoshonite |
|---|---|---|---|---|
| Sample | GS91-50c | Palizzi pumices, TR column* | GS91-17 | GS91-66 |
| Unit | 1888–90 eruption | Palizzi pumices | Pietre Cotte | Vulcanello I |
| SiO₂ | 73.54 | 61.60 | 57.45 | 53.79 |
| TiO₂ | 0.13 | 0.61 | 0.61 | 0.70 |
| Al₂O₃ | 13.10 | 17.51 | 16.83 | 15.08 |
| FeO(tot) | 2.21 | 4.30 | 6.60 | 8.16 |
| MnO | 0.07 | 0.10 | 0.14 | 0.16 |
| MgO | 0.34 | 1.25 | 2.58 | 4.70 |
| CaO | 1.02 | 2.25 | 5.17 | 7.67 |
| Na₂O | 4.35 | 4.42 | 3.81 | 3.55 |
| K₂O | 4.95 | 7.25 | 5.67 | 4.89 |
| P₂O₅ | 0.04 | 0.22 | 0.43 | 0.39 |
| EVo solubility class | rhyolite | phonolite | phonolite | basalt |

\* The trachyte column carries no printed sample number in the original table; the adjacent identifier GS93-71 belongs to the Palizzi *latite* (SiO₂ 57.36). This was established by reconstructing the word coordinates of the printed table. An alternative trachyte with a printed ID (GS91-42a, SiO₂ 65.43) is noted in the code.

## 2. Temperatures (cell 3)

| Magma | Value | Basis | Source |
|---|---|---|---|
| Rhyolite | 1000 °C | rhyolites ~1000 °C; 1000–1030 °C | Clocchiatti et al. (1994) |
| Trachyte | 1075 °C | latites and trachytes 1050–1100 °C | Clocchiatti et al. (1994) |
| Latite | 1080 °C | 1080 ± 10 °C; also used in degassing models | Gioncada et al. (1998); Paonita et al. (2013) |
| Shoshonite | 1100 °C | Vulcanello microthermometry | Fusillo et al. (2015) |

## 3. Volatile budgets (cell 3, Scenario A)

| Species | Value | Measured range and basis | Source |
|---|---|---|---|
| H₂O rhyolite / trachyte | 1.25 wt% | 1.0–1.5 wt% dissolved in the 1888–90 magmas | Clocchiatti et al. (1994); Paonita et al. (2013) |
| H₂O latite | 1.35 wt% | 0.8–1.9 wt% in latite melt inclusions | Gioncada et al. (1998) |
| H₂O shoshonite | 0.85 wt% | 0.36–1.32 wt% in 18 Vulcanello inclusions | Fusillo et al. (2015) |
| CO₂ evolved magmas | 0.005 wt% | below detection (≤ 50 ppm) in every inclusion | Gioncada et al. (1998); Fusillo et al. (2015) |
| CO₂ shoshonite | 0.022 wt% | 220 ppm needed for the basalt to exsolve a 25 mol% CO₂ vapour at 100 MPa | Paonita et al. (2013), App. A.1 |
| S rhyolite | 0.02 wt% | below detection in groundmass; conservative | Gioncada et al. (1998) |
| S trachyte / latite | 0.07 / 0.10 wt% | ~700 / ~1000 ppm | Gioncada et al. (1998) |
| S shoshonite | 0.03 wt% | 100–500 ppm in Vulcanello inclusions | Fusillo et al. (2015) |

These budgets were trapped at shallow level after degassing, which is why the deep reservoirs come out undersaturated. Pre-degassing budgets can be explored by raising the H₂O and CO₂ levers (Scenario B of the thesis).

## 4. Storage levels and scenario (cell 5)

| Level | Depth | Resident / injected | V₀ (m³) | V_e (m³) | Basis |
|---|---|---|---|---|---|
| 2021 source | 0.598 km b.s.l. | rhyolite / trachyte | 8.83×10⁶ | 10⁵, 5×10⁵, 10⁶ | Di Traglia et al. (2023), Table S1 |
| Shallow | 2 km | rhyolite / trachyte | 5×10⁸ | 10⁶, 5×10⁶, 10⁷ | fluid-inclusion barometry 30–60 MPa (Clocchiatti et al. 1994) |
| Intermediate | 5 km | trachyte / latite | 5×10⁹ | 10⁶, 5×10⁶, 10⁷ | density barrier (Peccerillo et al. 2006; Paonita et al. 2013) |
| Deep | 12 km | latite / shoshonite | 5×10¹⁰ | 10⁶, 5×10⁶, 10⁷ | granulite–metapelite boundary (Zanon et al. 2003) |

## 5. Mechanical parameters (cell 2)

| Parameter | Value | Source |
|---|---|---|
| Spheroid semi-axes | 595 ± 60 / 59 ± 40 m (A = 0.099) | Di Traglia et al. (2023), Table S1, ν = 0.35 |
| Dip / azimuth | 69 ± 2° / 137 ± 5° | same |
| Source volume | 8.83×10⁶ m³ | same |
| k, ΔV, ΔP (validation targets) | 11.6×10⁻⁸ m⁻³; 73,108 ± 6,900 m³; 8.48 MPa | same |
| μ shallow / deep | 1 / 10 GPa | Heap et al. (2020), as adopted by Di Traglia et al. (2023) |
| ν shallow / deep | 0.35 / 0.25 | same |
| β_liquid | (0.8–1.2)×10⁻¹⁰ Pa⁻¹ | Spera (2000); Rivalta & Segall (2008) |

## 6. Notes on three published values

1. The main text of Di Traglia et al. (2023) gives a total volume change of 7.31 ± 0.69 × 10⁵ m³; Supporting Information Table S1 gives 73,108 ± 6,900 m³ and the SI text "about 73,000 m³". The SI value is consistent with the published pressure–volume factor and the observed displacements and is used here.
2. The crack factor k listed for ν = 0.35 in Table S3 is ≈46% above the trend of its own column; treated as a probable misprint.
3. The spheroid factor k listed for ν = 0.25 in Table S1 is printed as 3.91×10⁻³ m⁻³, three orders of magnitude above its neighbours; read as 3.91×10⁻⁸ m⁻³ it matches the geometry to 0.2%.

None of these affects the conclusions of the source publication.

## 7. Mount St. Helens preset

Added in version 1.1.0 for the five-volcano comparison (`paper/`). Depths are below the mean elevation of the volcano
and its GPS network (about 1.3 km a.s.l.); pressures use ρ = 2700 kg m⁻³.

| Magma | Composition | T (°C) | H₂O (wt%) | CO₂ (wt%) | S (wt%) | fO₂ | Sources |
|---|---|---|---|---|---|---|---|
| MSH_EMISSIONS | 1980 melt inclusion MSH006 9A, anhydrous | 900 | 5.2 | 0.19 | 0.01 | NNO+1 | H₂O, CO₂ (melt-normalised, from the 2004–05 CO₂ emissions of Gerlach et al. 2008) and T: Mastin et al. (2008); fO₂: Pallister et al. (2008) |
| MSH_1980MI | same | 870 | 5.92 | 0.04 | 0.01 | NNO+0.8 | Blundy et al. (2008), Table 2 and text (May 18, 1980 plinian inclusions; 400 ppm CO₂ in a 6.1 wt% H₂O inclusion) |
| MSH_2004MI | 2004–06 inclusion SH304-4-2, anhydrous | 850 | 2.99 | 0.001 (assumed) | 0.005 | NNO+1 | Blundy et al. (2008), Table 2 (pH₂O 68.5 MPa); T and fO₂: Pallister et al. (2008) |

Melt compositions (Blundy et al. 2008, Table 2, as printed, normalised to 100 % without H₂O, Cl, F and SO₂):
MSH006 9A — SiO₂ 70.33, TiO₂ 0.35, Al₂O₃ 14.66, FeO 2.17, MnO 0.06 (not reported; value of SH304-4-2, because EVo
needs MnO > 0), MgO 0.76, CaO 2.42, Na₂O 6.14, K₂O 2.29, P₂O₅ 0.81; SH304-4-2 — SiO₂ 80.50, TiO₂ 0.05, Al₂O₃ 10.74,
FeO 0.76, MnO 0.06, MgO 0.07, CaO 0.16, Na₂O 4.87, K₂O 2.73, P₂O₅ 0.05. Melt compressibility 2.0 × 10⁻¹⁰ Pa⁻¹ and melt
density 2200 kg m⁻³: Mastin et al. (2008). The S contents are assumptions within the inclusion range (1980–86 SO₂
< 0.1 wt%, 2004–06 0.00–0.01 wt%).

| Reservoir | Model | Depth (km) | V₀ (m³) | Geometry | μ, ν | Sources |
|---|---|---|---|---|---|---|
| Deflation source (three magmas) | prolate spheroid | 7.14 | 1.7 × 10¹⁰ | b/a = 0.676, axis vertical (published plunge 82°) | 30 GPa, 0.25 | Lisowski et al. (2008), Table 10; V₀ = best-fit reservoir volume of Mastin et al. (2008) |
| Onset source (JRO1) | Mogi | 8 | 1.7 × 10¹⁰ | point | 30 GPa, 0.25 | Dzurisin et al. (2008) |
| Deep chamber | McTigue sphere | 14.5 | 4 × 10¹⁰ | radius 2.12 km from V₀ | 30 GPa, 0.25 | Anderson & Segall (2013): > 40 km³, centroid 11–18 km (their spheroid has aspect ratio ≥ 2 in a 20 GPa half-space); spherical shape assumed |

V_e: 2.7 × 10⁷ m³ (4 Nov 2004 – 5 Feb 2005), 7.3 × 10⁷ m³ (to mid-December 2005) and 9.3 × 10⁷ m³ (final dome,
Mastin et al. 2009; the U.S. Geological Survey gives 93 million m³ for July 2007 and about 92 million m³ erupted from
October 2004 to late January 2008). Geodetic volume losses for comparison: 2.1–3.5 × 10⁶ m³ and 1.6–2.7 × 10⁷ m³ for the first two
windows (Mastin et al. 2008); 16–24 × 10⁶ m³ from September 2004 to October 2006 (Lisowski et al. 2008).

## References

Clocchiatti et al. (1994) *Bull. Volcanol.* 56, 466–486 · Di Traglia et al. (2023) *GRL* 50, e2023GL104952 · Fusillo et al. (2015) *Bull. Volcanol.* 77, 76 · Gioncada et al. (1998) *Bull. Volcanol.* 60, 286–306 · Heap et al. (2020) *JVGR* 390, 106684 · Paonita et al. (2013) *GCA* 120, 158–178 · Peccerillo et al. (2006) *Geology* 34(1), 17–20 · Rivalta & Segall (2008) *GRL* 35, L04306 · Spera (2000) *Encyclopedia of Volcanoes*, 171–190 · Zanon et al. (2003) *J. Geophys. Res.* 108(B6), 2298. · Anderson & Segall (2013) *JGR Solid Earth* 118, 2017–2037 · Blundy, Cashman & Berlo (2008) *USGS Prof. Pap.* 1750, ch. 33 · Dzurisin et al. (2008) *USGS Prof. Pap.* 1750, ch. 14 · Gerlach, McGee & Doukas (2008) *USGS Prof. Pap.* 1750, ch. 26 · Lisowski et al. (2008) *USGS Prof. Pap.* 1750, ch. 15 · Mastin et al. (2008) *USGS Prof. Pap.* 1750, ch. 22 · Mastin et al. (2009) *GRL* 36, L20304 · Pallister et al. (2008) *USGS Prof. Pap.* 1750, ch. 30
