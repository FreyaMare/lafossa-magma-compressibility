"""Monte Carlo propagation of input uncertainty to r_V for nine representative reservoirs (paper, section 3.4).

Run from any folder:  python paper/scripts/run_mc.py [N] [out_dir]
Writes mc_samples.csv (every sample: inputs and outputs), mc_summary.csv (percentiles) and mc_prcc.csv.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import fivevolc as fv  # noqa: E402

CASES = [
    ("La Fossa", "2021 source · Yang"),
    ("Etna", "Recharge source · McTigue"),
    ("Etna", "Lava-fountain source · gas-rich"),
    ("Campi Flegrei", "1982–84 source · spheroid"),
    ("Campi Flegrei", "Deep sill-like reservoir"),
    ("Kīlauea", "HMM · prolate spheroid"),
    ("Kīlauea", "South Caldera · McTigue sphere"),
    ("Mount St. Helens", "Deflation source · emissions budget"),
    ("Mount St. Helens", "Deflation source · degassed 2004 melt"),
]


def main(n=500, out_dir="paper_results"):
    os.makedirs(out_dir, exist_ok=True)
    nb = fv.notebook()
    allp, summ, sens = [], [], []
    for i, (short, res) in enumerate(CASES):
        t0 = time.time()
        df, base, names = fv.mc_case(nb, short, res, n=n, seed=20261220 + i, workers=2)
        ok = df["engine"].astype(str).str.startswith(("EVo", "analytical")) & np.isfinite(df["rV"].astype(float))
        good = df[ok].copy()
        df.insert(0, "reservoir", res)
        df.insert(0, "volcano", short)
        allp.append(df)
        q = good["rV"].astype(float).quantile([0.05, 0.25, 0.5, 0.75, 0.95])
        qe = good["rV_eq"].astype(float).quantile([0.05, 0.5, 0.95])
        qphi = good["phi"].astype(float).quantile([0.05, 0.5, 0.95])
        summ.append(dict(volcano=short, reservoir=res, n=n, n_ok=int(ok.sum()), seconds=round(time.time() - t0, 1),
                         rV_base=base["rV"], rV_p05=q[0.05], rV_p25=q[0.25], rV_p50=q[0.5], rV_p75=q[0.75], rV_p95=q[0.95],
                         rVeq_base=base["rV_eq"], rVeq_p05=qe[0.05], rVeq_p50=qe[0.5], rVeq_p95=qe[0.95],
                         phi_base=base["phi"], phi_p05=qphi[0.05], phi_p50=qphi[0.5], phi_p95=qphi[0.95],
                         frac_saturated=float((good["phi"].astype(float) > 0).mean())))
        good["log_rV"] = np.log(good["rV"].astype(float))
        pr = fv.prcc(good, names, "log_rV")
        sens.append(dict(volcano=short, reservoir=res, **pr))
        print(f"{short} · {res}: {int(ok.sum())}/{n} ok, r_V {q[0.05]:.3g}-{q[0.5]:.3g}-{q[0.95]:.3g} "
              f"(base {base['rV']:.3g}), {time.time() - t0:.0f} s", flush=True)
        pd.concat(allp, ignore_index=True).to_csv(os.path.join(out_dir, "mc_samples.csv"), index=False)
        pd.DataFrame(summ).to_csv(os.path.join(out_dir, "mc_summary.csv"), index=False)
        pd.DataFrame(sens).to_csv(os.path.join(out_dir, "mc_prcc.csv"), index=False)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 500, sys.argv[2] if len(sys.argv) > 2 else "paper_results")
