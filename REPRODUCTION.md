# Reproduction record

- Original experiment: generated with AI assistance; user independently reran the supplied experiment and notebook.
- Results source: uploaded CSVs and PNGs plus executed notebook supplied December 2, 2026.
- Exact user-side dependency versions are unknown. Record them with `python -m pip freeze > environment.txt` in the project virtual environment.
- Checks: 168 policy rows, 216 constraint-sweep rows, 24 scenario-seed pairs, 1,200 simulated choices, no duplicate policy keys, exact capacity of 400, maximum near-parity gap below 0.5 pp, correct aggregation and paired contrasts.
- This verification checks the internal consistency of saved outputs; it does not independently reconstruct every individual selection or establish empirical validity.
- The original experiment uses broad dependency version ranges. Re-running under other package versions may change fitted-model results slightly.
