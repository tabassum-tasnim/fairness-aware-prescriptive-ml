# Fairness-aware allocation of employment support

A reproducible synthetic policy-learning pilot. No real jobseekers, survey respondents or administrative records are represented. Not a tool for determining real eligibility.

## Research question

How do predicted need, predicted intervention benefit and preference-weighted objectives change capacity-constrained allocation? How sensitive is the fairness–utility trade-off to the intervention's accessibility?

This pilot is motivated by the distinction between prediction and treatment choice (Athey & Wager, 2021) and fairness-aware heterogeneous treatment-effect estimation (Kim & Zubizarreta, 2023). The study explores methodological questions relevant to prescriptive machine learning and fairness-aware decision-making. It is an independent portfolio project and is not affiliated with LMU.

## Reproduce

The reported run used Python 3.12.3 on Windows. From the repository root, create and activate a virtual environment before installing dependencies:

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python experiment.py
python verify_results.py
```

The included notebook provides a guided analysis of the saved results. Run the experiment first to regenerate them, then open `analysis.ipynb`. No GPU or API key is required. For a quick smoke test, use `python experiment.py --seeds 2` in a separate working copy; this overwrites the result files in that copy, and `verify_results.py` expects the full 12-seed run.

## Design

- Generate 6,000 training and 2,000 independent test observations per scenario/seed. Treatment is randomized with probability 0.5. Outcomes are Bernoulli draws; true potential outcome probabilities are known only to the simulator.
- Estimate untreated risk and conditional average treatment effects using separate gradient-boosted outcome models fitted to each treatment arm. Oracle variables are excluded from model features.
- Allocate 400 places under each policy: random, need-first, estimated-benefit-first, benefit with near-parity, simulated-preference-weighted, simulated-preference-weighted with near-parity and an oracle benefit benchmark. Enumerate group counts for exact maximization of the additive score subject to a 0.5 percentage-point absolute selection-rate gap. The constraint uses group membership; no claim of legal or normative suitability is made.
- Evaluate the same test cohort using known conditional effects, reporting expected gains per 1,000, allocation-rate disparities and selected need. Evaluate 12 seeds in each of two deliberately different intervention scenarios. Report variation across replicates, not confidence intervals for real populations.
- Separately generate 1,200 hypothetical paired choices and estimate a logistic choice model with independently randomized attribute levels. A simulated need-to-benefit coefficient ratio defines the preference-weighted score. This is a pipeline demonstration, not measurement of public attitudes.

## Key results

| Scenario | Benefit-first gains / 1,000 | Benefit + parity gains / 1,000 | Mean absolute allocation gap (pp), before → after |
|---|---:|---:|---:|
| Base | 52.58 | 52.49 | 6.05 → 0.39 |
| More accessible intervention | 67.66 | 64.96 | 12.94 → 0.38 |

These are means across 12 simulation seeds per scenario, using oracle effects for evaluation of learned policies. The results are conditional on the specified simulator. The observed difference in the cost of parity is not evidence that accessibility changes fairness trade-offs in actual employment programs.

![Policy comparison](results/policy_value.png)

![Constraint sweep](results/frontier.png)

## Reproduction status

The committed notebook, tables and figures reflect a local reproduction on Windows on December 2, 2026, using Python 3.12.3. The captured package inventory is available in [`environment.txt`](environment.txt); core library versions and verification scope are documented in [`REPRODUCTION.md`](REPRODUCTION.md). The implementation is unchanged from the reproduced experiment. To validate the committed CSVs without retraining, run `python verify_results.py`. The dependency inventory records the local environment but does not guarantee bitwise agreement across platforms.

## Files

- `experiment.py`: full reproducible simulation, estimation, optimization and plots
- `analysis.ipynb`: guided results notebook
- `research_note.md`: methods, findings and limitations
- `survey_prototype.html`: local-only paired-choice instrument with CSV export; no participant recruitment or collection service
- `test_experiment.py`: budget, parity, oracle and synthetic data checks
- `results/`: outputs from the 24 scenario-seed evaluations
- `verify_results.py`: consistency checks for the saved result tables
- `REPRODUCTION.md`: checks, scope and environment notes
- `environment.txt`: captured package inventory from the local Python environment
- `requirements.txt`: minimum dependencies for a fresh environment

## Research references

- Athey, S., & Wager, S. (2021). Policy Learning With Observational Data. *Econometrica*. https://doi.org/10.3982/ECTA15732
- Kim, K., & Zubizarreta, J. R. (2023). Fair and Robust Estimation of Heterogeneous Treatment Effects for Policy Learning. *ICML*. https://proceedings.mlr.press/v202/kim23ab.html
- LMU SODA Lab: FairADM. https://www.stat.lmu.de/soda/en/research/research-projects/fairadm-fairness-and-discrimination-in-automated-decision-making-processes/

## Boundaries

All coefficients and groups are artificial. The simulator encodes a scenario where some high-need individuals benefit less from the particular intervention, then changes accessibility. This is an assumption, not a discovery about any demographic group. Equal allocation rates are one possible constraint, not a universal definition of fairness. The fixed budget assumes identical intervention costs and does not model capacity expansion, interference or uncertainty in an actual labor market. Estimation uses a randomized trial setting; observational identification and external validation are not addressed. Survey weighting is an illustrative normative choice, not a validated social welfare function. No human subjects data have been collected. Before using the instrument with people, obtain appropriate ethics review and consent and validate comprehension and design. 
## Development and reproducibility disclosure

The initial implementation and research documentation were developed with generative AI assistance. The repository owner independently executed the experiment and analysis notebook locally. The committed results were subsequently checked for internal consistency. This is a methodological portfolio pilot, not peer-reviewed research or evidence from an actual labor-market intervention.
