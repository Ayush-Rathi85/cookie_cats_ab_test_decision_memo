"""Unit tests for ab_test.py and campaign_targeting.py."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ab_test import (  # noqa: E402
    bayesian_beta_binomial,
    bootstrap_diff_ci,
    check_srm,
    holm_bonferroni,
    simulate_aa_fpr,
    two_proportion_z_test,
)
from campaign_targeting import (  # noqa: E402
    chronological_split,
    compute_decile_lift,
    prepare_bank_features,
    simulate_campaign_profit,
    train_and_evaluate_targeting,
)


def test_srm_and_ab_inference():
    srm_ok = check_srm(5000, 5020)
    assert not srm_ok["srm_detected"]

    srm_bad = check_srm(4500, 5500)
    assert srm_bad["srm_detected"]

    z_res = two_proportion_z_test(8502, 44700, 8279, 45489)
    assert z_res["p_value"] < 0.01
    assert z_res["diff"] < 0

    boot = bootstrap_diff_ci(np.array([1, 0, 1, 0] * 50), np.array([0, 0, 1, 0] * 50), n_resamples=300, seed=1)
    assert boot["ci_95_low"] < boot["ci_95_high"]

    bayes = bayesian_beta_binomial(200, 1000, 140, 1000, n_draws=2000, seed=2)
    assert bayes["prob_control_beats_treatment"] > 0.99

    adj = holm_bonferroni([0.001, 0.04, 0.2])
    assert adj[0]["adj_p"] <= adj[1]["adj_p"] <= adj[2]["adj_p"]

    aa = simulate_aa_fpr(baseline_rate=0.2, n_per_arm=500, n_sims=100, seed=3)
    assert 0.0 <= aa["empirical_fpr"] <= 0.15


def test_campaign_targeting_pipeline():
    rng = np.random.default_rng(7)
    n = 400
    df = pd.DataFrame(
        {
            "age": rng.integers(22, 65, size=n),
            "job": rng.choice(["admin.", "technician", "retired"], size=n),
            "contact": rng.choice(["cellular", "telephone"], size=n),
            "pdays": rng.choice([999, 5, 10], size=n, p=[0.8, 0.1, 0.1]),
            "campaign": rng.integers(1, 6, size=n),
            "duration": rng.integers(30, 900, size=n),
            "euribor3m": np.linspace(4.8, 1.1, n),
            "y": rng.choice(["yes", "no"], size=n, p=[0.2, 0.8]),
        }
    )
    X, y = prepare_bank_features(df)
    assert "duration" not in X.columns
    assert "previously_contacted" in X.columns

    X_tr, X_te, y_tr, y_te = chronological_split(X, y, train_frac=0.80)
    assert len(X_tr) == 320 and len(X_te) == 80

    res = train_and_evaluate_targeting(X_tr, y_tr, X_te, y_te)
    assert len(res["benchmarks"]) == 2
    lift = compute_decile_lift(y_te, res["probs"]["Logistic Regression"])
    assert len(lift) == 10
    prof = simulate_campaign_profit(y_te, res["probs"]["Logistic Regression"])
    assert "net_profit" in prof.columns
