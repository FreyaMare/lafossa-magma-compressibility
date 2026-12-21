"""Agreement of the two implementations of the chain (GMD article, Section 5.2).

1. La Fossa, the 13 configurations of the thesis: the notebook results (paper/results/base_results_all_reservoirs.csv,
   written by fivevolc.base_results) against the agent's chain run on its thesis dataset.
2. Campi Flegrei and Kilauea, whose redox states are referenced to FMQ as the agent requires: the agent's EVo
   engine and compressibility functions applied to the notebook's own inputs, against the notebook results.

    python paper/scripts/code_agreement.py [output_folder]          # default: paper/results/gmd

Needs the agent repository and EVo as in agent_lafossa.py.
"""
import os
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import agent_lafossa                               # noqa: E402  (sets up the agent and EVo paths)
from volcano_agent import physics as ph            # noqa: E402

PAIRS = ["P_MPa", "P_sat_MPa", "phi", "beta_m", "beta_c", "rV", "uz3_0km_mm", "uz3_1km_mm", "uz3_2km_mm", "dVc3_m3"]


def rel_diff(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(np.abs(y) > 0, np.abs(x / y - 1), np.abs(x - y))


def lafossa(base):
    nbk = base[base.volcano.str.contains("Fossa")].reset_index(drop=True)
    agt = agent_lafossa.run_thesis()["res"].reset_index(drop=True)
    assert len(nbk) == len(agt) == 13
    rows = []
    for q in PAIRS:
        rel = rel_diff(nbk[q], agt[q])
        rows.append(dict(quantity=q, max_rel_diff=np.nanmax(rel), worst_row=nbk.name[int(np.nanargmax(rel))]))
    return pd.DataFrame(rows)


def cf_kilauea(base):
    import fivevolc as fv
    nb = fv.notebook()
    eng = ph.VolatileEngine(use_evo=True)
    rows = []
    for volc in ["Campi Flegrei", "Kīlauea"]:
        MAG, RES, PHYS = fv.volcano_inputs(nb, volc)
        for rr in RES:
            m = MAG[rr["resident"]]
            assert m["fO2_buffer"] == "FMQ"
            md = dict(oxides=m["chem"], evo_class=m["evo_class"], T_C=m["T_C"], H2O_wt=m["H2O_wt"],
                      CO2_wt=m["CO2_wt"], S_wt=m["S_wt"], rho_melt=m["rho_melt"])
            nbrow = base[(base.volcano == volc) & (base.name == rr["name"])].iloc[0]
            P = float(nbrow.P_MPa)
            st = eng.state(md, P, m["fO2_value"])
            mu = rr["mu_GPa"] * 1e9
            if rr["shape"] in ("sphere", "mogi"):
                bc = ph.beta_c_sphere(mu)
            elif rr["shape"] == "spheroid":
                bc = ph.beta_c_yang(rr["V0_m3"], rr["aspect"], mu)
            else:
                bc = ph.beta_c_penny(rr["radius_km"] * 1e3, rr["V0_m3"], rr["depth_km"] * 1e3, mu, rr["nu"])
            bm = ph.beta_magma(st["phi"], ph.beta_gas(P * 1e6), m["beta_liquid"])
            rows.append(dict(volcano=volc, reservoir=rr["name"], magma=rr["resident"], P_MPa=P,
                             Psat_agent=st["P_sat_MPa"], Psat_nb=float(nbrow.P_sat_MPa),
                             phi_agent=st["phi"], phi_nb=float(nbrow.phi), bc_agent=bc, bc_nb=float(nbrow.beta_c),
                             rV_agent=ph.rV_factor(bm, bc), rV_nb=float(nbrow.rV), engine=st["engine"]))
    cmp2 = pd.DataFrame(rows)
    for a, b in [("Psat_agent", "Psat_nb"), ("phi_agent", "phi_nb"), ("bc_agent", "bc_nb"), ("rV_agent", "rV_nb")]:
        cmp2[f"rel_{a.split('_')[0]}"] = np.where(cmp2[b] != 0, (cmp2[a] / cmp2[b] - 1).abs(), (cmp2[a] - cmp2[b]).abs())
    return cmp2


def main(out=None):
    out = pathlib.Path(out or ROOT / "paper" / "results" / "gmd")
    out.mkdir(parents=True, exist_ok=True)
    base = pd.read_csv(ROOT / "paper" / "results" / "base_results_all_reservoirs.csv")
    lf = lafossa(base)
    lf.to_csv(out / "code_agreement_lafossa.csv", index=False)
    ck = cf_kilauea(base)
    ck.to_csv(out / "code_agreement_cf_kilauea.csv", index=False)
    pd.set_option("display.width", 250)
    print(lf.to_string())
    print(ck[["volcano", "reservoir", "magma", "Psat_agent", "Psat_nb", "rV_agent", "rV_nb",
              "rel_Psat", "rel_phi", "rel_bc", "rel_rV", "engine"]].to_string())
    return lf, ck


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
