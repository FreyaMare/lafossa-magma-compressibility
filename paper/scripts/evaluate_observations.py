"""Evaluation of the chain against published observations (GMD article, Section 4, Tables 13 and 14, Figure 3).

    python paper/scripts/evaluate_observations.py [out_dir]

Observations: the ratio of erupted or intruded volume to geodetic volume loss at Etna, Kilauea and Mount St. Helens
(the last from msh_test.py), and the magma compressibility of Kilauea's Halema'uma'u reservoir in 2018. Every chamber
compressibility of the chain scales as 1/mu, so r_V(mu) = 1 + beta_m mu / (beta_c,ref mu_ref) and the modulus that
reproduces a ratio is mu = mu_ref beta_c,ref (r_obs - 1) / beta_m, exactly.

Model against model, written to separate tables: EVo's saturation pressures against published entrapment pressures
(which come from other solubility models), the half-space against the finite-element model of Astort et al. (2024) at
Campi Flegrei, and the magma volume that the chain derives from their volume change against their petrological
estimates.
"""
import copy
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

NU = 0.25
HMM_SUPPLY = "HMM · McTigue sphere [KIL_SUPPLY]"
SPHERE_CF = "Shallow source as a sphere (same magma and V0)"
KIL_ROWS = ["HMM · prolate spheroid", "HMM · McTigue sphere", HMM_SUPPLY, "South Caldera · sill",
            "South Caldera · McTigue sphere"]

# --------------------------------------------------------------------------------------------- observed volume ratios
OBSERVED = [
    dict(case="Etna, 2011-2012 lava fountains", volcano="Etna", lo=2.2 / 2.0, central=2.5 / 2.0, hi=3.0 / 2.0,
         basis="source volume change about 2e6 m3 per fountain (Bonaccorso et al. 2013a); erupted 2.2e6 and 3.0e6 m3 on "
               "15 Nov 2011 and 18 Mar 2012 (Bonaccorso et al. 2013b); 2.5e6 m3 per fountain, 0.5e6 of it attributed to "
               "magma compressibility (Bonaccorso et al. 2023)",
         rows=["Lava-fountain source · degassed", "Lava-fountain source · gas-rich"],
         mc=["Lava-fountain source · degassed", "Lava-fountain source · gas-rich"]),
    dict(case="Kilauea, 1997 east-rift dike", volcano="Kīlauea", lo=3.0, central=3.8, hi=4.6,
         basis="3.8 +/- 0.8 (Rivalta and Segall 2008): dike 23e6 m3 less 12.7e6 m3 drained from the Pu'u 'O'o pond, "
               "against 1.5e6 (summit) + 1.2e6 m3 (Makaopuhi) of deflation (Owen et al. 2000)",
         rows=KIL_ROWS, mc=KIL_ROWS),
    dict(case="Kilauea, 2007 Father's Day intrusion", volcano="Kīlauea", lo=16.6 / (1.82 + 3.65), central=np.nan,
         hi=(16.6 - 3.65) / 1.82,
         basis="dike 16.6e6 m3, geodetic deflation 1.82e6 m3 (summit and Pu'u 'O'o), at least 3.65e6 m3 of lava drained "
               "from Pu'u 'O'o (Montgomery-Brown et al. 2010). Their r_v = 3.03 counts the drained lava as source loss; "
               "taken off the dike, as in the 1997 balance, it gives at most 7.1",
         rows=KIL_ROWS, mc=KIL_ROWS),
    dict(case="Mount St. Helens, to October 2006", volcano="Mount St. Helens", lo=np.nan, central=np.nan, hi=np.nan,
         basis="window C of msh_test.py (Lisowski et al. 2008; Mastin et al. 2008)", rows=[],
         mc=["Deflation source · emissions budget, 40–50 vol% crystals",
             "Deflation source · 1980 inclusions, 40–50 vol% crystals",
             "Deflation source · degassed 2004 melt, 40–50 vol% crystals"]),
]


def _msh():
    from msh_test import observed_ratios
    c = observed_ratios().set_index("window").loc["C"]
    OBSERVED[3].update(lo=float(c.rV_obs_lo), central=float(c.rV_obs_central), hi=float(c.rV_obs_hi))


_msh()
# Magma compressibility of the Halema'uma'u reservoir from the 2018 collapses (Segall et al. 2020), Pa^-1
HMM_BETA_2018 = (2e-10, 15e-10)

# ------------------------------------------------------------------------- published entrapment pressures (MPa)
PSAT_CONSTRAINTS = [
    ("La Fossa", "RHYOLITE", 30.0, 60.0, "fluid-inclusion barometry of the shallow reservoir (Clocchiatti et al. 1994)"),
    ("Etna", "ETNA_PRIMITIVE", 200.0, 425.0, "primitive inclusions of 2002 (Spilliaert et al. 2006)"),
    ("Etna", "ETNA_PONDING", 170.0, 220.0, "ponding-cluster inclusions of 2002 (Spilliaert et al. 2006)"),
    ("Etna", "ETNA_DEGASSED", 25.0, 50.0, "evolved embayments of 2002 (Spilliaert et al. 2006)"),
    ("Campi Flegrei", "CF_TRACHYTE", 107.0, 211.0,
     "Agnano-Monte Spina inclusions (Arienzo et al. 2010; Petrelli et al. 2023)"),
    ("Campi Flegrei", "CF_TRACHYBASALT", 61.0, 212.0, "Minopoli 2 and Fondo Riccio inclusions (Petrelli et al. 2023)"),
    ("Kīlauea", "KIL_STORED", 2.0, 100.0, "2018 inclusions; bubble-free ones about 58 MPa (Lerner et al. 2021)"),
    ("Mount St. Helens", "MSH_2004MI", 68.5, 68.5, "pH2O of inclusion SH304-4-2 (Blundy et al. 2008, Table 2)"),
]

# ------------------------------------------------------------- Campi Flegrei 2007-2023, Astort et al. (2024), Table 1
CF_PERIODS = [("2007-2011", 5.9, 4.4e6), ("2011-2013", 5.5, 11.6e6), ("2013-2015", 5.1, 5.6e6),
              ("2015-2017", 3.9, 9.0e6), ("2017-2020", 3.9, 8.2e6), ("2020-2022", 3.9, 12.3e6),
              ("2022-2023", 3.9, 10.4e6)]                               # shallow source: depth (km), volume change (m3)
CF_DEEP = dict(depth_km=8.0, area_km2=100.0, dV=-4.81e6)
CF_MODEL_UPLIFT_M = 1.17                 # displacement of their finite-element model at RITE, 2007-2023
CF_DV = 61.6e6                           # cumulative volume change of the shallow source (m3)
CF_PETROLOGY = {"magma and gas entering the shallow source (their scenario E)": (0.06e9, 0.06e9),
                "magma rising from 8 km to release the water (their scenario D)": (0.17e9, 0.22e9)}


def mogi_uz0(dV, d_m, r_m=0.0, nu=NU):
    return (1 - nu) * dV * d_m / (np.pi * (d_m ** 2 + r_m ** 2) ** 1.5)


def with_variants(nb, base):
    """The ready-made reservoirs plus two variants: Kilauea's HMM sphere with the supply magma, and the Campi Flegrei
    shallow source as a sphere with the same magma state and stored volume."""
    import fivevolc as fv
    base = base.copy()
    MAG, ROWS, _ = fv.volcano_inputs(nb, "Kīlauea")
    row = dict(next(r for r in ROWS if r["name"] == "HMM · McTigue sphere"), resident="KIL_SUPPLY")
    e = fv.evaluate(nb.ns, row, copy.deepcopy(MAG["KIL_SUPPLY"]))
    h = base[base.name == "HMM · McTigue sphere"].iloc[0].copy()
    h["name"], h["chamber"], h["phi"], h["P_sat_MPa"] = HMM_SUPPLY, "KIL_SUPPLY", e["phi"], e["P_sat_MPa"]
    h["beta_m"], h["beta_m_equilibrium"], h["beta_c"], h["rV"] = e["beta_m"], e["beta_eq"], e["beta_c"], e["rV"]
    s = base[base.name == "2018–23 shallow source · sill"].iloc[0].copy()
    s["name"], s["shape"] = SPHERE_CF, "sphere"
    s["beta_c"] = 3.0 / (4.0 * s["mu_Pa"])
    s["rV"] = 1.0 + s["beta_m"] / s["beta_c"]
    return pd.concat([base, h.to_frame().T, s.to_frame().T], ignore_index=True)


def volume_ratio_table(base):
    rows = []
    for ob in OBSERVED:
        for name in ob["rows"]:
            r = base[(base.volcano == ob["volcano"]) & (base.name == name)].iloc[0]
            gas = float(r.phi) > 0
            for mode, bm in (("frozen" if gas else "bubble-free", float(r.beta_m)),
                             ("equilibrium", float(r.beta_m_equilibrium) if gas else np.nan)):
                if not np.isfinite(bm):
                    continue
                mu_ref, bc_ref = float(r.mu_Pa), float(r.beta_c)
                mu = {k: mu_ref * bc_ref * (ob[k] - 1.0) / bm / 1e9 for k in ("lo", "hi")}
                rows.append(dict(case=ob["case"], volcano=ob["volcano"], configuration=name, shape=r["shape"],
                                 depth_km=float(r.depth_km), magma=r.chamber, P_MPa=float(r.P_MPa), phi=float(r.phi),
                                 mode=mode, beta_m=bm, beta_c=bc_ref, mu_input_GPa=mu_ref / 1e9, rV=1.0 + bm / bc_ref,
                                 rV_obs_lo=ob["lo"], rV_obs_central=ob["central"], rV_obs_hi=ob["hi"],
                                 mu_lo_GPa=mu["lo"], mu_hi_GPa=mu["hi"], basis=ob["basis"]))
    return pd.DataFrame(rows)


def hmm_compressibility(base):
    b = base[(base.volcano == "Kīlauea") & base.name.isin(["HMM · McTigue sphere", HMM_SUPPLY])]
    out = b[["name", "chamber", "P_MPa", "phi", "beta_m", "beta_m_equilibrium", "beta_c", "rV"]].copy()
    out["beta_m_2018_lo"], out["beta_m_2018_hi"] = HMM_BETA_2018
    out["within_2018_range"] = (out.beta_m.astype(float) >= HMM_BETA_2018[0]) & (out.beta_m.astype(float) <= HMM_BETA_2018[1])
    return out


def psat_table(base, paths_summary):
    rows = []
    for volc, magma, lo, hi, src in PSAT_CONSTRAINTS:
        m = base[(base.volcano == volc) & (base.chamber == magma)]
        psat = float(m.P_sat_MPa.iloc[0]) if len(m) else float(
            paths_summary.loc[paths_summary.magma == magma, "P_sat_MPa"].iloc[0])
        rows.append(dict(volcano=volc, magma=magma, P_sat_EVo_MPa=psat, published_lo_MPa=lo, published_hi_MPa=hi,
                         within_range=bool(lo <= psat <= hi), ratio_to_nearest_bound=psat / min(max(psat, lo), hi),
                         source=src))
    return pd.DataFrame(rows)


def cf_closure(nb_ns):
    """The volume changes of the finite-element model put into the half-space sources of the chain."""
    rows, total = [], 0.0
    for period, d_km, dV in CF_PERIODS:
        uz = mogi_uz0(dV, d_km * 1e3)
        total += uz
        rows.append(dict(item=f"shallow source {period}", depth_km=d_km, dV_m3=dV, uz0_m=uz))
    a = np.sqrt(CF_DEEP["area_km2"] / np.pi) * 1e3                    # crack with the area of the deep tabular source
    s, _ = nb_ns["penny_source"](a, CF_DEEP["depth_km"] * 1e3, 10e9, NU)
    w = s.calc_displ(np.array([0.0]), np.array([0.0]), np.array([0.0]))[2][0]
    uz_deep = float(w * CF_DEEP["dV"] / s.dV)
    total += uz_deep
    rows.append(dict(item="deep tabular source 2007-2023", depth_km=CF_DEEP["depth_km"], dV_m3=CF_DEEP["dV"],
                     uz0_m=uz_deep))
    rows.append(dict(item="total, homogeneous half-space", depth_km=np.nan, dV_m3=np.nan, uz0_m=total))
    rows.append(dict(item="finite-element model at RITE (Astort et al. 2024)", depth_km=np.nan, dV_m3=np.nan,
                     uz0_m=CF_MODEL_UPLIFT_M))
    s2, _ = nb_ns["penny_source"](2.0e3, 3.9e3, 10e9, NU)
    w2 = s2.calc_displ(np.array([0.0]), np.array([0.0]), np.array([0.0]))[2][0] / s2.dV
    rows.append(dict(item="dV for 117 cm, Mogi at 3.9 km", depth_km=3.9,
                     dV_m3=CF_MODEL_UPLIFT_M / mogi_uz0(1.0, 3.9e3), uz0_m=np.nan))
    rows.append(dict(item="dV for 117 cm, crack a = 2 km at 3.9 km", depth_km=3.9, dV_m3=float(CF_MODEL_UPLIFT_M / w2),
                     uz0_m=np.nan))
    rows.append(dict(item="dV of the shallow source, Astort et al. (2024)", depth_km=np.nan,
                     dV_m3=sum(p[2] for p in CF_PERIODS), uz0_m=np.nan))
    return pd.DataFrame(rows)


def cf_magma_volume(base):
    """Magma volume V_e = r_V dV_c if the whole volume change of the shallow source were magma entering it."""
    rows = []
    for name in ("2018–23 shallow source · sill", SPHERE_CF):
        r = base[base.name == name].iloc[0]
        for mode, bm in (("frozen", r.beta_m), ("equilibrium", r.beta_m_equilibrium)):
            rV = 1.0 + float(bm) / float(r.beta_c)
            rows.append(dict(item=f"{name}, {mode}", rV=rV, magma_volume_lo_m3=rV * CF_DV, magma_volume_hi_m3=rV * CF_DV))
    for k, (lo, hi) in CF_PETROLOGY.items():
        rows.append(dict(item=k, rV=np.nan, magma_volume_lo_m3=lo, magma_volume_hi_m3=hi))
    return pd.DataFrame(rows)


def main(out="paper_results"):
    import fivevolc as fv
    os.makedirs(out, exist_ok=True)
    res = os.path.join(os.path.dirname(HERE), "results")
    base = pd.read_csv(os.path.join(res, "gmd", "base_results.csv"))
    nb = fv.notebook()
    base = with_variants(nb, base)
    T = {"evaluation_volume_ratios": volume_ratio_table(base), "evaluation_hmm_compressibility": hmm_compressibility(base),
         "evaluation_psat": psat_table(base, pd.read_csv(os.path.join(res, "degassing_paths_summary.csv"))),
         "evaluation_cf_magma_volume": cf_magma_volume(base)}
    fv.volcano_inputs(nb, "Campi Flegrei")                            # runs the engine cell, which defines the crack
    T["evaluation_cf_closure"] = cf_closure(nb.ns)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    for k, d in T.items():
        d.to_csv(os.path.join(out, k + ".csv"), index=False)
        print(k); print(d.drop(columns=[c for c in ("basis", "source") if c in d]).to_string(float_format=lambda v: f"{v:.4g}"))
    return T


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
