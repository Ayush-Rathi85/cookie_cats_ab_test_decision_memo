# Experiment Brief — Cookie Cats Gate Placement (Level 30 vs. Level 40)

- **Owner:** Ayush Rathi (Product Analytics)
- **Randomization Unit:** `userid` (player-level 50/50 split)
- **Hypothesis:** Moving the first progression gate from Level 30 (`gate_30`, control) to Level 40 (`gate_40`, treatment) will change Day-7 player retention.
- **Primary Metric:** Day-7 Retention (`retention_7`)
- **Guardrail Metrics:** Day-1 Retention (`retention_1`), 14-day Game Rounds (`sum_gamerounds`)
- **Power & MDE Plan:** To detect a **0.50 pp** absolute change from a 19.02% baseline at 80% power ($\alpha = 0.05$, two-sided), the experiment requires **97,675 players per arm** (195,350 total). Actual sample is ~45,000/arm (achieved power for observed -0.82 pp effect = **87.5%**).
- **Pre-Check (SRM):** Chi-square goodness-of-fit at $\alpha = 0.01$. Observed split 44,700 vs. 45,489 yields $\chi^2 = 6.90, p = 0.0086$ (mild SRM flagged — recommend bucketing telemetry audit before any future test).
- **Ship Criteria:** Ship `gate_40` only if Day-7 retention shows a statistically significant positive lift ($p < 0.05$) with $P(\text{gate\_40} > \text{gate\_30}) > 95\%$ and no guardrail degradation.
