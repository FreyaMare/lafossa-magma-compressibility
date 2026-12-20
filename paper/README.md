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
