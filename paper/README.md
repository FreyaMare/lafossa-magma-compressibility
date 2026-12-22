# Five-volcano comparison: scripts, results and figures

Material of the article *Magma compressibility and the geodetic visibility of magma recharge: thermodynamically
coupled models for La Fossa, Campi Flegrei, Etna, Kīlauea and Mount St. Helens* (F. Mohammadian).

Every number comes from the code of this repository: the scripts run the any-volcano notebook
(`notebooks/Magma_Compressibility_Uplift_AnyVolcano.ipynb`) cell by cell through the headless runner of the
Windows app (`windows_app/magma_uplift/runner.py`), so the results are those of the notebook and of the app.

## Contents

| Path | What it is |
|---|---|
| `scripts/fivevolc.py` | Helpers: run a ready-made volcano, extract EVo closed-system degassing paths, r_V against depth, the Monte Carlo sampler and partial rank correlations, and the numerical checks (crack quadrature, point-source limits, EVo step size). |
| `scripts/run_mc.py` | Monte Carlo propagation of input uncertainty to r_V (Latin hypercube, 500 samples, nine reservoirs). |
| `scripts/msh_test.py` | Mount St. Helens test (Section 5.3, Table 7, Figure 7): observed erupted/geodetic ratios, predicted r_V with 0, 30 and 45 % crystals, and the shear modulus that reproduces the observations (closed form). |
| `results/base_results_all_reservoirs.csv` | The chain for all 30 reservoirs of the five volcanoes (P, φ, β_m, β_c, r_V, ΔV_c, uplift). |
| `results/degassing_paths_thinned.csv` | EVo paths of the 15 magmas from saturation to 5 MPa (every path thinned to at most 400 rows). |
| `results/degassing_paths_summary.csv` | Saturation pressure, steps, run time and H, C, S mass-balance closure of every path. |
| `results/rV_vs_depth_sphere.csv` | β_m and r_V of a spherical reservoir against depth (Figure 3). |
| `results/detectability_1cm.csv`, `results/table4_base_results.md` | Uplift per 10⁶ m³ and the recharge volume for 1 cm of uplift (Table 4). |
| `results/mc_samples.csv`, `results/mc_summary.csv`, `results/mc_prcc.csv` | Monte Carlo samples, percentiles and sensitivities. |
| `results/verify_*.csv`, `results/app_*_result.txt` | Numerical verification and the app's self-test and regression check. |
| `results/benchmark_ditraglia2023.csv` | The 2021 La Fossa spheroid against Di Traglia et al. (2023). |
| `results/msh_*.csv` | Mount St. Helens: observed erupted/geodetic ratios and predicted r_V against shear modulus. |
| `results/test_without_co2.csv` | The Etna primitive and ponding magmas and the Kīlauea supply magma with 1 ppm CO₂: saturation pressure and gas fraction at their reservoir pressures (Section 6.1). |
| `results/appendixB_compositions.md` | Melt compositions of the 15 magmas as entered in the notebook (Appendix B). |
| `figures/` | Figures 2–7 of the article (Figure 1 is a diagram in the article itself). |

## Reproducing

```bash
pip install numpy scipy pandas matplotlib pydantic pyyaml
python paper/scripts/run_mc.py 500 paper_results          # Monte Carlo (about 25 min on two cores)
python paper/scripts/msh_test.py paper_results            # Mount St. Helens test (a few seconds)
```

```python
import sys; sys.path.insert(0, "paper/scripts")
import fivevolc as fv
nb = fv.notebook()
base, seconds = fv.base_results(nb)                      # all 30 reservoirs
MAG, ROWS, PHYS = fv.volcano_inputs(nb, "Mount St. Helens")
path, state = fv.magma_path(nb, "MSH_EMISSIONS", P_low=5.0)

# the CO2-removal test of Section 6.1
import copy
MAG, ROWS, PHYS = fv.volcano_inputs(nb, "Etna")
m = copy.deepcopy(nb.ns["MAGMA"]["ETNA_PRIMITIVE"]); m.update(name="noCO2", CO2_wt=1e-4)
nb.ns["MAGMA"]["noCO2"] = m
nb.ns["run_evo_state"]("noCO2", 232.1046)["P_sat_MPa"]    # about 108 MPa: no gas at 232 MPa without CO2
```

The figures were drawn from these tables with matplotlib.

## Article for Geoscientific Model Development: both codes, the La Fossa thesis and four volcanoes

Material of the article *From volatile budget to surface uplift: lafossa-magma-compressibility v1.1.0 and the Volcano
Compressibility Agent v1.0.0, applied to La Fossa (Vulcano, Italy) and evaluated at four volcanoes* (F. Mohammadian).
Its results are in `results/gmd/`. The degassing paths, the numerical verification and the older tables above are
shared with the earlier article; the two differ in the equilibrium limit of the magma compressibility. The files
directly in `results/` use d ln ρ_bulk/dP of EVo's path as it is (`beta_m_evo_effective`, the thesis definition), those in
`results/gmd/` the corrected limit of version 1.1.0 (`beta_m_equilibrium`, see `docs/METHODS.md`, section 3). Frozen-gas
values are identical in both.

| Path | What it is |
|---|---|
| `scripts/agent_lafossa.py` | Runs the chain of the Volcano Compressibility Agent on its thesis dataset (no research stage, no API key), checks r_V and the uplift against the values printed in the thesis, and writes the thesis tables (Section 3, Table 4). |
| `scripts/code_agreement.py` | Compares the two codes: La Fossa (13 thesis configurations) and Campi Flegrei and Kīlauea (7 reservoirs) (Section 5.2). |
| `scripts/evaluate_observations.py` | Observed volume ratios and the 2018 magma compressibility of Kīlauea against the chain, with the shear modulus that reproduces each ratio; EVo saturation pressures against published entrapment pressures; the half-space against the finite-element model, and the magma volume, at Campi Flegrei (Section 4, Tables 13 and 14). |
| `scripts/msh_test.py` | Mount St. Helens with 0, 30 and 45 vol% crystals (Section 4.5). |
| `scripts/model_tests.py` | Tests of the equilibrium limit, of ideal-gas against real-gas volumes, of EVo's alternative CO₂ solubility law and of the major elements (Sections 2.1, 4.4 and 5.3, Table 16). |
| `scripts/evaluate_uncertainty.py` | Monte Carlo propagation for fourteen reservoirs (500 Latin-hypercube samples each) and the share of samples inside each observed range (Sections 4.6 and 5.3, Tables 13 and 17). |
| `scripts/plot_figures.py` | Figures 2–5 from the result tables (Figure 1 is a diagram in the article). |
| `scripts/article_tables.py` | Prints Tables 13, 16 and 17 from the result files (`results/gmd/tables_13_16_17.md`). |
| `results/gmd/base_results.csv` | The chain for all 30 reservoirs, with both equilibrium columns. |
| `results/gmd/` | Output of the scripts: `evaluation_*`, `mc_*`, `msh_*`, `test_*`, `code_agreement_*`, `lafossa_thesis_*`. |
| `figures/gmd_fig2_degassing_paths.png` … `figures/gmd_fig5_uncertainty_sensitivity.png` | Figures 2–5 of the article. |

Reproducing, from the root of this repository, with the agent and EVo at the thesis commit next to it:

```bash
git clone https://github.com/FreyaMare/volcano-compressibility-agent ../volcano-compressibility-agent
git clone https://github.com/pipliggins/EVo ../EVo && git -C ../EVo checkout 2487939
pip install numpy scipy pandas matplotlib pydantic pyyaml "ruamel.yaml" mpmath dmodelspy==0.2 CoolProp
python paper/scripts/agent_lafossa.py paper/results/gmd           # about 4 s
python paper/scripts/code_agreement.py paper/results/gmd          # about 20 s
python paper/scripts/msh_test.py paper/results/gmd                # about 1 s
python paper/scripts/evaluate_observations.py paper/results/gmd   # about 10 s
python paper/scripts/model_tests.py paper/results/gmd             # about 4 min
python paper/scripts/evaluate_uncertainty.py run paper/results/gmd 500       # about 2 h on one core
python paper/scripts/evaluate_uncertainty.py summary paper/results/gmd
python paper/scripts/article_tables.py paper/results/gmd          # about 1 s
python paper/scripts/plot_figures.py                              # about 4 s
```

`evaluate_uncertainty.py run` takes case numbers as further arguments, so that the two slow ones (6 and 13, the CO₂-rich
supply magma of Kīlauea) can run in separate processes. CoolProp is only used to check the compressibility
factors of H₂O and CO₂. Other locations of the agent and EVo can be given with the environment variables
`VOLCANO_AGENT_DIR` and `VOLCANO_AGENT_EVO_DIR`. `base_results.csv` is written by
`fivevolc.base_results(fivevolc.notebook())[0].to_csv(...)`.
