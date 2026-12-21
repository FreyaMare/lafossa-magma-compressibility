"""Validation of the chain against published observations (paper Section 4).

Three kinds of test, all from the results of the ready-made volcanoes (base_results_all_reservoirs.csv,
written by fivevolc.py) and published numbers typed below with their sources:

1. Saturation pressure: EVo's P_sat of each magma against the entrapment pressures of the melt or fluid
   inclusions its volatile budget comes from.
2. Volume ratio: the ratio of erupted (or intruded) to geodetic volume observed at Etna, Kilauea, Campi
   Flegrei and Mount St. Helens against the r_V the chain predicts for the corresponding reservoir, and the
   shear modulus that makes the two agree. Every chamber compressibility of the chain scales as 1/mu (sphere,
   spheroid and crack alike), so r_V(mu) = 1 + beta_m * mu / (beta_c,ref * mu_ref) and the consistent modulus
   is mu = mu_ref * beta_c,ref * (r_obs - 1) / beta_m, exactly.
3. Closure at Campi Flegrei: the uplift the chain's point source predicts for the volume changes of the
   2007-2023 source model of Astort et al. (2024), against the observed 117 cm at RITE.

    python paper/scripts/validate_observations.py [results_folder]
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

NU = 0.25

# ------------------------------------------------------------------------------------------ published values
# Ratios of erupted or intruded volume to geodetic volume loss (or, at Campi Flegrei, of magma volume to
# geodetic volume gain). lo / central / hi.
OBSERVED = [
    dict(case="Etna, 2011-2012 lava fountains", volcano="Etna",
         lo=2.2e6 / 2.0e6, central=2.5e6 / 2.0e6, hi=3.0e6 / 2.0e6,
         basis="source volume change ~2e6 m3 per fountain (Bonaccorso et al. 2013, GRL); erupted 2.2e6 and 3.0e6 m3 "
               "on 15 Nov 2011 and 18 Mar 2012 (Bonaccorso et al. 2013, Bull. Volcanol.); 2.5e6 m3 per fountain, "
               "0.5e6 of it attributed to magma compressibility (Bonaccorso et al. 2023)",
         rows=["Lava-fountain source · degassed", "Lava-fountain source · gas-rich"]),
    dict(case="Kilauea, 1997 east-rift dike", volcano="Kīlauea",
         lo=3.0, central=3.8, hi=4.6,
         basis="3.8 +/- 0.8 (Rivalta and Segall 2008): dike 23e6 m3 less 12.7e6 m3 from the Pu'u 'O'o pond collapse, "
               "against 1.5e6 (summit) + 1.2e6 m3 (Makaopuhi) of deflation (Owen et al. 2000)",
         rows=["HMM · prolate spheroid", "HMM · McTigue sphere", "South Caldera · sill",
               "South Caldera · McTigue sphere"]),
    dict(case="Kilauea, 2007 Father's Day intrusion", volcano="Kīlauea",
         lo=3.03, central=3.03, hi=3.03,
         basis="dike 16.6e6 m3 against 1.82e6 (summit) + 3.65e6 m3 (Pu'u 'O'o) of reservoir loss, r_v = 3.03 "
               "(Montgomery-Brown et al. 2010)",
         rows=["HMM · prolate spheroid", "HMM · McTigue sphere", "South Caldera · sill",
               "South Caldera · McTigue sphere"]),
    dict(case="Campi Flegrei, 2007-2023 unrest", volcano="Campi Flegrei",
         lo=0.17e9 / 61.6e6, central=0.195e9 / 61.6e6, hi=0.22e9 / 61.6e6,
         basis="0.17-0.22 km3 of magma rising from >= 8 km (petrological scenario D) against 61.6e6 m3 of inflation "
               "of the 3.9-km source (Astort et al. 2024)",
         rows=["2018–23 shallow source · sill", "SPHERE at 3.9 km (same magma and V0)"]),
]

# Entrapment pressures of the inclusions behind each volatile budget (MPa), for the P_sat check.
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

# Astort et al. (2024), Table 1: shallow-source depth (km) and volume change (m3) per period; deep crack.
CF_PERIODS = [("2007-2011", 5.9, 4.4e6), ("2011-2013", 5.5, 11.6e6), ("2013-2015", 5.1, 5.6e6),
              ("2015-2017", 3.9, 9.0e6), ("2017-2020", 3.9, 8.2e6), ("2020-2022", 3.9, 12.3e6),
              ("2022-2023", 3.9, 10.4e6)]
CF_DEEP = dict(depth_km=8.0, area_km2=100.0, dV=-4.81e6)
CF_OBSERVED_UPLIFT_M = 1.17          # RITE, 2007-2023 (Astort et al. 2024)


def mogi_uz0(dV, d_m, r_m=0.0, nu=NU):
    return (1 - nu) * dV * d_m / (np.pi * (d_m ** 2 + r_m ** 2) ** 1.5)


def sphere_row(base):
    """The Campi Flegrei shallow source as an equant body: same magma state and V0, beta_c of a sphere."""
    sill = base[base.name == "2018–23 shallow source · sill"].iloc[0].copy()
    sill["name"] = "SPHERE at 3.9 km (same magma and V0)"
    sill["shape"] = "sphere"
    sill["beta_c"] = 3.0 / (4.0 * sill["mu_Pa"])
    sill["rV"] = 1.0 + sill["beta_m"] / sill["beta_c"]
    return sill


def volume_ratio_table(base):
    base = pd.concat([base, sphere_row(base).to_frame().T], ignore_index=True)
    rows = []
    for ob in OBSERVED:
        for name in ob["rows"]:
            r = base[(base.volcano == ob["volcano"]) & (base.name == name)].iloc[0]
            for mode, bm in (("frozen", float(r.beta_m)), ("equilibrium", float(r.beta_m_evo_effective))):
                if not np.isfinite(bm):      # undersaturated: the two modes coincide
                    if mode == "equilibrium":
                        continue
                mu_ref, bc_ref = float(r.mu_Pa), float(r.beta_c)
                pred = 1.0 + bm / bc_ref
                mu = {k: mu_ref * bc_ref * (ob[k] - 1.0) / bm / 1e9 for k in ("lo", "central", "hi")}
                rows.append(dict(case=ob["case"], volcano=ob["volcano"], configuration=name, shape=r["shape"],
                                 depth_km=float(r.depth_km), magma=r.chamber, P_MPa=float(r.P_MPa),
                                 phi=float(r.phi), mode=mode if float(r.phi) > 0 else "bubble-free",
                                 mu_preset_GPa=mu_ref / 1e9, rV_preset=pred,
                                 rV_obs_lo=ob["lo"], rV_obs_central=ob["central"], rV_obs_hi=ob["hi"],
                                 mu_consistent_lo_GPa=mu["lo"], mu_consistent_central_GPa=mu["central"],
                                 mu_consistent_hi_GPa=mu["hi"], basis=ob["basis"]))
    return pd.DataFrame(rows)


def psat_table(base, paths_summary):
    rows = []
    for volc, magma, lo, hi, src in PSAT_CONSTRAINTS:
        m = base[(base.volcano == volc) & (base.chamber == magma)]
        psat = float(m.P_sat_MPa.iloc[0]) if len(m) else float(
            paths_summary.loc[paths_summary.magma == magma, "P_sat_MPa"].iloc[0])
        inside = lo <= psat <= hi if hi > lo else abs(psat / lo - 1) <= 0.05
        rows.append(dict(volcano=volc, magma=magma, P_sat_EVo_MPa=psat, published_lo_MPa=lo, published_hi_MPa=hi,
                         within_range=inside, ratio_to_nearest_bound=psat / min(max(psat, lo), hi), source=src))
    return pd.DataFrame(rows)


def cf_closure(nb_ns):
    rows, total = [], 0.0
    for period, d_km, dV in CF_PERIODS:
        uz = mogi_uz0(dV, d_km * 1e3)
        total += uz
        rows.append(dict(item=f"shallow source {period}", depth_km=d_km, dV_m3=dV, uz0_m=uz))
    # deep tabular source: a penny-shaped crack of the same area (radius 5.64 km) at 8 km
    a = np.sqrt(CF_DEEP["area_km2"] / np.pi) * 1e3
    s, dP = nb_ns["penny_source"](a, CF_DEEP["depth_km"] * 1e3, 10e9, NU)
    w = s.calc_displ(np.array([0.0]), np.array([0.0]), np.array([0.0]))[2][0]
    uz_deep = float(w * CF_DEEP["dV"] / s.dV)
    total += uz_deep
    rows.append(dict(item="deep tabular source 2007-2023", depth_km=CF_DEEP["depth_km"], dV_m3=CF_DEEP["dV"],
                     uz0_m=uz_deep))
    rows.append(dict(item="total, homogeneous half-space", depth_km=np.nan, dV_m3=np.nan, uz0_m=total))
    rows.append(dict(item="observed at RITE (Astort et al. 2024)", depth_km=np.nan, dV_m3=np.nan,
                     uz0_m=CF_OBSERVED_UPLIFT_M))
    # volume change that a source at 3.9 km would need for the whole 117 cm
    dV_mogi = CF_OBSERVED_UPLIFT_M / mogi_uz0(1.0, 3.9e3)
    s2, _ = nb_ns["penny_source"](2.0e3, 3.9e3, 10e9, NU)
    w2 = s2.calc_displ(np.array([0.0]), np.array([0.0]), np.array([0.0]))[2][0] / s2.dV
    rows.append(dict(item="dV for 117 cm, Mogi at 3.9 km", depth_km=3.9, dV_m3=dV_mogi, uz0_m=np.nan))
    rows.append(dict(item="dV for 117 cm, crack a = 2 km at 3.9 km", depth_km=3.9,
                     dV_m3=float(CF_OBSERVED_UPLIFT_M / w2), uz0_m=np.nan))
    rows.append(dict(item="dV of the shallow source, Astort et al. (2024)", depth_km=np.nan,
                     dV_m3=sum(p[2] for p in CF_PERIODS), uz0_m=np.nan))
    return pd.DataFrame(rows)


def rv_curves(base, mus_GPa=np.logspace(-1, 2, 121)):
    """r_V against mu for every configuration of the volume-ratio table (for the figure)."""
    vt = volume_ratio_table(base)
    out = []
    for _, r in vt.drop_duplicates(["configuration", "mode"]).iterrows():
        b = base[(base.volcano == r.volcano) & (base.name == r.configuration)]
        if len(b):
            b = b.iloc[0]
            bc_ref, mu_ref = float(b.beta_c), float(b.mu_Pa)
        else:                                   # the sphere variant
            mu_ref = r.mu_preset_GPa * 1e9
            bc_ref = 3.0 / (4.0 * mu_ref)
        bm = (r.rV_preset - 1.0) * bc_ref
        for mu in mus_GPa:
            out.append(dict(configuration=r.configuration, volcano=r.volcano, mode=r["mode"], mu_GPa=mu,
                            rV=1.0 + bm * mu * 1e9 / (bc_ref * mu_ref)))
    return pd.DataFrame(out)


def main(out="paper_results"):
    os.makedirs(out, exist_ok=True)
    res_dir = os.path.join(os.path.dirname(HERE), "results")
    base = pd.read_csv(os.path.join(res_dir, "base_results_all_reservoirs.csv"))
    paths = pd.read_csv(os.path.join(res_dir, "degassing_paths_summary.csv"))
    vt = volume_ratio_table(base)
    vt.to_csv(os.path.join(out, "validation_volume_ratios.csv"), index=False)
    pt = psat_table(base, paths)
    pt.to_csv(os.path.join(out, "validation_psat.csv"), index=False)
    rv_curves(base).to_csv(os.path.join(out, "validation_rV_vs_mu.csv"), index=False)
    import fivevolc as fv
    nb = fv.notebook()
    fv.volcano_inputs(nb, "Campi Flegrei")        # runs the engine cell, which defines the crack source
    cf = cf_closure(nb.ns)
    cf.to_csv(os.path.join(out, "validation_cf_closure.csv"), index=False)
    pd.set_option("display.width", 250)
    print(vt[["case", "configuration", "mode", "rV_preset", "rV_obs_lo", "rV_obs_hi", "mu_preset_GPa",
              "mu_consistent_lo_GPa", "mu_consistent_hi_GPa"]].round(3).to_string())
    print(pt.round(3).to_string())
    print(cf.to_string())
    return vt, pt, cf


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
