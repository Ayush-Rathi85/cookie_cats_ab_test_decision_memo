# Post-Deployment Monitoring Plan — Bank Marketing Targeting Model

1. **Data & Covariate Drift (Weekly):** Track Population Stability Index (PSI) on `euribor3m`, `nr.employed`, `emp.var.rate`, and `contact` channel mix. Alert if PSI > 0.20 (macroeconomic regime shift such as ECB rate changes).
2. **Calibration & Lift Decay (Monthly):** Compare predicted subscription probability against realized conversion rate per decile. Trigger recalibration or retraining if Brier score worsens by >15% or Top-20% cumulative lift drops below 1.6x (baseline out-of-time lift is 1.92x).
3. **Contact Fatigue & Guardrails (Bi-weekly):** Enforce a cap of `campaign <= 3` calls per customer per quarter (observed conversion drops sharply after 2 calls) and monitor opt-out / do-not-call rates.
4. **Champion-Challenger Holdout (Continuous):** Retain a 5% random control holdout from the calling queue to measure incremental conversion lift against organic subscriptions.
