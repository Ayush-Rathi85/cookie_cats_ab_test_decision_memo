# Product Experimentation (Cookie Cats A/B Test) & Bank Campaign Targeting

**Author:** Ayush Rathi | M.Sc. Data Science, MAHE | [GitHub](https://github.com/Ayush-Rathi85) | [LinkedIn](https://linkedin.com/in/ayush-rathi04)

This repository pairs an end-to-end product A/B experiment (Cookie Cats progression gate placement, 90,189 players) with an out-of-time telemarketing propensity model (UCI Bank Marketing, 41,188 contacts).

## Repository Contents

- `src/ab_test.py` — SRM chi-square check, two-proportion z-test, bootstrap CIs, Bayesian Beta-Binomial posterior, Holm-Bonferroni correction, and Monte Carlo A/A simulation.
- `src/sample_size_calculator.py` — CLI power and minimum detectable effect calculator.
- `src/campaign_targeting.py` — Pre-call feature pipeline (dropping post-call `duration`), chronological 80/20 split, Logistic Regression vs. HistGradientBoosting, decile lift, and campaign profit simulation.
- `notebooks/01_cookie_cats_ab_test.ipynb` — Full Cookie Cats experiment analysis and decision readout.
- `notebooks/02_bank_marketing_targeting.ipynb` — Chronological Bank Marketing model evaluation and lift curves.
- `docs/` — [Decision memo](docs/AB_Test_Decision_Memo.md), [experiment brief](docs/experiment_brief.md), [monitoring plan](docs/monitoring_plan.md), [data dictionary](docs/data_dictionary.md), and [KPI definitions](docs/kpi_definitions.md).
- `tests/test_ab_test.py` — Unit tests for statistical and targeting modules.

## Key Findings

### Cookie Cats Progression Gate (Level 30 vs. Level 40)
- **Decision:** Keep the gate at Level 30 (`gate_30`) and do not ship `gate_40`.
- **Data Quality & SRM:** Removed 1 extreme outlier (`userid 6390605`, 49,854 rounds) from 90,189 players. Traffic split was 44,700 vs. 45,489 ($\chi^2 = 6.90, p = 0.0086$), flagging a mild sample ratio mismatch for engineering review.
- **Day-7 Retention:** `gate_30` retained **19.02%** vs. **18.20%** for `gate_40` (**-0.82 pp**, -4.30% relative; $z = -3.16, p = 0.0016$, bootstrap 95% CI `[-1.33, -0.30]` pp).
- **Bayesian Posterior:** $P(\text{gate\_30} > \text{gate\_40}) = 99.90\%$; expected loss of shipping `gate_40` is 0.820 pp vs. 0.00007 pp for keeping `gate_30`.
- **Power & A/A Calibration:** Detecting a 0.50 pp MDE at 80% power requires 97,675 players per arm; achieved power for the observed -0.82 pp difference is 87.5%. 1,000 A/A simulations confirmed a 5.3% empirical false-positive rate.

![Cookie Cats Bayesian and A/A Validation](assets/cookie_cats_bayesian_and_aa.png)

### Bank Marketing Telemarketing Targeting (UCI Bank Marketing)
- **Leak-Free Setup:** Dropped post-call `duration`, encoded `pdays=999` as `previously_contacted = 0`, and split chronologically 80/20 (32,950 train / 8,238 out-of-time test).
- **Out-of-Time Generalization:** Under the 2009–2010 Euribor rate-cut shift (test conversion rate 30.83%), regularized Logistic Regression (ROC-AUC 0.7472, PR-AUC 0.5321, Brier 0.1912) outperformed HistGradientBoosting (ROC-AUC 0.6632, PR-AUC 0.4503, Brier 0.2426).
- **Lift & Contact Fatigue:** Top 20% scored contacts capture 38.46% of subscribers (1.92x lift). Repeated calls (`>= 3` attempts) convert at 8.70% vs. 12.45% for 1–2 calls ($p < 0.0001$).

![Bank Marketing Gains, Lift and Calibration](assets/bank_gains_lift_calibration.png)

## How to Run

```bash
pip install -r requirements.txt
make test
python src/sample_size_calculator.py --baseline 0.1902 --mde 0.005
```

## Limitations & Monitoring

The mild SRM ($p = 0.0086$) in Cookie Cats should be audited in the randomization service before future tests. Post-deployment monitoring rules for the targeting model (weekly PSI drift checks, `< 1.6x` top-20% lift alert, 5% random holdout) are detailed in [docs/monitoring_plan.md](docs/monitoring_plan.md).
