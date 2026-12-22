"""Print Tables 13, 16 and 17 of the GMD article as Markdown, from the result files of paper/results/gmd.

    python paper/scripts/article_tables.py [results_dir]        # default: paper/results/gmd

Writes tables_13_16_17.md next to the results. Needs the output of evaluate_observations.py, msh_test.py,
model_tests.py and evaluate_uncertainty.py.
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "results", "gmd")


def s3(x):
    """Three significant digits, without an exponent."""
    if not np.isfinite(x):
        return "–"
    d = 2 - int(np.floor(np.log10(abs(x)))) if x else 2
    return f"{x:.{max(d, 0)}f}"


def s2(x):
    d = 1 - int(np.floor(np.log10(abs(x)))) if x else 1
    return f"{x:.{max(d, 0)}f}"


def md(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
                     + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def share(x):
    return "0 %" if x == 0 else ("< 1 %" if x < 0.005 else f"{100 * x:.0f} %")


def table13(res):
    vt = pd.read_csv(os.path.join(res, "evaluation_volume_ratios.csv"))
    un = pd.read_csv(os.path.join(res, "evaluation_uncertainty.csv"))
    msh = pd.read_csv(os.path.join(res, "msh_consistent_mu.csv"))

    def modes(case, conf):
        d = vt[(vt.case == case) & (vt.configuration == conf)].set_index("mode")
        fr = d.loc["frozen"] if "frozen" in d.index else d.loc["bubble-free"]
        return fr, (d.loc["equilibrium"] if "equilibrium" in d.index else None)

    def interval(case, conf):
        return un[(un.case == case) & (un.reservoir == conf) & (un["mode"] == "frozen")].iloc[0]

    def rng(a, b, f):
        return f(a) if f(a) == f(b) else f"{f(a)}–{f(b)}"

    rows = []
    et = "Etna, 2011-2012 lava fountains"
    for conf, what in (("Lava-fountain source · degassed", "degassed melt, no gas"),
                       ("Lava-fountain source · gas-rich", "ponding magma, 2.6 vol% gas")):
        f, e = modes(et, conf); i = interval(et, conf)
        rows.append(["Etna, lava fountains of 2011–2012", f"{f.rV_obs_lo:.1f}–{f.rV_obs_hi:.1f}", what,
                     rng(f.rV, e.rV if e is not None else f.rV, s3), f"{s3(i.rV_p05)}–{s3(i.rV_p95)}",
                     share(i.within_obs), rng((e if e is not None else f).mu_lo_GPa, f.mu_hi_GPa, s2)])
    k97, k07 = "Kilauea, 1997 east-rift dike", "Kilauea, 2007 Father's Day intrusion"
    for conf, what in (("HMM · McTigue sphere", "HMM sphere, magma of the inclusions, no gas"),
                       ("HMM · McTigue sphere [KIL_SUPPLY]", "HMM sphere, supply magma, 4.4 vol% gas"),
                       ("South Caldera · McTigue sphere", "SC sphere, supply magma, 2.7 vol% gas"),
                       ("South Caldera · sill", "SC crack, supply magma, 2.2 vol% gas")):
        if not len(un[(un.case == k97) & (un.reservoir == conf)]):
            continue
        f, e = modes(k97, conf); g, h = modes(k07, conf); i, j = interval(k97, conf), interval(k07, conf)
        e, h = (e if e is not None else f), (h if h is not None else g)
        rows.append(["Kīlauea, intrusions of 1997 and 2007",
                     f"{f.rV_obs_lo:.1f}–{f.rV_obs_hi:.1f}; {g.rV_obs_lo:.1f}–{g.rV_obs_hi:.1f}", what,
                     rng(f.rV, e.rV, s3), f"{s3(i.rV_p05)}–{s3(i.rV_p95)}",
                     f"{share(i.within_obs)}; {share(j.within_obs)}",
                     f"{rng(e.mu_lo_GPa, f.mu_hi_GPa, s2)}; {rng(h.mu_lo_GPa, g.mu_hi_GPa, s2)}"])
    mc = "Mount St. Helens, to October 2006"
    for magma, conf, what in (("MSH_2004MI", "degassed 2004 melt", "degassed melt, no gas"),
                              ("MSH_EMISSIONS", "emissions budget", "gas-emission budget"),
                              ("MSH_1980MI", "1980 inclusions", "1980 inclusions")):
        i = interval(mc, f"Deflation source · {conf}, 40–50 vol% crystals")
        d = msh[msh.magma == magma]
        gas = magma != "MSH_2004MI"
        a = d[(d.x_c == 0.45)].set_index("mode")
        b = d[d.x_c.isin([0.30, 0.45]) & (d["mode"].isin(["frozen", "equilibrium"] if gas else ["frozen"]))]
        rows.append(["Mount St. Helens, dome of 2004–2006", f"{i.obs_lo:.1f}–{i.obs_hi:.1f}", what + ", 45 vol% crystals",
                     rng(a.loc["frozen", "rV_at_30GPa"], a.loc["equilibrium" if gas else "frozen", "rV_at_30GPa"], s3),
                     f"{s3(i.rV_p05)}–{s3(i.rV_p95)}", share(i.within_obs), rng(b.mu_C_lo.min(), b.mu_C_hi.max(), s2)])
    return md(["Observation", "Observed ratio", "Magma and source", "r_V, frozen–equilibrium", "5–95 % of samples",
               "Samples in the observed range", "μ that reproduces it (GPa)"], rows)


def table16(res):
    g = pd.read_csv(os.path.join(res, "test_real_gas.csv"))
    c = pd.read_csv(os.path.join(res, "test_co2_law.csv")).dropna(subset=["reservoir"])
    c = {(r.volcano, r.reservoir): r for r in c.itertuples()}
    pct = lambda r: "–" if not np.isfinite(r) else f"{100 * (r - 1):+.3g}"            # noqa: E731
    rows = []
    for _, r in g.iterrows():
        q = c.get((r.volcano, r.reservoir))
        q = q if q is not None and np.isfinite(q.P_sat_ratio) else None              # EVo did not converge
        rows.append([r.volcano + ", " + r.reservoir, f"{r.P_MPa:.3g}", f"{r.Z:.2f}", pct(r.phi_real / r.phi_ideal),
                     pct(r.rV_frozen_real / r.rV_frozen_ideal), pct(r.rV_eq_real / r.rV_eq_ideal),
                     pct(q.P_sat_ratio) if q is not None else "–", pct(q.rV_ratio) if q is not None else "–"])
    return md(["Reservoir", "P (MPa)", "Z", "φ, real gas", "r_V, real gas, frozen", "r_V, real gas, equilibrium",
               "P_sat, other CO₂ law", "r_V, other CO₂ law, frozen"], rows)


def table17(res):
    m = pd.read_csv(os.path.join(res, "mc_summary.csv")).set_index(["volcano", "reservoir"])
    p = pd.read_csv(os.path.join(res, "mc_prcc.csv"))
    names = dict(H2O="H₂O", CO2="CO₂", S="S", T="T", fO2="fO₂", beta_liq="β_l", mu="μ", depth="depth", shape="shape")
    rows = []
    for _, r in p.iterrows():
        s = m.loc[(r.volcano, r.reservoir)]
        v = r[list(names)].astype(float).dropna()
        top = v.reindex(v.abs().sort_values(ascending=False).index)[:3]
        rows.append([f"{r.volcano}, {r.reservoir}", s3(s.rV_input), s3(s.rV_p50), f"{s3(s.rV_p05)}–{s3(s.rV_p95)}",
                     s3(s.rVeq_p50), f"{100 * s.saturated:.3g} %",
                     ", ".join(f"{names[k]} {x:.2f}".replace("-", "−") for k, x in top.items()),
                     f"{s.n_ok:.0f}/{s.n:.0f}", f"{s.span_rV_minus_1:.2g}"])
    return md(["Reservoir", "Input r_V", "Median r_V", "5–95 %", "Median r_V, equilibrium", "Saturated samples",
               "Leading partial rank correlations", "Converged samples", "Span of r_V − 1"], rows)


def main(res=DEFAULT):
    text = "\n\n".join(["Table 13", table13(res), "Table 16", table16(res), "Table 17", table17(res)]) + "\n"
    with open(os.path.join(res, "tables_13_16_17.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:2])
