# Changelog

## [1.1.0] — 2026-12-20
### Added
- Mount St. Helens (USA) as a fifth ready-made volcano of the any-volcano notebook and the Windows app: the stored
  rhyolitic melt of the 2004–2008 dacite with three volatile budgets (2004–05 gas emissions, May 1980 melt
  inclusions, degassed 2004–06 melt), the GPS deflation spheroid, the onset point source and the deep chamber of a
  physics-based inversion, with the source of every value (cell 10 and `docs/DATA_SOURCES.md`, section 7).
- `paper/`: scripts, results and figures of the five-volcano comparison (base runs, EVo degassing paths, Monte Carlo
  uncertainty with partial rank correlations, numerical verification, the Mount St. Helens test of r_V).
- Windows app 1.1.0: the full check (`--check-all`) covers the five ready-made volcanoes.
- `beta_m_equilibrium`: the equilibrium limit of the magma compressibility with the β_liquid of the magma table, in the
  results table, the note under steps 3–5 and the EVo calculator of the any-volcano notebook and the Windows app.

### Fixed
- The equilibrium limit was taken as d ln ρ_bulk/dP of EVo's path. That derivative holds the compression of EVo's own
  melt (5.7–8.3 × 10⁻¹¹ Pa⁻¹ at fixed composition), which is stiffer than the β_liquid of the magma tables, so at depth
  the "upper bound" could fall below the frozen value (Etna recharge source: r_V 4.8 against 5.4). It is now exchanged
  for β_liquid, and the bulk density is computed from EVo's gas mass and volume fractions (Etna: 6.5). The thesis
  values do not change: the frozen results are untouched, `beta_m_evo_effective` keeps the old definition, and the
  equilibrium r_V of the 2021 La Fossa source goes from 42.3 to 42.4.

## [Windows app 1.0.1] — 2026-10-27
### Added
- `windows_app/`: Windows desktop edition of the any-volcano notebook (PySide6), with installer and portable
  version. It runs the notebook's cells verbatim, so its results are identical; fill-in tables with Excel copy and
  paste, ready-made volcanoes, project files, Excel and HTML export, uplift map, EVo calculator, a user guide for
  first-time users, and self-tests (`--selftest`, `--check-all`).
- `notebooks/Magma_Compressibility_Uplift_AnyVolcano.ipynb`: the chain for any volcano, any number of magmas and
  reservoirs, all source shapes, EVo modes, redox options and fugacities; EVo 1.1.0 and dmodelspy 0.2 embedded;
  ready-made inputs for Etna, Campi Flegrei and Kīlauea.
- `docs/Input_data_Etna_CampiFlegrei_Kilauea.pdf`: every input value of the ready-made volcanoes with its source.
- `.github/workflows/windows-app.yml`: builds the app on Windows, installs it, tests the installed program and
  drafts a release with the installer.

## [1.0.0] — 2026-09-22
First public release, accompanying the MSc thesis.

### Added
- Complete seven-step chain (depth → pressure → EVo gas state → β_m → β_c → r_V → ΔV_c → uplift) for the 13 configurations of the FREYA scheme.
- All results displayed on the notebook page: input tables, reservoir states, gas speciation and fugacities, compressibilities, r_V, volume changes, the five completed scheme tables, shape (depth) diagnostic, inverse detectability analysis with admissibility screen, thin-crack consistency check, validation against Di Traglia et al. (2023), three figures and the complete results table.
- Lever defaults set to the published/measured values (Scenario A).
- EVo pinned to commit `2487939` (v1.1.0) for reproducibility.
- Automated test that executes the notebook and checks r_V and uplift against the reference values.

### Fixed
- EVo stops with a bare `exit()`, which is undefined inside Jupyter/Colab kernels. The resulting `NameError` made earlier versions silently fall back to the analytical solubility model for undersaturated reservoirs, so saturation pressures were not reported (uplift values were unaffected because φ = 0 in both cases). Every EVo module now receives an `exit()` that raises `SystemExit`, and EVo is used for all configurations.
- NumPy ≥ 2 compatibility of `dmodelspy` (Gauss–Legendre nodes; point-wise crack displacement kernel).
- Lever defaults of earlier drafts (e.g. aspect 0.5, dip 80°, μ 20/2 GPa, H₂O 2–3 wt%) replaced by the published values.

### Removed
- Word, Excel and CSV outputs (everything is now shown on the page).
