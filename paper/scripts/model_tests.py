"""Tests of the modelling choices behind r_V (GMD article, Sections 2.1, 4.4 and 5.3, Table 16).

    python paper/scripts/model_tests.py [out_dir]

1. test_equilibrium.csv  The equilibrium limit. d ln(rho_bulk)/dP of EVo's path holds the compression of EVo's own
   melt (partial molar volumes of Lesher and Spera 2015), which is stiffer than the beta_l of the magma tables, so
   that limit can fall below the frozen one although dissolving gas can only add compressibility. The notebook
   (v1.1.0) exchanges it for beta_l. Both are compared here with a 1-bar path, and the melt density rebuilt for the
   correction is checked against EVo's.
2. test_real_gas.csv     Ideal-gas volumes. EVo solves the equilibrium with real-gas fugacity coefficients but takes
   the gas volume from the ideal-gas law, and step 3 takes beta_g = 1/P. The compressibility factor that belongs to
   the fugacity coefficients, Z = 1 + P d ln(y)/dP, gives the gas volume fraction, beta_g and r_V of the real gas.
   Both gases are evaluated on the 1-bar path at the exact reservoir pressure (the notebook rounds it to whole bar).
   Z of H2O and CO2 is checked against the reference equations of state of CoolProp if it is installed.
3. test_co2_law.csv      The CO2 solubility law: EVo's alternative (Eguchi and Dasgupta 2018) in place of its default
   (Burgisser et al. 2015), for the saturation pressure of every magma and r_V of every gas-bearing reservoir.
4. test_composition.csv  The major elements: the Kilauea supply magma with the composition of the BHVO-2G glass, as in
   the ready-made inputs, and with that of the Etna primitive magma. They enter EVo only through the iron and sulfur
   equilibria and the melt density.
"""
import copy
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fivevolc as fv  # noqa: E402

R = 8.314462618
SPECIES = ["H2O", "O2", "H2", "CO", "CO2", "CH4", "S2", "SO2", "H2S"]      # order of EVo's find_Y


def record(m, **evo):
    m = copy.deepcopy(m)
    m["evo_overrides"] = dict(m.get("evo_overrides", {}), **evo)
    return m


def gas_bearing(base):
    b = base[base.phi > 0].drop_duplicates(["volcano", "chamber", "P_MPa", "beta_c"])
    return [tuple(x) for x in b[["volcano", "name"]].to_numpy()]


def ln_y(P_bar, T):
    import evo_local.solvgas as sg
    order = SPECIES + ["OCS", "N2"]
    return {s: np.log(sg.find_Y(P_bar, T, [s])[order.index(s)]) for s in SPECIES}


def Z_species(P_bar, T, h=0.5):
    a, b = ln_y(P_bar + h, T), ln_y(P_bar - h, T)
    return {s: 1 + P_bar * (a[s] - b[s]) / (2 * h) for s in SPECIES}


def Z_mix(P_bar, T, X):                      # Amagat mixing, as the pure-species coefficients of EVo imply
    z = Z_species(P_bar, T)
    return sum(X[s] * z[s] for s in SPECIES)


def coolprop_Z(fluid, P_Pa, T):
    try:
        import CoolProp.CoolProp as CP
        return P_Pa / (CP.PropsSI("Dmolar", "P", P_Pa, "T", T, fluid) * R * T)
    except Exception:                        # not installed, or outside the range of the equation of state
        return np.nan


def paths(nb, base):
    """1-bar EVo path to 0.4 MPa below every gas-bearing reservoir pressure."""
    out = []
    for volc in dict.fromkeys(v for v, _ in gas_bearing(base)):
        MAG, ROWS, _ = fv.volcano_inputs(nb, volc)
        for v, name in gas_bearing(base):
            if v != volc:
                continue
            row = next(r for r in ROWS if r["name"] == name)
            m = MAG[row["resident"]]
            P = nb.ns["reservoir_pressure_MPa"](row)
            st = nb.ns["run_evo_state"](None, P, None, record=m)
            fine = nb.ns["run_evo_state"](None, P - 0.4, None, record=record(m, DP_MAX=1.0))
            chem, _, _ = nb.ns["evo_inputs"](m, P, m["T_C"])
            out.append(dict(volcano=volc, reservoir=name, magma=row["resident"], P_MPa=P, T_K=m["T_C"] + 273.15,
                            beta_l=m["beta_liquid"], beta_c=float(nb.ns["chamber_beta"](row)), st=st, chem=chem,
                            df=fine["evo_df"], m=m, row=row))
    return out


def local(df, P, k=9):
    """The k path points around the pressure P (Pa) and a function returning value and slope at P of a column."""
    p = df["P"].to_numpy(float) * 1e5
    i = np.sort(np.argsort(np.abs(p - P))[:k])
    fit = lambda y: np.polyfit(p[i] - P, y, 2)[:0:-1]                    # value, slope      # noqa: E731
    return df.iloc[i], p[i], fit


def equilibrium_and_real_gas(nb, base):
    eq, rg = [], []
    for x in paths(nb, base):
        P, T, bl, bc, st = x["P_MPa"] * 1e6, x["T_K"], x["beta_l"], x["beta_c"], x["st"]
        d, p, fit = local(x["df"], P)
        phi, wg, rl = d["Exsol_vol%"].to_numpy() / 100, d["Gas_wt"].to_numpy() / 100, d["rho_melt"].to_numpy()
        ph = float(st["phi"])
        frozen = ph / P + (1 - ph) * bl
        bT = st["beta_melt_evo"]
        ref = fit(np.log((1 - phi) * rl / (1 - wg)))[1] + (1 - ph) * (bl - bT)
        # EVo's melt density rebuilt from its outputs, as the correction does
        import evo_local.conversions as cv
        import evo_local.density as dn
        last = st["evo_df"].iloc[-1]
        c = cv.wt2mol(cv.norm({k.lower(): float(v) for k, v in x["chem"].items()}))
        fe, F = c["feo"], float(last["F"])
        c["fe2o3"] = F * fe / (1 + 0.8998 * F); c["feo"] = c["fe2o3"] / F
        w = cv.mol2wt(cv.norm(c)); w["h2o"], w["co2"] = last["H2O_melt"] / 100, last["CO2_melt"] / 100
        rho = dn.den_calc_spera2000(cv.wt2mol(cv.norm(w)), T, float(last["P"]) * 1e5)
        eq.append(dict(volcano=x["volcano"], reservoir=x["reservoir"], magma=x["magma"], P_MPa=x["P_MPa"], phi=ph,
                       beta_l=bl, beta_melt_EVo=bT, rho_rebuilt_over_EVo=rho / float(last["rho_melt"]),
                       beta_frozen=frozen, beta_eq_EVo_path=st["beta_m_evo"], beta_eq=st["beta_m_eq"], beta_eq_1bar_path=ref,
                       rV_frozen=1 + frozen / bc, rV_eq_EVo_path=1 + st["beta_m_evo"] / bc, rV_eq=1 + st["beta_m_eq"] / bc,
                       rV_eq_1bar_path=1 + ref / bc))
        # real gas on the same path: the equilibrium already uses the real fugacities, only the volume changes
        X = d[["m" + s for s in SPECIES]].to_numpy(float)
        X = X / X.sum(1, keepdims=True)
        M = d["mol_mass"].to_numpy(float); M = M / 1e3 if M.max() > 1 else M
        Z = np.array([Z_mix(pi / 1e5, T, dict(zip(SPECIES, xi))) for pi, xi in zip(p, X)])
        vg = wg * R * T / (p * M)
        x0 = {s: fit(X[:, j])[0] for j, s in enumerate(SPECIES)}
        Z0 = Z_mix(P / 1e5, T, x0)
        dZ = (Z_mix((P + 2e5) / 1e5, T, x0) - Z_mix((P - 2e5) / 1e5, T, x0)) / 4e5
        v = vg * Z + (1 - wg) / rl
        phR = fit(vg * Z / v)[0]
        phI = fit(vg / (vg + (1 - wg) / rl))[0]                       # ideal gas on the same path, exactly at P
        frI = phI / P + (1 - phI) * bl
        bgR = 1 / P - dZ / Z0
        frR = phR * bgR + (1 - phR) * bl
        eqR = -fit(np.log(v))[1] + (1 - phR) * (bl - bT)
        zs = Z_species(P / 1e5, T)
        rg.append(dict(volcano=x["volcano"], reservoir=x["reservoir"], P_MPa=x["P_MPa"], T_C=T - 273.15, XH2O=x0["H2O"],
                       XCO2=x0["CO2"], Z=Z0, Z_H2O=zs["H2O"], Z_H2O_CoolProp=coolprop_Z("Water", P, T),
                       Z_CO2=zs["CO2"], Z_CO2_CoolProp=coolprop_Z("CO2", P, T), phi_ideal=phI, phi_real=phR,
                       beta_g_ideal=1 / P, beta_g_real=bgR, rV_frozen_ideal=1 + frI / bc, rV_frozen_real=1 + frR / bc,
                       rV_eq_ideal=1 + ref / bc, rV_eq_real=1 + eqR / bc))
    return pd.DataFrame(eq), pd.DataFrame(rg)


def co2_law(nb, base):
    rows = []
    for volc in fv.VOLCANOES:
        MAG, ROWS, _ = fv.volcano_inputs(nb, volc)
        for k, m in MAG.items():
            r_ = [r for r in ROWS if r["resident"] == k and (volc, r["name"]) in gas_bearing(base)] or [None]
            for row in r_:
                P = nb.ns["reservoir_pressure_MPa"](row) if row else 5.0
                out = dict(volcano=volc, magma=k, reservoir=row["name"] if row else "", P_MPa=P if row else np.nan)
                for tag, law in (("default", "burguisser2015"), ("eguchi", "eguchi2018")):
                    st = nb.ns["run_evo_state"](None, P, None, record=record(m, C_MODEL=law))
                    out[f"engine_{tag}"], out[f"P_sat_{tag}"] = st["engine"], float(st["P_sat_MPa"])
                    if not str(st["engine"]).startswith("EVo"):          # EVo did not converge: no value
                        continue
                    if row:
                        ph, bc = float(st["phi"]), float(nb.ns["chamber_beta"](row))
                        out[f"phi_{tag}"] = ph
                        out[f"rV_{tag}"] = 1 + (ph / (P * 1e6) + (1 - ph) * m["beta_liquid"]) / bc
                        be = st.get("beta_m_eq")
                        out[f"rVeq_{tag}"] = 1 + be / bc if be is not None and np.isfinite(be) else out[f"rV_{tag}"]
                rows.append(out)
    d = pd.DataFrame(rows)
    d["P_sat_ratio"] = d.P_sat_eguchi / d.P_sat_default
    d["rV_ratio"] = d.rV_eguchi / d.rV_default
    return d


def composition(nb):
    etna = copy.deepcopy(fv.volcano_inputs(nb, "Etna")[0]["ETNA_PRIMITIVE"]["chem"])
    MAG, _, _ = fv.volcano_inputs(nb, "Kīlauea")
    rows = []
    for tag, chem in (("BHVO-2G", None), ("Etna primitive", etna)):
        m = copy.deepcopy(MAG["KIL_SUPPLY"])
        if chem:
            m.update(name="KIL_SUPPLY_ETNA_MAJORS", chem=chem)
        for P in (49.05, 73.575):                                    # HMM and South Caldera spheres
            st = nb.ns["run_evo_state"](None, P, None, record=m)
            rows.append(dict(major_elements=tag, P_MPa=P, engine=st["engine"], P_sat_MPa=st["P_sat_MPa"], phi=st["phi"],
                             beta_m_eq=st["beta_m_eq"]))
    return pd.DataFrame(rows)


def main(out="paper_results"):
    os.makedirs(out, exist_ok=True)
    nb = fv.notebook()
    base = pd.read_csv(os.path.join(os.path.dirname(fv.__file__), "..", "results", "gmd", "base_results.csv"))
    eq, rg = equilibrium_and_real_gas(nb, base)
    eq.to_csv(os.path.join(out, "test_equilibrium.csv"), index=False)
    rg.to_csv(os.path.join(out, "test_real_gas.csv"), index=False)
    co = co2_law(nb, base)
    co.to_csv(os.path.join(out, "test_co2_law.csv"), index=False)
    cp = composition(nb)
    cp.to_csv(os.path.join(out, "test_composition.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    for d in (eq, rg, co, cp):
        print(d.to_string(float_format=lambda v: f"{v:.4g}")); print()
    return eq, rg, co, cp


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
