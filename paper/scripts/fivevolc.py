"""Shared helpers for the five-volcano comparison of the paper.

All model numbers come from the code of this repository: the any-volcano notebook is run cell by cell,
headless, through windows_app/magma_uplift/runner.py (the same runner the Windows program uses), so the
paper's results are those of the notebook and of the app.
"""
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if os.path.join(REPO, "windows_app") not in sys.path:
    sys.path.insert(0, os.path.join(REPO, "windows_app"))

from magma_uplift.app import default_settings  # noqa: E402
from magma_uplift.runner import Notebook  # noqa: E402

VOLCANOES = {
    "La Fossa": "La Fossa, Vulcano (Italy) — thesis",
    "Etna": "Etna (Italy)",
    "Campi Flegrei": "Campi Flegrei (Italy)",
    "Kīlauea": "Kīlauea (Hawaiʻi)",
    "Mount St. Helens": "Mount St. Helens (USA)",
}


def notebook():
    """A fresh headless copy of the notebook, cells 1-8 already run."""
    nb = Notebook()
    nb.setup()
    return nb


def tables_for(nb, preset):
    ex = nb.examples[preset]
    return {"magmas": nb.split_text(ex["MAGMAS"]), "reservoirs": nb.split_text(ex["RESERVOIRS"]),
            "step2": ([f["key"] for f in nb.specs["step2"]["fields"]], [])}


def run_preset(nb, preset, cells=(10, 11), settings=None):
    """Run the input cells (4-9) and the given report cells for a ready-made volcano; returns the
    reservoir results table `res` of the notebook (one row per reservoir)."""
    s = dict(default_settings(), **(settings or {}))
    nb.run(tables_for(nb, preset), s, preset, False, cells=cells)
    return nb.ns["res"].copy()


def save_json(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False, default=float)


# ----------------------------------------------------------------------------------------------- base runs
import time  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

KEEP = ["name", "shape", "depth_km", "radius_km", "aspect", "V0_m3", "chamber", "intrusion", "P_MPa", "T_C",
        "engine", "saturated", "P_sat_MPa", "phi", "XH2O_gas", "XCO2_gas", "fO2_dFMQ", "beta_liquid", "beta_gas",
        "beta_m", "beta_m_evo_effective", "beta_m_equilibrium", "beta_c", "rV", "mu_Pa", "nu", "uz0_per_dVc_mm_per_m3"]


def base_results(nb, volcanoes=VOLCANOES):
    """Every reservoir of the five ready-made volcanoes, as the notebook computes it."""
    out, times = [], {}
    for short, preset in volcanoes.items():
        t0 = time.time()
        res = run_preset(nb, preset)
        times[short] = time.time() - t0
        cols = list(dict.fromkeys(KEEP + [c for c in res.columns if c.startswith(("Ve", "dVc", "uz"))]))
        r = res[[c for c in cols if c in res.columns]].copy()
        r.insert(0, "volcano", short)
        out.append(r)
    return pd.concat(out, ignore_index=True), times


def volcano_inputs(nb, short):
    """Parsed magma records and reservoir rows of one ready-made volcano (runs its input cells)."""
    preset = VOLCANOES[short]                         # cell 10 parses the tables into MAGMA and RES_ROWS
    nb.run(tables_for(nb, preset), dict(default_settings()), preset, False, cells=(10,))
    return nb.ns["MAGMA"], nb.ns["RES_ROWS"], dict(nb.ns["PHYS"])


# ----------------------------------------------------------------------------------------- degassing paths
def magma_path(nb, mkey, P_low=5.0):
    """Closed-system EVo decompression path of magma `mkey` (of the volcano whose inputs are loaded) from its
    saturation pressure down to P_low MPa: gas volume fraction, gas speciation, dissolved volatiles, densities and
    the two magma compressibilities: frozen gas mass (step 3) and d ln(rho_bulk)/dP of EVo's own bulk density. The
    latter holds the compression of EVo's melt; the notebook's beta_m_equilibrium exchanges it for beta_liquid."""
    st = None
    for P in (P_low, 10.0, 20.0, 40.0):
        st = nb.ns["run_evo_state"](mkey, P)
        if st["evo_df"] is not None and str(st["engine"]).startswith("EVo"):
            break
    m = nb.ns["MAGMA"][mkey]
    df = st["evo_df"]
    if df is None or len(df) < 2:
        return None, st
    out = pd.DataFrame({
        "P_MPa": df["P"].to_numpy() / 10.0, "phi": df["Exsol_vol%"].to_numpy() / 100.0,
        "gas_wt": df["Gas_wt"].to_numpy() / 100.0, "XH2O": df["mH2O"], "XCO2": df["mCO2"], "XSO2": df["mSO2"],
        "XH2S": df["mH2S"], "XH2": df["mH2"], "XCO": df["mCO"], "XS2": df["mS2"],
        "H2O_melt": df["H2O_melt"], "CO2_melt": df["CO2_melt"], "S_melt": df["Stot_melt"],
        "rho_bulk": df["rho_bulk"], "rho_melt": df["rho_melt"], "gas_molmass": df["mol_mass"],
        "tot_H": df["tot_H"], "tot_C": df["tot_C"], "tot_S": df["tot_S"]}).reset_index(drop=True)
    out["beta_liquid"] = m["beta_liquid"]
    out["beta_m"] = out["phi"] / (out["P_MPa"] * 1e6) + (1 - out["phi"]) * m["beta_liquid"]
    out["beta_eq"] = np.gradient(np.log(out["rho_bulk"].to_numpy()), out["P_MPa"].to_numpy() * 1e6)
    out["P_sat_MPa"] = st["P_sat_MPa"]
    out["T_C"] = st["T_C"]
    return out, st


def rV_vs_depth(path, beta_liquid, P_sat, rho_crust, mu_Pa, z_km, g=9.81):
    """r_V of a spherical reservoir (beta_c = 3/4mu) filled with the magma of `path`, as a function of depth:
    phi(P) from the closed-system path, phi = 0 above the saturation pressure."""
    P = rho_crust * g * np.asarray(z_km) * 1e3
    pp = path.sort_values("P_MPa")
    phi = np.interp(P / 1e6, pp["P_MPa"], pp["phi"], left=pp["phi"].iloc[0], right=0.0)
    phi = np.where(P / 1e6 > P_sat, 0.0, phi)
    beta_m = phi / P + (1 - phi) * beta_liquid
    return P / 1e6, phi, beta_m, 1.0 + beta_m / (3.0 / (4.0 * mu_Pa))


# ------------------------------------------------------------------------------------ Monte Carlo propagation
import copy  # noqa: E402
import multiprocessing as _mp  # noqa: E402

# Ranges of the Monte Carlo inputs (Latin hypercube). Multiplicative factors unless marked "+".
# They bracket the spread of the published values behind the presets (see the paper, section 3.4).
MC_RANGES = {
    "H2O": ("mul", 0.8, 1.2),        # dissolved/total H2O, +-20 %
    "CO2": ("logmul", 0.5, 2.0),     # CO2, factor 2 (melt-inclusion CO2 is often a minimum)
    "S": ("mul", 0.7, 1.3),          # sulfur, +-30 %
    "T": ("add", -25.0, 25.0),       # temperature, +-25 degC
    "fO2": ("add", -0.5, 0.5),       # redox, +-0.5 log units around the buffer offset
    "beta_liq": ("mul", 0.75, 1.25), # melt compressibility, +-25 %
    "mu": ("logmul", 0.5, 2.0),      # host-rock shear modulus, factor 2 (static vs dynamic moduli)
    "depth": ("mul", 0.85, 1.15),    # reservoir depth, +-15 %
    "shape": ("mul", 0.8, 1.2),      # spheroid aspect ratio or crack radius, +-20 %
}
_NS = None


def _draw(names, n, seed):
    from scipy.stats import qmc
    u = qmc.LatinHypercube(d=len(names), seed=seed).random(n)
    out = {}
    for j, k in enumerate(names):
        kind, lo, hi = MC_RANGES[k]
        if kind == "logmul":
            out[k] = np.exp(np.log(lo) + u[:, j] * (np.log(hi) - np.log(lo)))
        else:
            out[k] = lo + u[:, j] * (hi - lo)
    return pd.DataFrame(out)


def perturbed(row0, m0, p):
    """Copies of a reservoir row and its resident-magma record with one Monte Carlo sample applied."""
    row, m = dict(row0), copy.deepcopy(m0)
    m["H2O_wt"] = m0["H2O_wt"] * p["H2O"]
    if "CO2_wt" in m0:
        m["CO2_wt"] = m0["CO2_wt"] * p["CO2"]
    if "S_wt" in m0:
        m["S_wt"] = m0["S_wt"] * p["S"]
    m["T_C"] = m0["T_C"] + p["T"]
    if m0["fO2_buffer"] in ("FMQ", "NNO", "IW"):
        m["fO2_value"] = float(m0["fO2_value"]) + p["fO2"]
    m["beta_liquid"] = m0["beta_liquid"] * p["beta_liq"]
    row["mu_GPa"] = row0["mu_GPa"] * p["mu"]
    row["depth_km"] = row0["depth_km"] * p["depth"]
    if "P_depth_km" in row0:
        row["P_depth_km"] = row0["P_depth_km"] + (row["depth_km"] - row0["depth_km"])
    if row0["shape"] == "spheroid":
        row["aspect"] = min(1.0, row0["aspect"] * p["shape"])
    elif row0["shape"] == "penny":
        row["radius_km"] = row0["radius_km"] * p["shape"]
    row.pop("T_C", None)
    return row, m


def evaluate(ns, row, m):
    """Steps 1-5 for one reservoir row and magma record, with the notebook's own functions."""
    P = ns["reservoir_pressure_MPa"](row)
    st = ns["run_evo_state"](None, P, None, record=m)
    phi = float(st["phi"])
    beta_m = ns["beta_magma"](phi, ns["beta_gas"](P * 1e6), m["beta_liquid"])
    beq, raw = st.get("beta_m_eq"), st.get("beta_m_evo")     # equilibrium: with beta_liquid, and as EVo returns it
    beta_eq = float(beq) if beq is not None and np.isfinite(beq) else beta_m
    beta_raw = float(raw) if raw is not None and np.isfinite(raw) else beta_m
    beta_c = float(ns["chamber_beta"](row))
    return dict(P_MPa=P, phi=phi, P_sat_MPa=float(st["P_sat_MPa"]), engine=str(st["engine"]),
                beta_m=beta_m, beta_eq=beta_eq, beta_c=beta_c, rV=1 + beta_m / beta_c, rV_eq=1 + beta_eq / beta_c,
                rV_eq_evo_melt=1 + beta_raw / beta_c)


def _one(args):
    row0, m0, p = args
    row, m = perturbed(row0, m0, p)
    try:
        return evaluate(_NS, row, m)
    except Exception as e:  # recorded, never silently dropped
        return dict(engine=f"error: {type(e).__name__}: {e}")


def mc_case(nb, short, resname, n=200, seed=1, workers=2, resident=None):
    """Latin-hypercube Monte Carlo of r_V for one reservoir of one ready-made volcano, with its resident magma or
    with another magma of that volcano (`resident`)."""
    global _NS
    MAG, ROWS, _ = volcano_inputs(nb, short)
    row0 = next(r for r in ROWS if r["name"] == resname)
    if resident:
        row0 = dict(row0, resident=resident)
    m0 = MAG[row0["resident"]]
    names = ["H2O", "CO2", "S", "T", "fO2", "beta_liq", "mu", "depth"] + (["shape"] if row0["shape"] in ("spheroid", "penny") else [])
    P = _draw(names, n, seed)
    for k in MC_RANGES:
        if k not in P:
            P[k] = 1.0 if MC_RANGES[k][0] != "add" else 0.0
    _NS = nb.ns
    base = evaluate(nb.ns, dict(row0), copy.deepcopy(m0))
    args = [(row0, m0, P.iloc[i].to_dict()) for i in range(n)]
    with _mp.get_context("fork").Pool(workers) as pool:
        outs = pool.map(_one, args, chunksize=1)
    out = pd.concat([P.reset_index(drop=True), pd.DataFrame(outs)], axis=1)
    out.insert(0, "sample", np.arange(1, n + 1))
    return out, base, names


def prcc(df, inputs, output):
    """Partial rank correlation coefficients of `output` with each input (ranks; linear partialling)."""
    R = df[inputs + [output]].rank().to_numpy(dtype=float)
    R = (R - R.mean(0)) / R.std(0)
    res = {}
    for j, k in enumerate(inputs):
        others = np.column_stack([np.ones(len(R))] + [R[:, i] for i in range(len(inputs)) if i != j])
        rx = R[:, j] - others @ np.linalg.lstsq(others, R[:, j], rcond=None)[0]
        ry = R[:, -1] - others @ np.linalg.lstsq(others, R[:, -1], rcond=None)[0]
        res[k] = float(np.corrcoef(rx, ry)[0, 1])
    return res


# ------------------------------------------------------------------------------------ numerical verification
def penny_convergence(nb, h_list=(0.5, 1.0, 2.0, 4.0, 8.0, 24.0), panels=(25, 50, 100, 200, 300, 600, 1200),
                      ref_panels=4800, r_over_d=(0.0, 1.0, 3.0), a=1000.0, nu=0.25):
    """Uplift of a Fialko crack (unit P/mu) at r = r_over_d * depth for composite Gauss-Legendre rules of
    increasing size, against a 4800-panel reference; also the 82-node rule of the original dMODELS class and
    the crack volume change (which does not depend on the displacement nodes)."""
    S, Base = nb.ns["SillFixed"], nb.ns["_Sill"]
    old, rows = S.PANELS, []
    try:
        for h in h_list:
            z0 = h * a
            d = np.array(r_over_d) * z0
            S.PANELS = ref_panels
            s = S(0., 0., z0, P_G=1e-4, a=a, nu=nu)
            w_ref = np.ravel(s.calc_displ(d, np.zeros_like(d), np.zeros_like(d))[2])
            dV_ref = s.dV
            for npan in panels:
                S.PANELS = npan
                s = S(0., 0., z0, P_G=1e-4, a=a, nu=nu)
                w = np.ravel(s.calc_displ(d, np.zeros_like(d), np.zeros_like(d))[2])
                for i, q in enumerate(r_over_d):
                    rows.append(dict(h=h, rule=f"{npan}x8", nodes=8 * npan, r_over_d=q,
                                     rel_err=abs(w[i] - w_ref[i]) / abs(w_ref[0]), dV_rel=abs(s.dV / dV_ref - 1)))
            b = Base(0., 0., z0, P_G=1e-4, a=a, nu=nu)
            try:
                wb = np.ravel(b.calc_displ(d, np.zeros_like(d), np.zeros_like(d))[2])
                for i, q in enumerate(r_over_d):
                    rows.append(dict(h=h, rule="dMODELS 82", nodes=82, r_over_d=q,
                                     rel_err=abs(wb[i] - w_ref[i]) / abs(w_ref[0]), dV_rel=np.nan))
            except Exception as e:  # the original class may not run under numpy 2
                rows.append(dict(h=h, rule="dMODELS 82", nodes=82, r_over_d=np.nan, rel_err=np.nan, dV_rel=np.nan,
                                 note=f"{type(e).__name__}"))
    finally:
        S.PANELS = old
    return pd.DataFrame(rows)


def point_source_limits(nb, mu=10e9, nu=0.25, z0=5000.0):
    """McTigue finite sphere -> Mogi as a/d -> 0, and Yang spheroid -> Mogi as the aspect ratio -> 1 (small source):
    ratio of the axial uplift for the same cavity volume change, plus beta_c of the spheroid formula at A = 1."""
    ns, dV, rows = nb.ns, 1e6, []
    w_mogi = float(ns["uplift_mogi"](dV, z0, [0.0], nu)[0])
    for ad in (0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        w = float(np.ravel(ns["uplift_sphere"](dV, ad * z0, z0, mu, nu, [0.0]))[0])
        rows.append(dict(test="McTigue/Mogi", x=ad, ratio=w / w_mogi))
    for A in (0.2, 0.4, 0.6, 0.8, 0.9, 0.99, 0.999):
        V0 = 4.0 / 3.0 * np.pi * (0.1 * z0) ** 3          # equivalent radius 0.1 d
        w = float(np.ravel(ns["uplift_yang"](dV, V0, A, z0, mu, nu, 90.0, 0.0, [0.0]))[0])
        rows.append(dict(test="Yang/Mogi (vertical prolate, r_eq/d = 0.1)", x=A, ratio=w / w_mogi))
    rows.append(dict(test="beta_c spheroid(A=1) / sphere", x=1.0,
                     ratio=float(ns["beta_c_yang"](1e9, 1.0, z0, mu, nu, 90.0, 0.0)) / float(ns["beta_c_sphere"](mu))))
    return pd.DataFrame(rows)


def evo_step_test(nb, short, mkey, P_MPa, dp_list=(50.0, 20.0, 10.0, 5.0, 2.0, 1.0)):
    """Closed-system equilibrium is a state function: phi at the reservoir pressure must not depend on the EVo
    pressure step (DP_MAX, bar)."""
    MAG, _, _ = volcano_inputs(nb, short)
    rows = []
    for dp in dp_list:
        m = copy.deepcopy(MAG[mkey])
        m["evo_overrides"] = dict(m.get("evo_overrides", {}), DP_MAX=float(dp))
        t0 = time.time()
        st = nb.ns["run_evo_state"](None, P_MPa, None, record=m)
        rows.append(dict(volcano=short, magma=mkey, P_MPa=P_MPa, DP_MAX_bar=dp, phi=float(st["phi"]),
                         P_sat_MPa=float(st["P_sat_MPa"]), engine=str(st["engine"]), seconds=time.time() - t0,
                         n_steps=0 if st["evo_df"] is None else len(st["evo_df"])))
    out = pd.DataFrame(rows)
    out["phi_rel_dev"] = (out["phi"] / out["phi"].iloc[-1] - 1).abs()
    return out
