"""Mount St. Helens test of r_V (GMD article, Sections 4.5 and 4.6, Table 13 and Figure 3).

Observed r_V = V_e (rho_e/rho_M) (1 - recharge) / dV_c from published erupted and geodetic volumes
(Mastin et al. 2008; Lisowski et al. 2008), with rho_M/rho_e = 1.0-1.2 and recharge 0-10 % of V_e.

Predicted r_V for the 2004-06 deflation spheroid of the Mount St. Helens preset, with the EVo gas
fraction of each volatile state at the reservoir pressure and, optionally, crystals added by volume
averaging (beta_crystal = 2e-11 Pa^-1, Mastin et al. 2008):

    phi_b = phi (1 - x_c) / (1 - phi x_c),   w = 1 - x_c (1 - phi_b),
    beta_bulk = w beta_mg + (1 - w) beta_x,  r_V = 1 + beta_bulk / beta_c(mu).

The equilibrium limit is the notebook's beta_m_equilibrium (v1.1.0). The files msh_*.csv directly in paper/results
belong to the earlier article and use EVo's own path derivative for it; those in paper/results/gmd use this script.

beta_c of the spheroid is proportional to 1/mu (Amoruso & Crescentini 2009), so the shear modulus that
reproduces an observed ratio r is mu = mu_ref beta_c(mu_ref) (r - 1) / beta_bulk (closed form).

Usage (from the repository root):  python paper/scripts/msh_test.py [output_folder]
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fivevolc as fv  # noqa: E402

BETA_X = 2e-11                      # crystal compressibility, Pa^-1 (Mastin et al. 2008)
X_C = (0.0, 0.30, 0.45)             # crystal volume fractions of the bubble-free magma
RHO_E_OVER_RHO_M = (1 / 1.2, 1.0)   # dome rock / stored magma density (Mastin et al. 2008: rho_M/rho_e = 1.0-1.2)
RECHARGE = (0.0, 0.1)               # fraction of the erupted volume replaced by recharge during the eruption
WINDOWS = {                          # erupted volume and geodetic volume loss (m3)
    "A": dict(label="4 Nov 2004 – 5 Feb 2005", Ve=2.7e7, lo=2.1e6, hi=3.5e6, central=None, src="Mastin et al. 2008"),
    "B": dict(label="Oct 2004 – mid-Dec 2005", Ve=7.3e7, lo=1.6e7, hi=2.7e7, central=2.3e7, src="Mastin et al. 2008"),
    "C": dict(label="Sep 2004 – Oct 2006", Ve=8.3e7, lo=1.6e7, hi=2.4e7, central=2.0e7, src="Lisowski et al. 2008"),
}
MAGMAS = ("MSH_EMISSIONS", "MSH_1980MI", "MSH_2004MI")


def observed_ratios():
    rows = []
    for k, w in WINDOWS.items():
        dvc_c = w["central"] or np.sqrt(w["lo"] * w["hi"])
        rows.append(dict(window=k, period=w["label"], source=w["src"], Ve_m3=w["Ve"], dVc_lo=w["lo"], dVc_hi=w["hi"],
                         ratio_raw_lo=w["Ve"] / w["hi"], ratio_raw_hi=w["Ve"] / w["lo"],
                         rV_obs_lo=w["Ve"] * RHO_E_OVER_RHO_M[0] * (1 - RECHARGE[1]) / w["hi"],
                         rV_obs_central=w["Ve"] * np.mean(RHO_E_OVER_RHO_M) * (1 - np.mean(RECHARGE)) / dvc_c,
                         rV_obs_hi=w["Ve"] * RHO_E_OVER_RHO_M[1] * (1 - RECHARGE[0]) / w["lo"]))
    return pd.DataFrame(rows)


def bulk(phi, beta_mg, x_c):
    phi_b = phi * (1 - x_c) / (1 - phi * x_c)
    w = 1 - x_c * (1 - phi_b)
    return phi_b, w * beta_mg + (1 - w) * BETA_X


def main(out="paper_results"):
    os.makedirs(out, exist_ok=True)
    nb = fv.notebook()
    mag, rows, _ = fv.volcano_inputs(nb, "Mount St. Helens")
    ns = nb.ns
    row = next(r for r in rows if r["name"].startswith("Deflation source · emissions"))
    P = ns["reservoir_pressure_MPa"](row)
    beta_c = lambda mu: ns["beta_c_yang"](row["V0_m3"], row["aspect"], row["depth_km"] * 1e3, mu, row["nu"],  # noqa: E731
                                          row["dip_deg"], row["strike_deg"])
    mu_ref = 30e9
    bc_ref = beta_c(mu_ref)
    obs = observed_ratios()
    o = obs.set_index("window")
    mus = np.geomspace(3e9, 50e9, 200)
    bc_grid = np.array([beta_c(m) for m in mus])
    curves, table = [], []
    for mk in MAGMAS:
        st = ns["run_evo_state"](mk, P)
        phi = float(st["phi"])
        frozen = phi / (P * 1e6) + (1 - phi) * mag[mk]["beta_liquid"]
        eq = st.get("beta_m_eq")
        eq = float(eq) if eq is not None and np.isfinite(eq) else frozen
        for x_c in X_C:
            for mode, bmg in (("frozen", frozen), ("equilibrium", eq)):
                phi_b, bb = bulk(phi, bmg, x_c)
                curves.append(pd.DataFrame(dict(magma=mk, x_c=x_c, mode=mode, phi_melt=phi, phi_bulk=phi_b, beta_bulk=bb,
                                                mu_GPa=mus / 1e9, beta_c=bc_grid, rV=1 + bb / bc_grid)))
                mu_for = lambda r: mu_ref * bc_ref * (r - 1) / bb / 1e9  # noqa: E731
                table.append(dict(magma=mk, x_c=x_c, mode=mode, phi_melt=phi, phi_bulk=phi_b, beta_bulk=bb,
                                  rV_at_30GPa=1 + bb / bc_ref,
                                  mu_C_lo=mu_for(o.loc["C", "rV_obs_lo"]), mu_C_hi=mu_for(o.loc["C", "rV_obs_hi"]),
                                  mu_B_lo=mu_for(o.loc["B", "rV_obs_lo"]), mu_B_hi=mu_for(o.loc["B", "rV_obs_hi"])))
    obs.to_csv(os.path.join(out, "msh_observed_ratios.csv"), index=False)
    pd.concat(curves, ignore_index=True).to_csv(os.path.join(out, "msh_rV_vs_mu.csv"), index=False)
    cons = pd.DataFrame(table)
    cons.to_csv(os.path.join(out, "msh_consistent_mu.csv"), index=False)
    # bulk gas fraction that reproduces the central observed ratio at mu = 30 GPa (frozen gas)
    for x_c in (0.30, 0.45):
        b_free = (1 - x_c) * mag["MSH_2004MI"]["beta_liquid"] + x_c * BETA_X
        for k in ("B", "C"):
            r = o.loc[k, "rV_obs_central"]
            print(f"x_c = {x_c}, window {k}: bulk gas fraction for the central ratio at 30 GPa = "
                  f"{100 * ((r - 1) * bc_ref - b_free) / (1 / (P * 1e6) - b_free):.2f} %")
    print(f"P = {P:.1f} MPa; beta_c(30 GPa) = {bc_ref:.4e} Pa^-1; Mastin et al. (2008) kappa_C 7-15e-11 Pa^-1 "
          f"corresponds to mu = {mu_ref * bc_ref / 15e-11 / 1e9:.2f}-{mu_ref * bc_ref / 7e-11 / 1e9:.2f} GPa")
    return obs, cons


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
