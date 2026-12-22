"""Monte Carlo propagation of the input uncertainty to r_V and comparison with the observed volume ratios
(GMD article, Sections 4.6 and 5.3, Tables 13 and 17, Figures 3a and 5).

    python paper/scripts/evaluate_uncertainty.py run [out_dir] [N] [case numbers ...]   # one file per case
    python paper/scripts/evaluate_uncertainty.py summary [out_dir]                      # combine and compare

Latin hypercube over the ranges of fivevolc.MC_RANGES with EVo run again for every sample. Cases 0-8 are the nine
reservoirs of run_mc.py with the same seeds, so their frozen r_V are those of results/mc_samples.csv; cases 9-13 are
the further reservoirs that the comparison with observations needs. The Kilauea supply magma takes about 7 s per
sample, the other magmas 0.02-0.2 s: give the two slow cases (6 and 13) to separate processes.
"""
import glob
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import fivevolc as fv  # noqa: E402
from run_mc import CASES  # noqa: E402

SPHERE_CF = "Shallow source as a sphere (same magma and V0)"
MORE = [("Etna", "Lava-fountain source · degassed", None),
        ("Campi Flegrei", "2018–23 shallow source · sill", None),
        ("Mount St. Helens", "Deflation source · 1980 inclusions", None),
        ("Kīlauea", "HMM · McTigue sphere", None),
        ("Kīlauea", "HMM · McTigue sphere", "KIL_SUPPLY")]
ALL = [(v, r, None) for v, r in CASES] + MORE
X_C = (0.40, 0.50)                 # phenocryst volume fraction of the 2004-06 dacite (Pallister et al. 2008)
NINE = [r for _, r in CASES]


def label(res, resident):
    return res + (f" [{resident}]" if resident else "")


def run(out="paper_results", n=500, which=None):
    os.makedirs(os.path.join(out, "mc_cases"), exist_ok=True)
    nb = fv.notebook()
    for i in (which or range(len(ALL))):
        volc, res, resident = ALL[i]
        t0 = time.time()
        df, base, _ = fv.mc_case(nb, volc, res, n=n, seed=20261220 + i, workers=int(os.environ.get("MC_WORKERS", 1)),
                                 resident=resident)
        df.insert(0, "reservoir", label(res, resident)); df.insert(0, "volcano", volc)
        for k in ("rV", "rV_eq", "phi", "beta_m", "beta_eq", "beta_c"):
            df[f"input_{k}"] = base[k]
        df["seconds"] = round(time.time() - t0, 1)
        df.to_csv(os.path.join(out, "mc_cases", f"case_{i:02d}.csv"), index=False)
        print(i, volc, label(res, resident), f"{time.time() - t0:.0f} s", flush=True)


def with_crystals(d, seed):
    """r_V of a Mount St. Helens case with 40-50 vol% crystals (sampled independently), as in msh_test.py."""
    from msh_test import bulk
    from scipy.stats import qmc
    x = X_C[0] + qmc.LatinHypercube(d=1, seed=seed).random(len(d))[:, 0] * (X_C[1] - X_C[0])
    out = d.copy()
    for col, beta in (("rV", "beta_m"), ("rV_eq", "beta_eq")):
        out[col] = 1 + bulk(d.phi.to_numpy(float), d[beta].to_numpy(float), x)[1] / d.beta_c.to_numpy(float)
        out[f"input_{col}"] = 1 + (bulk(d.input_phi.iloc[0], d[f"input_{beta}"].iloc[0], 0.45)[1]
                                   / d.input_beta_c.iloc[0])
    return out.assign(x_c=x)


def summary(out="paper_results"):
    S = {}
    for i, (volc, res, resident) in enumerate(ALL):
        f = os.path.join(out, "mc_cases", f"case_{i:02d}.csv")
        if os.path.exists(f):
            d = pd.read_csv(f)
            S[(volc, label(res, resident))] = d
    ok = {k: d[d.engine.astype(str).str.startswith(("EVo", "analytical")) & np.isfinite(d.rV)] for k, d in S.items()}
    for i, (volc, res, resident) in enumerate(ALL):                    # one seed per case, whatever cases are present
        k = (volc, label(res, resident))
        if volc == "Mount St. Helens" and k in ok:
            ok[(volc, k[1] + ", 40–50 vol% crystals")] = with_crystals(ok[k], 20261300 + i)
    cf = ("Campi Flegrei", "2018–23 shallow source · sill")
    if cf in ok:                    # the same magma state in a sphere: beta_c = 3/(4 mu), mu = 10 GPa x its factor
        d = ok[cf].copy()
        d["beta_c"] = 3 / (4 * 10e9 * d.mu)
        d["input_beta_c"] = 3 / (4 * 10e9)
        for c, b in (("rV", "beta_m"), ("rV_eq", "beta_eq")):
            d[c] = 1 + d[b] / d.beta_c
            d["input_" + c] = 1 + d["input_" + b] / d.input_beta_c
        ok[("Campi Flegrei", SPHERE_CF)] = d
    rows, sens = [], []
    for (volc, res), g in ok.items():
        q = lambda c, p: float(g[c].astype(float).quantile(p))                          # noqa: E731
        n = len(S.get((volc, res.replace(", 40–50 vol% crystals", "") if res != SPHERE_CF else cf[1]), g))
        rows.append(dict(volcano=volc, reservoir=res, n=n, n_ok=len(g),
                         saturated=float((g.phi > 0).mean()), rV_input=g.input_rV.iloc[0], rV_p05=q("rV", .05),
                         rV_p25=q("rV", .25), rV_p50=q("rV", .5), rV_p75=q("rV", .75), rV_p95=q("rV", .95),
                         rVeq_input=g.input_rV_eq.iloc[0], rVeq_p05=q("rV_eq", .05), rVeq_p50=q("rV_eq", .5),
                         rVeq_p95=q("rV_eq", .95), phi_input=g.input_phi.iloc[0], phi_p05=q("phi", .05),
                         phi_p95=q("phi", .95), beta_m_input=g.input_beta_m.iloc[0], beta_m_p05=q("beta_m", .05),
                         beta_m_p95=q("beta_m", .95), beta_eq_input=g.input_beta_eq.iloc[0],
                         span_rV=q("rV", .95) / q("rV", .05),
                         span_rV_minus_1=(q("rV", .95) - 1) / (q("rV", .05) - 1)))
        if res in NINE:
            names = [k for k in fv.MC_RANGES if g[k].nunique() > 1]
            sens.append(dict(volcano=volc, reservoir=res, **fv.prcc(g.assign(log_rV=np.log(g.rV)), names, "log_rV")))
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(out, "mc_summary.csv"), index=False)
    pd.DataFrame(sens).to_csv(os.path.join(out, "mc_prcc.csv"), index=False)
    allp = pd.concat(S.values(), ignore_index=True)
    allp[[c for c in allp if not c.startswith("input_") and c != "seconds"]].to_csv(
        os.path.join(out, "mc_samples.csv"), index=False, float_format="%.7g")
    # comparison with the observed ratios
    from evaluate_observations import OBSERVED
    comp = []
    for ob in OBSERVED:
        for res in ob["mc"]:
            if (ob["volcano"], res) not in ok:
                continue
            g = ok[(ob["volcano"], res)]
            for mode, c in (("frozen", "rV"), ("equilibrium", "rV_eq")):
                x = g[c].astype(float)
                comp.append(dict(case=ob["case"], reservoir=res, mode=mode, obs_lo=ob["lo"], obs_hi=ob["hi"],
                                 rV_input=g["input_" + c].iloc[0], rV_p05=x.quantile(.05), rV_p50=x.median(),
                                 rV_p95=x.quantile(.95), below_obs_lo=float((x < ob["lo"]).mean()),
                                 within_obs=float(((x >= ob["lo"]) & (x <= ob["hi"])).mean()),
                                 above_obs_hi=float((x > ob["hi"]).mean())))
    C = pd.DataFrame(comp)
    C.to_csv(os.path.join(out, "evaluation_uncertainty.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(R.round(3).to_string()); print(C.round(3).to_string())
    return R, C


if __name__ == "__main__":
    a = sys.argv[1:] or ["summary"]
    if a[0] == "run":
        run(a[1] if len(a) > 1 else "paper_results", int(a[2]) if len(a) > 2 else 500, [int(x) for x in a[3:]] or None)
    else:
        summary(*a[1:2])
