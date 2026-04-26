# Experiment Decision Memo: Cookie Cats Progression Gate (Level 30 vs. Level 40)

**To:** Product Manager, Cookie Cats  
**From:** Ayush Rathi, Product Data Analyst  
**Date:** December 2026  
**Decision:** **DO NOT SHIP `gate_40` — Keep the First Progression Gate at Level 30**

---

## 1. Plain-Language Recommendation
Keep the first progression gate at **Level 30**. Moving the gate to Level 40 caused a **statistically significant drop in Day-7 player retention** from **19.02% to 18.20%** (**-0.82 percentage points**, or **-4.30% relative loss**; $p = 0.0016$). Across 10,000 bootstrap simulations, `gate_30` outperformed `gate_40` **99.96% of the time**. For every 100,000 new installs, shipping `gate_40` would lose roughly **820 retained weekly players** with no offsetting gain in gameplay volume.

## 2. Experiment Scorecard (N = 90,188 Clean Players)
| Metric | Role | `gate_30` (Control) | `gate_40` (Treatment) | Difference (95% CI) | p-value | Verdict |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **Day-7 Retention** | **Primary** | **19.02%** | **18.20%** | **-0.82 pp** [-1.33, -0.31] | **0.0016** | **Significant Loss** |
| Day-1 Retention | Secondary | 44.82% | 44.23% | -0.59 pp [-1.24, +0.06] | 0.0739 | Directionally Negative |
| Game Rounds (Median) | Guardrail | 17.0 | 16.0 | -1.0 round (Mean 51.3 vs 51.3) | 0.0509 | Neutral |

## 3. Data Quality, Power & Validity Checks
- **Outlier Handling:** One corrupted/bot account (`userid 6390605` in `gate_30`) logged **49,854 rounds** in 14 days (17x higher than the next player at 2,961). Removing it stabilized mean rounds without changing Day-7 significance ($p = 0.00159$ clean vs. $p = 0.00155$ raw).
- **Adequate Power:** With ~44,700 players per arm, our Minimum Detectable Effect (80% power, $\alpha=0.05$) was **0.74 pp**. Achieved power for the observed -0.82 pp effect was **87.5%**—the test was large enough to decide cleanly.
- **Engineering Action Item (Sample Ratio Mismatch):** Traffic split was **49.56% / 50.44%** (44,700 vs. 45,489; SRM $\chi^2 = 6.90, p = 0.0086$). While mild, engineering should audit the randomization hash before the next experiment.

## 4. Why Did an Earlier Gate Retain More Players?
Exploratory tier analysis (Bonferroni-adjusted across 5 tiers) shows the drop concentrates among players reaching **40–99 rounds** (-3.51 pp, Bonferroni $p = 0.00002$). Although rounds played is a post-treatment variable (so subgroup splits carry selection bias), the pattern aligns with **hedonic adaptation**: forcing a short cooldown break at Level 30 prevents players from binge-playing and burning out on Day 1, keeping them returning on Day 7.

## 5. Next Steps
1. **Keep `gate_30` in production** and close the `gate_40` experiment.
2. **Audit the randomization pipeline** to resolve the mild SRM ($p = 0.0086$) before running future tests.
3. **Next Hypothesis:** Test an *earlier* gate (Level 20 or 25) or a softer 15-minute cooldown at Level 30 to see if pacing further lifts Day-7 retention without hurting in-app purchase conversion.
