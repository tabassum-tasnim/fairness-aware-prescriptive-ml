# Prediction is not prescription: a synthetic employment-support allocation study

## Abstract

Resource-constrained intervention assignment can prioritize need, estimated benefit or fairness. These objectives need not agree. This pilot uses synthetic randomized trials with heterogeneous treatment effects to compare seven equal-budget allocation policies in two scenarios. A simulated paired-choice model supplies a proof-of-concept preference weight. In the baseline scenario, estimated benefit maximization yields 52.58 expected additional employment outcomes per 1,000, versus 7.90 under need-first assignment. A near-parity constraint reduces the mean absolute allocation-rate gap from 6.05 to 0.39 percentage points while reducing gains to 52.49. Under a different program-accessibility assumption, the corresponding benefit loss is larger. All results are conditional on the specified simulator, not evidence about real employment programs.

## Method

Define p0(x) and p1(x) as employment probabilities without and with the intervention. The conditional treatment effect is tau(x) = p1(x) − p0(x). Each replicate generates an independent training cohort (6,000, randomized treatment probability 0.5) and test cohort (2,000). A T-learner comprising two histogram gradient-boosting classifiers estimates p0 and p1 using only observable covariates. Select exactly 400 test cases (20%). The benefit-first rule maximizes estimated total benefit; need-first prioritizes estimated untreated unemployment probability. The oracle ranks true effects and is not a deployable method. A parity rule maximizes the same estimated additive score while imposing an absolute gap of at most 0.5 percentage points in selection rates of two synthetic groups. Exact enumeration of feasible group counts is sufficient because all slots have equal cost.

The base data-generating process assumes intervention benefit varies with duration of unemployment, qualifications and access barriers. The second scenario changes the intervention's log-odds effect to improve accessibility, while keeping the untreated model fixed. These two scenarios test sensitivity to the assumed intervention. Twelve independent seeds are used within each scenario, with the same seed values reused across scenarios; the 24 scenario-seed evaluations should not be treated as 24 independent cross-scenario replicates. The oracle test value is 1,000 times the sum of true selected conditional effects divided by test population size. This avoids realized-outcome noise in policy evaluation and is only possible because effects are simulated. The result is expected additional employment outcomes per 1,000 people, not a measured employment rate change.

### Fairness preference prototype

The paired-choice design presents two hypothetical jobseekers who differ in their chances of remaining unemployed without support and their incremental chance of employment from support. Attributes and left/right positions are randomized. Simulated responses follow a logistic choice model with known slopes of 0.30 and 0.80 per ten percentage points of need and benefit respectively. Fitting the simulated choices recovers slopes of 0.278 and 0.690, yielding a need-to-benefit ratio of 0.403. The preference-weighted policy ranks estimated benefit + 0.403 × predicted need. The ratio illustrates how survey responses might inform a prescriptive objective, not how society actually values fairness. The separate HTML prototype is an unvalidated instrument for demonstrating the choice design; no respondents were recruited.

## Results

| Policy | Base gains / 1,000 | Base gap (pp) | Accessible gains / 1,000 | Accessible gap (pp) |
|---|---:|---:|---:|---:|
| Random | 31.04 | 1.79 | 47.72 | 1.79 |
| Need-first | 7.90 | 25.88 | 28.68 | 25.88 |
| Benefit-first | 52.58 | 6.05 | 67.66 | 12.94 |
| Benefit + parity | 52.49 | 0.39 | 64.96 | 0.38 |
| Preference-weighted | 48.36 | 4.02 | 65.15 | 16.79 |
| Preference + parity | 48.37 | 0.39 | 62.01 | 0.38 |
| Oracle benefit | 63.36 | 5.32 | 79.01 | 29.77 |

![Equal-budget policy comparison](results/policy_value.png)

In the base scenario, benefit-first outperforms need-first by 44.68 expected outcomes per 1,000 on average. This difference is largely a consequence of the deliberately heterogeneous simulated intervention: high need is not necessarily high benefit. The parity-constrained benefit rule reduces the mean gap with a mean gain loss of 0.098 per 1,000. The preference-weighted rule increases selected need relative to benefit-first but reduces expected gains. These values do not determine which policy is ethically preferable.

In the accessibility scenario, benefit-first yields 67.66 expected gains per 1,000 with a gap of 12.94 pp; parity yields 64.96 with a gap of 0.38 pp. The gain cost rises to 2.70 per 1,000. Changing accessibility can alter which groups benefit and which fairness constraints bind. The oracle regret averages 10.78 and 11.35 outcomes per 1,000 in the base and accessible scenarios, respectively. Effect RMSE averages 0.133 and 0.135, with correlations of 0.653 and 0.637. These are descriptive simulation diagnostics, not estimates of real-world predictive accuracy. The near-parity loss is 0.098 (across-seed SD 0.312) in the base case and 2.701 (SD 1.293) in the accessible case. Small negative realized losses are possible because the optimizer ranks estimated effects rather than true effects.

![Fairness–utility trade-off](results/frontier.png)

The frontier is calculated from estimated benefits and evaluated against oracle effects. It need not be strictly monotone in true expected gains: changing the constraint can also change estimation regret. Error bars in the policy figure show standard deviations across simulation seeds, not confidence intervals for real effects.

## Limitations and next steps

The data, survey responses, group distinctions and effect models are invented. The chosen simulated preference slopes are not public preferences. Demographic parity may not be the relevant ethical criterion; an alternative could compare welfare, opportunity or needs-conditional access. Group membership is used in this methodological experiment, not recommended for deployment. Heterogeneous treatment effects in observed administrative data require identification assumptions, overlap checks and appropriate uncertainty estimation. Future work should test multiple structural scenarios and policy-learning estimators, use genuine experimental data where feasible and validate a survey instrument through comprehension checks, randomized wording/order and analysis of preference heterogeneity. Any actual allocation policy would require stakeholder input, legal review and safeguards.

## Reproduction note

The tables and figures reflect the locally reproduced Windows run of December 2, 2026 (Python 3.12.3). The captured package inventory is available in `environment.txt`, with reproduction instructions and verification scope in `REPRODUCTION.md`. Saved CSVs were checked for capacity, parity, summary aggregation and paired-contrast consistency. Minor numerical differences from the initial run remain unexplained. The reported numbers refer to the committed result files, not a guarantee of bitwise reproduction across environments. The original implementation and experimental design are unchanged. The initial implementation and documentation were developed with generative AI assistance; the repository owner independently executed the experiment and analysis notebook.

## References

Athey & Wager (2021), *Policy Learning With Observational Data*, https://doi.org/10.3982/ECTA15732. Kim & Zubizarreta (2023), *Fair and Robust Estimation of Heterogeneous Treatment Effects for Policy Learning*, https://proceedings.mlr.press/v202/kim23ab.html.
