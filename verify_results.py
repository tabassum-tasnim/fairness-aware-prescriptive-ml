"""Check internal consistency of the saved 12-seed-per-scenario result files."""
from pathlib import Path
import numpy as np
import pandas as pd

R = Path(__file__).parent / "results"
r = pd.read_csv(R / "policy_runs.csv")
f = pd.read_csv(R / "fairness_frontier.csv")
s = pd.read_csv(R / "summary.csv")
c = pd.read_csv(R / "paired_contrasts.csv").set_index(["scenario", "seed"]).sort_index()
d = pd.read_csv(R / "estimation_diagnostics.csv")
choices = pd.read_csv(R / "simulated_choices.csv")
assert len(r) == 168 and len(f) == 216 and len(c) == len(d) == 24
assert r.groupby(["scenario", "seed"]).size().eq(7).all()
assert f.groupby(["scenario", "seed"]).size().eq(9).all()
assert not r.duplicated(["scenario", "seed", "policy"]).any()
assert not f.duplicated(["scenario", "seed", "tolerance_pp"]).any()
assert r.allocated.eq(400).all() and f.allocated.eq(400).all()
assert r.loc[r.policy.str.contains("parity"), "gap_pp"].le(0.5 + 1e-10).all()
assert (f.gap_pp <= f.tolerance_pp + 1e-10).all()
for data in (r, f):
    np.testing.assert_allclose(data.gap_pp, 100 * abs(data.allocation_rate_A - data.allocation_rate_B), atol=1e-10)
cols = [x.removesuffix("_mean") for x in s.columns if x.endswith("_mean")]
a = r.groupby(["scenario", "policy"])[cols].agg(["mean", "std"])
a.columns = ["_".join(x) for x in a.columns]
s = s.set_index(["scenario", "policy"]).sort_index()
assert a.index.equals(s.index)
np.testing.assert_allclose(a[s.columns], s, atol=1e-10)
p = r.pivot(index=["scenario", "seed"], columns="policy", values="gain_per_1000")
assert p.index.equals(c.index)
np.testing.assert_allclose(c.parity_cost, p["Benefit-first"] - p["Benefit + parity"], atol=1e-10)
np.testing.assert_allclose(c.benefit_minus_need, p["Benefit-first"] - p["Need-first"], atol=1e-10)
np.testing.assert_allclose(c.oracle_regret, p["Oracle benefit"] - p["Benefit-first"], atol=1e-10)
assert (c.oracle_regret >= -1e-10).all()
assert len(choices) == 1200 and choices.synthetic.all()
print("Saved result checks passed: 168 policies, 216 frontier rows, 24 paired contrasts and 1,200 synthetic choices.")
