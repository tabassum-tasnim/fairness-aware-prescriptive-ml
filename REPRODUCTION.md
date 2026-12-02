# Reproduction record

## Recorded environment

The reported experiment and notebook were reproduced locally on Windows on December 2, 2026. The notebook metadata identifies Python 3.12.3. The captured dependency inventory is included in [environment.txt](environment.txt).

| Component | Recorded version |
|---|---|
| Python | 3.12.3 |
| NumPy | 2.5.5 |
| pandas | 3.1.2 |
| SciPy | 1.18.1 |
| scikit-learn | 1.9.1 |
| Matplotlib | 3.11.2 |
| Jupyter | 1.1.1 |
| ipykernel | 7.4.0 |

The inventory was supplied following the reproduction. It records the installed packages; an independently verified installation of the entire environment on a fresh machine has not been performed.

## Reproduce the full experiment

From the repository root in an activated virtual environment:

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python experiment.py
python verify_results.py
```

Open and execute `analysis.ipynb` to inspect the regenerated outputs. The experiment overwrites files in `results/`. Use a separate working copy if you want to retain the committed results. The verification script expects 12 seeds per scenario, not the two-seed smoke test.

## Verification scope

- 168 policy rows, 216 constraint-sweep rows and 24 scenario-seed pairs.
- 1,200 simulated choices and no duplicate policy keys.
- Exactly 400 allocated places for each policy.
- Maximum near-parity allocation gap below 0.5 percentage points.
- Consistency of saved summaries and paired contrasts with the underlying results.

These checks establish internal consistency of the saved outputs; they do not reconstruct every individual selection or establish empirical validity.

## Development disclosure and numerical reproducibility

The initial code and documentation were developed with generative AI assistance. The repository owner independently executed the supplied experiment and notebook. Minor numerical differences between the initial and local runs remain unexplained. Broad dependency ranges, platform and numerical implementation differences may contribute; their specific effects have not been isolated. All reported findings refer to the committed local results.
