"""Draw Figures 2-5 of the GMD article from the result tables of this repository.

    python paper/scripts/plot_figures.py [results_folder] [figures_folder]

Defaults: paper/results (with paper/results/gmd for the validation tables) and paper/figures. Writes
gmd_fig2_degassing_paths.png, gmd_fig3_validation.png, gmd_fig4_numerical_verification.png and
gmd_fig5_uncertainty_sensitivity.png. Only NumPy, pandas and Matplotlib are needed.
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                     # noqa: E402
import matplotlib.ticker as mt                      # noqa: E402
import numpy as np                                  # noqa: E402
import pandas as pd                                 # noqa: E402
from matplotlib.colors import TwoSlopeNorm          # noqa: E402
from matplotlib.lines import Line2D                 # noqa: E402
from matplotlib.patches import Patch                # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VOLS = ["La Fossa", "Etna", "Campi Flegrei", "Kīlauea", "Mount St. Helens"]


def style(sizes=(9, 8, 7)):
    """Font-size ladder (titles and labels / legends / ticks), open frame, outward ticks, 400-dpi tight saving."""
    base, secondary, tick = sizes
    plt.rcParams.update({
        "font.family": "sans-serif", "font.size": base, "axes.labelsize": base, "axes.titlesize": base,
        "legend.fontsize": secondary, "xtick.labelsize": tick, "ytick.labelsize": tick,
        "axes.linewidth": 0.6, "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.size": 3, "ytick.major.size": 3, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": True, "axes.spines.bottom": True,
        "axes.grid": False, "legend.frameon": False, "figure.dpi": 200, "savefig.dpi": 400, "savefig.bbox": "tight",
        "axes.titleweight": "normal", "axes.titlelocation": "left", "axes.labelweight": "normal",
        "lines.linewidth": 1.5, "patch.linewidth": 0.6, "pdf.fonttype": 42, "ps.fonttype": 42,
    })


def panel_letter(ax, letter, dx=-0.18, dy=1.02):
    ax.text(dx, dy, letter, transform=ax.transAxes, fontweight="bold", fontsize=plt.rcParams["font.size"] + 1,
            va="bottom", ha="left")


# --------------------------------------------------------------------------------------- Figure 2: EVo paths
def fig2(res, out):
    style((9, 8, 7))
    paths = pd.read_csv(os.path.join(res, "degassing_paths_thinned.csv"))
    base = pd.read_csv(os.path.join(res, "base_results_all_reservoirs.csv"))
    label = {"RHYOLITE": "rhyolite", "TRACHYTE": "trachyte", "LATITE": "latite", "SHOSHONITE": "shoshonite",
             "ETNA_PRIMITIVE": "primitive", "ETNA_PONDING": "ponding", "ETNA_DEGASSED": "degassed",
             "CF_TRACHYTE": "trachyte", "CF_TRACHYBASALT": "trachybasalt",
             "KIL_STORED": "stored", "KIL_SUPPLY": "supply", "KIL_PRIMARY": "primary",
             "MSH_EMISSIONS": "emission budget", "MSH_1980MI": "1980 inclusions", "MSH_2004MI": "2004 degassed"}
    sty = ["-", "--", "-.", ":"]
    cmap = plt.get_cmap("viridis")
    fmt = mt.FuncFormatter(lambda v, _: f"{v:g}")
    pmin, pmax = 5, 700
    fig, axes = plt.subplots(2, 5, figsize=(7.2, 5.0), sharex=True,
                             gridspec_kw=dict(hspace=0.12, wspace=0.10, height_ratios=[1.25, 1]))
    for j, v in enumerate(VOLS):
        a1, a2 = axes[0, j], axes[1, j]
        d = paths[paths.volcano == v]
        mags = list(dict.fromkeys(d.magma))
        cols = {m: cmap(0.1 + 0.75 * i / max(1, len(mags) - 1)) for i, m in enumerate(mags)}
        for i, m in enumerate(mags):
            dm = d[d.magma == m].sort_values("P_MPa", ascending=False)
            dm = dm[dm.phi > 0]
            a1.plot(dm.P_MPa, dm.phi, sty[i % 4], color=cols[m], lw=1.3)
            a2.plot(dm.P_MPa, dm.XCO2, sty[i % 4], color=cols[m], lw=1.3, label=label[m])
        b = base[base.volcano == v].drop_duplicates(["chamber", "P_MPa"])
        for _, r in b.iterrows():
            if r.phi > 0:
                a1.plot(r.P_MPa, r.phi, "o", ms=4, mfc=cols[r.chamber], mec="k", mew=0.6, zorder=5)
            else:
                a1.plot(r.P_MPa, 1e-4, "^", ms=4, mfc="white", mec=cols[r.chamber], mew=1.0, zorder=5)
        a1.set_xscale("log"); a1.set_yscale("log")
        a1.set_xlim(pmax, pmin); a1.set_ylim(6e-5, 1.6)
        a2.set_ylim(-0.04, 1.04)
        a1.set_title(v, fontsize=9)
        a2.legend(loc="upper left", bbox_to_anchor=(-0.02, -0.42), fontsize=7, handlelength=2.0, borderaxespad=0.0,
                  labelspacing=0.25)
        a2.xaxis.set_major_formatter(fmt)
        a2.set_xticks([10, 100, 500]); a2.xaxis.set_minor_formatter(mt.FuncFormatter(lambda v, _: ""))
        if j > 0:
            a1.tick_params(labelleft=False); a2.tick_params(labelleft=False)
    axes[0, 0].set_ylabel("Gas volume fraction φ")
    axes[1, 0].set_ylabel("CO₂ mole fraction\nin the gas")
    fig.subplots_adjust(bottom=0.27)
    pos = axes[1, 2].get_position()
    fig.text(0.5 * (axes[1, 0].get_position().x0 + axes[1, 4].get_position().x1), pos.y0 - 0.075,
             "Pressure (MPa), decompression to the right", ha="center", fontsize=8)
    panel_letter(axes[0, 0], "a", dx=-0.42); panel_letter(axes[1, 0], "b", dx=-0.42)
    path = os.path.join(out, "gmd_fig2_degassing_paths.png")
    fig.savefig(path)
    plt.close(fig)
    return path


# ------------------------------------------------------------------------------------- Figure 3: validation
def fig3(res, out):
    style((8, 7, 7))
    gmd = os.path.join(res, "gmd")
    vt = pd.read_csv(os.path.join(gmd, "validation_volume_ratios.csv"))
    psat = pd.read_csv(os.path.join(gmd, "validation_psat.csv"))
    msh = pd.read_csv(os.path.join(res, "msh_consistent_mu.csv"))
    mo = pd.read_csv(os.path.join(res, "msh_observed_ratios.csv")).set_index("window")
    grey, dark, acc = "#B8B8B8", "#4D4D4D", "#1F5FA8"

    def g(case, conf, mode):
        return vt[(vt.case == case) & (vt.configuration == conf) & (vt["mode"] == mode)].iloc[0]

    c_cf, c_et, c_k97, c_k07 = ("Campi Flegrei, 2007-2023 unrest", "Etna, 2011-2012 lava fountains",
                                "Kilauea, 1997 east-rift dike", "Kilauea, 2007 Father's Day intrusion")
    rows = []

    def add(lab_, group, case, conf, gas):
        fr = g(case, conf, "frozen" if gas else "bubble-free")
        eq = g(case, conf, "equilibrium") if gas else None
        rows.append(dict(label=lab_, group=group, obs=(fr.rV_obs_lo, fr.rV_obs_central, fr.rV_obs_hi),
                         rv_fr=fr.rV_preset, rv_eq=(eq.rV_preset if eq is not None else np.nan),
                         muf=(fr.mu_consistent_lo_GPa, fr.mu_consistent_hi_GPa),
                         mue=((eq.mu_consistent_lo_GPa, eq.mu_consistent_hi_GPa) if eq is not None else None),
                         mu_in=fr.mu_preset_GPa))

    add("equant source", "Campi Flegrei 2007–2023", c_cf, "SPHERE at 3.9 km (same magma and V0)", True)
    add("2-km crack", "Campi Flegrei 2007–2023", c_cf, "2018–23 shallow source · sill", True)
    add("degassed, bubble-free", "Etna 2011–2012", c_et, "Lava-fountain source · degassed", False)
    add("ponding magma, gas-rich", "Etna 2011–2012", c_et, "Lava-fountain source · gas-rich", True)
    for case, grp in ((c_k97, "Kīlauea 1997"), (c_k07, "Kīlauea 2007")):
        add("SC sphere, supply, gas", grp, case, "South Caldera · McTigue sphere", True)
        add("HMM spheroid, stored", grp, case, "HMM · prolate spheroid", False)
    oc = mo.loc["C"]
    for magma, lab_, gas in (("MSH_EMISSIONS", "45 % crystals, emission budget", True),
                             ("MSH_2004MI", "45 % crystals, degassed melt", False)):
        f = msh[(msh.magma == magma) & (msh.x_c == 0.45) & (msh["mode"] == "frozen")].iloc[0]
        e = msh[(msh.magma == magma) & (msh.x_c == 0.45) & (msh["mode"] == "equilibrium")].iloc[0]
        rows.append(dict(label=lab_, group="Mount St. Helens 2004–06", obs=(oc.rV_obs_lo, oc.rV_obs_central, oc.rV_obs_hi),
                         rv_fr=f.rV_at_30GPa, rv_eq=(e.rV_at_30GPa if gas else np.nan), muf=(f.mu_C_lo, f.mu_C_hi),
                         mue=((e.mu_C_lo, e.mu_C_hi) if gas else None), mu_in=30.0))
    R = pd.DataFrame(rows)
    R["rv_eq"] = pd.to_numeric(R["rv_eq"], errors="coerce").astype(float)
    ys, heads, yy = [], {}, 0.0                    # a header line above each group, then its rows
    for grp in R.group.unique():
        heads[grp] = yy; yy += 0.95
        for _ in range((R.group == grp).sum()):
            ys.append(yy); yy += 1.0
        yy += 0.35
    R["y"] = ys
    names = {"RHYOLITE": "La Fossa rhyolite", "ETNA_PRIMITIVE": "Etna primitive", "ETNA_PONDING": "Etna ponding",
             "ETNA_DEGASSED": "Etna degassed", "CF_TRACHYTE": "Campi Flegrei trachyte",
             "CF_TRACHYBASALT": "Campi Flegrei trachybasalt", "KIL_STORED": "Kīlauea stored",
             "MSH_2004MI": "Mount St. Helens 2004–06 melt"}
    fig = plt.figure(figsize=(7.2, 7.9))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.6, 1.0], width_ratios=[1.0, 1.0], hspace=0.34, wspace=0.07,
                          left=0.235, right=0.985, top=0.905, bottom=0.065)
    axA = fig.add_subplot(gs[0, 0]); axB = fig.add_subplot(gs[0, 1], sharey=axA); axC = fig.add_subplot(gs[1, :])
    for grp, sub in R.groupby("group", sort=False):
        lo, c, hi = sub.obs.iloc[0]
        y0, y1 = sub["y"].min() - 0.42, sub["y"].max() + 0.42
        axA.fill_betweenx([y0, y1], lo, hi if hi > lo else lo * 1.015, color=grey, alpha=0.55, lw=0, zorder=1)
        axA.plot([c, c], [y0, y1], color=dark, lw=1.0, zorder=2)
        for ax in (axA, axB):
            ax.axhline(heads[grp] - 0.15, color="#E6E6E6", lw=0.6, zorder=0)
        axA.text(-0.03, heads[grp] + 0.1, grp, transform=axA.get_yaxis_transform(), ha="right", va="center",
                 fontsize=7, fontweight="bold")
    for _, r in R.iterrows():
        axA.plot(r["rv_fr"], r["y"], "o", ms=5.2, color=acc, zorder=4)
        if pd.notna(r["rv_eq"]):
            axA.plot(r["rv_eq"], r["y"], "^", ms=5.4, mfc="white", mec=acc, mew=1.1, zorder=4)
    axA.set_xscale("log"); axA.set_xlim(0.9, 40)
    axA.set_xticks([1, 2, 5, 10, 20]); axA.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, p: f"{v:g}"))
    axA.xaxis.set_minor_formatter(mt.NullFormatter())
    axA.set_xlabel("Volume ratio (erupted or intruded / geodetic)")
    axA.set_yticks(R["y"]); axA.set_yticklabels(R["label"]); axA.set_ylim(R["y"].max() + 0.7, -0.4)
    axA.set_title("Observed ratio and r_V of the chain", loc="left")
    for _, r in R.iterrows():
        lo, hi = r["muf"]
        if hi / lo > 1.0001:
            axB.plot([lo, hi], [r["y"] - 0.12] * 2, color=acc, lw=3.2, solid_capstyle="butt", zorder=3)
        else:
            axB.plot(lo, r["y"] - 0.12, "o", color=acc, ms=4.5, zorder=3)
        mue = r["mue"]
        if isinstance(mue, tuple):
            lo2, hi2 = mue
            if hi2 / lo2 > 1.0001:
                axB.plot([lo2, hi2], [r["y"] + 0.18] * 2, color=acc, lw=1.2, zorder=3)
                for xv in (lo2, hi2):
                    axB.plot([xv, xv], [r["y"] + 0.06, r["y"] + 0.30], color=acc, lw=1.0, zorder=3)
            else:
                axB.plot(lo2, r["y"] + 0.18, "^", mfc="white", mec=acc, ms=4.5, zorder=3)
        axB.plot(r["mu_in"], r["y"], "D", ms=4.2, color=dark, zorder=4)
    axB.set_xscale("log"); axB.set_xlim(0.05, 3000)
    axB.set_xticks([0.1, 1, 10, 100, 1000]); axB.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, p: f"{v:g}"))
    axB.xaxis.set_minor_formatter(mt.NullFormatter())
    axB.set_xlabel("Shear modulus μ (GPa)")
    plt.setp(axB.get_yticklabels(), visible=False); axB.tick_params(axis="y", length=0)
    axB.set_title("Shear modulus that reproduces it", loc="left", pad=4)
    fig.legend(handles=[Patch(color=grey, alpha=0.55, label="observed range"),
                        Line2D([], [], color=dark, lw=1, label="observed median"),
                        Line2D([], [], ls="", marker="o", color=acc, ms=5, label="chain, frozen gas"),
                        Line2D([], [], ls="", marker="^", mfc="white", mec=acc, ms=5, label="chain, equilibrium"),
                        Line2D([], [], ls="", marker="D", color=dark, ms=4, label="input μ")],
               loc="upper center", bbox_to_anchor=(0.6, 0.995), ncol=5, fontsize=7, frameon=False, handlelength=1.4,
               columnspacing=1.2)
    for i, (_, p) in enumerate(psat.iterrows()):
        lo, hi = p.published_lo_MPa, p.published_hi_MPa
        if hi > lo:
            axC.plot([lo, hi], [i, i], color=grey, lw=5.5, solid_capstyle="butt", zorder=1)
        else:
            axC.plot(lo, i, "s", color=grey, ms=6, zorder=1)
        axC.plot(p.P_sat_EVo_MPa, i, "o", color=acc, ms=5, zorder=3)
    axC.set_yticks(range(len(psat))); axC.set_yticklabels([names[m] for m in psat.magma])
    axC.set_ylim(len(psat) - 0.4, -0.6)
    axC.set_xlim(0, 450); axC.set_xlabel("Pressure (MPa)")
    axC.set_title("EVo saturation pressure (blue) and inclusion entrapment pressures (grey)", loc="left")
    panel_letter(axA, "a", dx=-0.60, dy=1.01); panel_letter(axB, "b", dx=-0.08, dy=1.01)
    panel_letter(axC, "c", dx=-0.28, dy=1.03)
    path = os.path.join(out, "gmd_fig3_validation.png")
    fig.savefig(path, dpi=400)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------- Figure 4: numerical checks
def fig4(res, out):
    style((9, 8, 7))
    pc = pd.read_csv(os.path.join(res, "verify_penny_quadrature.csv"))
    psl = pd.read_csv(os.path.join(res, "verify_point_source_limits.csv"))
    stp = pd.read_csv(os.path.join(res, "verify_evo_step.csv"))
    pq = pc[pc.rule != "dMODELS 82"].copy()
    pq["panels"] = pq.nodes // 8
    agg = pq.groupby(["h", "panels"]).rel_err.max().reset_index()
    agg["rel_err_plot"] = agg.rel_err.clip(lower=1e-17)
    mc_ = psl[psl.test == "McTigue/Mogi"]; yg = psl[psl.test.str.startswith("Yang")]
    hcols = plt.get_cmap("viridis")(np.linspace(0.05, 0.85, agg.h.nunique()))
    mk_short = {"RHYOLITE": "LF", "ETNA_PRIMITIVE": "Et1", "ETNA_PONDING": "Et2", "CF_TRACHYTE": "CF",
                "KIL_SUPPLY": "Ki", "MSH_EMISSIONS": "MSH"}
    mcols = plt.get_cmap("viridis")(np.linspace(0.05, 0.85, stp.magma.nunique()))
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.45), gridspec_kw=dict(wspace=0.58))
    a = axs[0]
    for c, (h, d) in zip(hcols, agg.groupby("h")):
        a.plot(d.panels * 8, d.rel_err_plot, "-o", ms=2.5, lw=1.1, color=c, label=f"{h:g}")
    a.axvline(2400, color="#6B6B6B", lw=0.8, ls=":")
    a.set_xscale("log"); a.set_yscale("log"); a.set_ylim(3e-18, 1)
    a.set_xticks([1e3, 1e4]); a.set_yticks([1e-16, 1e-12, 1e-8, 1e-4, 1])
    a.set_xlabel("Quadrature nodes"); a.set_ylabel("Max. relative error of u$_z$")
    a.set_title("Crack quadrature", loc="left")
    a.legend(title="depth/\nradius", fontsize=7, title_fontsize=7, loc="center right", handlelength=1.0,
             labelspacing=0.12, borderaxespad=0.1)
    a = axs[1]
    a.loglog(mc_.x, mc_.ratio - 1, "o-", ms=3, color="#0072B2", lw=1.1, zorder=3)
    xx = np.array([0.02, 0.6]); a.loglog(xx, 0.3 * xx ** 3, ":", color="#6B6B6B", lw=1)
    a.text(0.12, 1.5e-4, "∝ (a/d)$^3$", fontsize=7, color="#4D4D4D")
    a.set_xticks([0.02, 0.1, 0.5])
    a.set_xlabel("Radius/depth a/d"); a.set_ylabel("u$_z$(McTigue)/u$_z$(Mogi) − 1")
    a.set_title("McTigue → Mogi", loc="left")
    a = axs[2]
    a.plot(yg.x, yg.ratio, "o-", ms=3, color="#D55E00", lw=1.1)
    a.axhline(1, color="#6B6B6B", lw=0.8, ls=":")
    a.set_xlabel("Aspect ratio b/a"); a.set_ylabel("u$_z$(Yang)/u$_z$(Mogi)")
    a.set_title("Yang → Mogi", loc="left"); a.set_ylim(0, 1.08)
    a = axs[3]
    for c, (m, d) in zip(mcols, stp.groupby("magma", sort=False)):
        d = d[d.DP_MAX_bar > 1]
        a.plot(d.DP_MAX_bar, d.phi_rel_dev.clip(lower=1e-17), "o", ms=3.5, color=c, label=mk_short[m])
    a.set_xscale("log"); a.set_yscale("log"); a.set_ylim(3e-18, 1e-10)
    a.set_xticks([2, 5, 10, 20, 50]); a.set_yticks([1e-16, 1e-14, 1e-12, 1e-10])
    a.set_xlabel("EVo step DP$_{max}$ (bar)"); a.set_ylabel("|Δφ/φ| vs 1-bar step")
    a.set_title("EVo step size", loc="left")
    a.legend(fontsize=7, loc="upper left", ncol=2, handletextpad=0.2, columnspacing=0.6, labelspacing=0.15)
    for i, a in enumerate(axs):
        a.xaxis.set_minor_formatter(mt.NullFormatter())
        if a.get_xscale() == "log":
            a.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:g}"))
        panel_letter(a, "abcd"[i], dx=-0.36, dy=1.12)
    path = os.path.join(out, "gmd_fig4_numerical_verification.png")
    fig.savefig(path)
    plt.close(fig)
    return path


# --------------------------------------------------------------------------------- Figure 5: Monte Carlo
def fig5(res, out):
    style((9, 8, 7))
    inp = ["H2O", "CO2", "S", "T", "fO2", "beta_liq", "mu", "depth", "shape"]
    inpn = ["H₂O", "CO₂", "S", "T", "fO₂", "β$_l$", "μ", "depth", "shape"]
    casen = {"2021 source · Yang": "La Fossa 2021 spheroid", "Recharge source · McTigue": "Etna recharge",
             "Lava-fountain source · gas-rich": "Etna fountain, gas-rich",
             "1982–84 source · spheroid": "Campi Flegrei 1982–84", "Deep sill-like reservoir": "Campi Flegrei deep sill",
             "HMM · prolate spheroid": "Kīlauea HMM", "South Caldera · McTigue sphere": "Kīlauea South Caldera",
             "Deflation source · emissions budget": "St. Helens, gas-emission",
             "Deflation source · degassed 2004 melt": "St. Helens, degassed"}
    vcol = {"La Fossa": "#E69F00", "Etna": "#D55E00", "Campi Flegrei": "#0072B2", "Kīlauea": "#009E73",
            "Mount St. Helens": "#CC79A7"}
    pr = pd.read_csv(os.path.join(res, "mc_prcc.csv"))
    ms = pd.read_csv(os.path.join(res, "mc_summary.csv"))
    M = pr[inp].to_numpy(dtype=float)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.5), gridspec_kw=dict(width_ratios=[0.8, 1.2], wspace=0.05))
    y = np.arange(len(ms))[::-1]
    for i, r in enumerate(ms.itertuples()):
        c = vcol[r.volcano]
        ax1.plot([r.rV_p05, r.rV_p95], [y[i], y[i]], color=c, lw=1.4, solid_capstyle="butt")
        ax1.plot([r.rV_p25, r.rV_p75], [y[i], y[i]], color=c, lw=4.0, solid_capstyle="butt")
        ax1.plot(r.rV_p50, y[i], "|", color="k", ms=9, mew=1.4)
        ax1.plot(r.rV_base, y[i], "D", ms=4, mfc="white", mec="k", mew=0.8, zorder=5)
    ax1.set_xscale("log"); ax1.set_yticks(y); ax1.set_yticklabels([casen[n] for n in ms.reservoir])
    ax1.xaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:g}")); ax1.xaxis.set_minor_formatter(mt.NullFormatter())
    ax1.set_xticks([1, 2, 5, 10, 20, 50]); ax1.set_xlim(0.9, 60); ax1.set_ylim(-0.6, len(ms) - 0.4)
    ax1.set_xlabel("r$_V$ (frozen gas)")
    ax1.set_title("Gas widens the spread of r$_V$", loc="left")
    im = ax2.imshow(M, cmap="RdBu_r", norm=TwoSlopeNorm(vmin=-1, vcenter=0, vmax=1), aspect="auto",
                    extent=(-0.5, len(inp) - 0.5, -0.5, len(ms) - 0.5))
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M[i, j]
            ax2.text(j, len(ms) - 1 - i, f"{v:.2f}" if np.isfinite(v) else "—", ha="center", va="center", fontsize=7,
                     color=("white" if np.isfinite(v) and abs(v) > 0.6 else ("black" if np.isfinite(v) else "#6B6B6B")))
    ax2.set_xticks(range(len(inp))); ax2.set_xticklabels(inpn, fontsize=7)
    ax2.set_yticks([]); ax2.tick_params(axis="x", length=0)
    for s in ax2.spines.values():
        s.set_visible(False)
    ax2.set_title("μ controls r$_V$ in every reservoir", loc="left")
    cb = fig.colorbar(im, ax=ax2, pad=0.02, fraction=0.05); cb.set_label("PRCC with ln r$_V$")
    cb.set_ticks([-1, -0.5, 0, 0.5, 1])
    fig.subplots_adjust(left=0.225, right=0.925, bottom=0.12, top=0.89)
    panel_letter(ax1, "a", dx=-0.66, dy=1.08); panel_letter(ax2, "b", dx=-0.02, dy=1.08)
    path = os.path.join(out, "gmd_fig5_uncertainty_sensitivity.png")
    fig.savefig(path)
    plt.close(fig)
    return path


def main(res=None, out=None):
    res = res or os.path.join(ROOT, "paper", "results")
    out = out or os.path.join(ROOT, "paper", "figures")
    os.makedirs(out, exist_ok=True)
    for f in (fig2, fig3, fig4, fig5):
        print("wrote", f(res, out))


if __name__ == "__main__":
    main(*sys.argv[1:3])
