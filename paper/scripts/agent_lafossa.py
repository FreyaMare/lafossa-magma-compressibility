"""Reproduce the La Fossa thesis results with the Volcano Compressibility Agent (GMD article, Section 3 and Table 4).

The agent's chain is run on its thesis dataset (volcano_agent/reference/lafossa.json) without the research
stage, so no API key is needed. r_V and the uplift above each source are checked against the values printed
in the thesis (the regression values of the agent's tests/test_lafossa_regression.py), and the result tables
of the thesis analysis are written.

    python paper/scripts/agent_lafossa.py [output_folder]          # default: paper/results/gmd

Environment variables:
    VOLCANO_AGENT_DIR      the volcano-compressibility-agent repository (default: ../volcano-compressibility-agent)
    VOLCANO_AGENT_EVO_DIR  EVo at commit 2487939 (default: ../EVo)
"""
import json
import os
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
AGENT = pathlib.Path(os.environ.get("VOLCANO_AGENT_DIR", ROOT.parent / "volcano-compressibility-agent")).resolve()
os.environ.setdefault("VOLCANO_AGENT_EVO_DIR", str((ROOT.parent / "EVo").resolve()))
sys.path.insert(0, str(AGENT))

from volcano_agent.chain import Analysis          # noqa: E402
from volcano_agent.defaults import finalize       # noqa: E402
from volcano_agent.schema import Dataset          # noqa: E402

# Values printed in the thesis, in the order of the 13 configurations (tests/test_lafossa_regression.py).
REF_RV = [2.600000, 2.466667, 2.333333, 11.939244, 3.381570, 22.988474, 200.992341,
          1.284984, 3.738892, 25.992391, 1.029156, 1.334071, 4.117585]
REF_UZ0 = [229.5504, 38.71337, 7.105131, 42.19532, 332.2557, 8.225651, 0.164682,
           744.7670, 49.11771, 1.266856, 598.4658, 123.5135, 7.835061]
TABLES = ["res", "inverse", "scenario_b", "thin_crack", "datum", "h2o_datum", "density", "redox", "aspect", "elastic"]


def run_thesis():
    """The agent's full analysis of the thesis dataset (dict of tables and checks)."""
    path = AGENT / "volcano_agent" / "reference" / "lafossa.json"
    ds = finalize(Dataset.model_validate_json(path.read_text()))
    an = Analysis(ds)
    if not an.engine.use_evo:
        raise SystemExit("EVo was not found: set VOLCANO_AGENT_EVO_DIR to EVo at commit 2487939 "
                         f"({getattr(an.engine, 'evo_error', '')})")
    return an.run_all()


def main(out=None):
    out = pathlib.Path(out or ROOT / "paper" / "results" / "gmd")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    R = run_thesis()
    seconds = time.time() - t0
    res = R["res"]
    dev_rv = float(np.max(np.abs(res.rV.values / np.array(REF_RV) - 1)))
    dev_uz = float(np.max(np.abs(res.uz3_0km_mm.values / np.array(REF_UZ0) - 1)))
    for k in TABLES:
        R[k].to_csv(out / f"lafossa_thesis_{k}.csv", index=False)
    checks = {"consistency": R["consistency"],
              "verification": [{k: (float(v) if isinstance(v, np.floating) else v) for k, v in d.items()}
                               for d in R["verification"]]}
    with open(out / "lafossa_thesis_checks.json", "w") as f:
        json.dump(checks, f, indent=1, default=float)
    print(f"agent run on the thesis dataset: {seconds:.1f} s")
    print(f"largest relative difference from the thesis: r_V {dev_rv:.2e}, uplift above the source {dev_uz:.2e}")
    print(res[["label", "P_MPa", "P_sat_MPa", "phi", "beta_c", "rV", "rV_eq", "uz3_0km_mm"]].to_string())
    return R, dev_rv, dev_uz


if __name__ == "__main__":
    main(*(sys.argv[1:2] or []))
