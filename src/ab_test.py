"""Reusable statistical testing utilities for product experimentation."""

from __future__ import annotations
import numpy as np
from scipy import stats


def check_srm(n_control: int, n_treatment: int, expected_ratio: float = 0.5) -> dict:
    """Chi-square goodness-of-fit test for Sample Ratio Mismatch (SRM)."""
    total = n_control + n_treatment
    if total <= 0:
        raise ValueError("Total sample size must be positive.")
    exp_c = total * expected_ratio
    exp_t = total * (1.0 - expected_ratio)
    chi2, p_val = stats.chisquare([n_control, n_treatment], f_exp=[exp_c, exp_t])
    return {
        "n_control": int(n_control),
        "n_treatment": int(n_treatment),
        "observed_control_share": n_control / total,
        "chi2": float(chi2),
        "p_value": float(p_val),
        "srm_detected": bool(p_val < 0.01),
    }


def two_proportion_z_test(x_control: int, n_control: int, x_treatment: int, n_treatment: int) -> dict:
    """Two-sided z-test for difference in proportions (treatment - control)."""
    p_c = x_control / n_control
    p_t = x_treatment / n_treatment
    p_pool = (x_control + x_treatment) / (n_control + n_treatment)
    se = np.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n_control + 1.0 / n_treatment))
    z_stat = (p_t - p_c) / se if se > 0 else 0.0
    p_val = 2.0 * (1.0 - stats.norm.cdf(abs(z_stat)))
    diff = p_t - p_c
    se_unpooled = np.sqrt(p_c * (1.0 - p_c) / n_control + p_t * (1.0 - p_t) / n_treatment)
    ci_low = diff - 1.959964 * se_unpooled
    ci_high = diff + 1.959964 * se_unpooled
    return {
        "p_control": float(p_c),
        "p_treatment": float(p_t),
        "diff": float(diff),
        "rel_lift": float(diff / p_c) if p_c > 0 else np.nan,
        "z_stat": float(z_stat),
        "p_value": float(p_val),
        "ci_95_low": float(ci_low),
        "ci_95_high": float(ci_high),
    }


def bootstrap_diff_ci(
    control_arr: np.ndarray,
    treatment_arr: np.ndarray,
    n_resamples: int = 5000,
    seed: int = 42,
) -> dict:
    """Non-parametric bootstrap 95% CI for difference in means (treatment - control)."""
    rng = np.random.default_rng(seed)
    c = np.asarray(control_arr, dtype=float)
    t = np.asarray(treatment_arr, dtype=float)
    # Vectorized binomial shortcut if arrays are binary {0, 1}
    if set(np.unique(c)).issubset({0.0, 1.0}) and set(np.unique(t)).issubset({0.0, 1.0}):
        c_means = rng.binomial(len(c), c.mean(), size=n_resamples) / len(c)
        t_means = rng.binomial(len(t), t.mean(), size=n_resamples) / len(t)
        diffs = t_means - c_means
    else:
        diffs = np.empty(n_resamples)
        for i in range(n_resamples):
            diffs[i] = rng.choice(t, size=len(t), replace=True).mean() - rng.choice(c, size=len(c), replace=True).mean()
    return {
        "diff_mean": float(diffs.mean()),
        "ci_95_low": float(np.percentile(diffs, 2.5)),
        "ci_95_high": float(np.percentile(diffs, 97.5)),
        "prob_treatment_gt_control": float((diffs > 0).mean()),
    }


def bayesian_beta_binomial(
    x_control: int,
    n_control: int,
    x_treatment: int,
    n_treatment: int,
    alpha_prior: float = 1.0,
    beta_prior: float = 1.0,
    n_draws: int = 100_000,
    seed: int = 42,
) -> dict:
    """Conjugate Beta-Binomial posterior comparison with expected loss."""
    rng = np.random.default_rng(seed)
    post_c = rng.beta(alpha_prior + x_control, beta_prior + (n_control - x_control), size=n_draws)
    post_t = rng.beta(alpha_prior + x_treatment, beta_prior + (n_treatment - x_treatment), size=n_draws)
    diff = post_t - post_c
    return {
        "control_post_mean": float(post_c.mean()),
        "treatment_post_mean": float(post_t.mean()),
        "prob_treatment_beats_control": float((post_t > post_c).mean()),
        "prob_control_beats_treatment": float((post_c > post_t).mean()),
        "expected_loss_shipping_treatment": float(np.maximum(post_c - post_t, 0.0).mean()),
        "expected_loss_keeping_control": float(np.maximum(post_t - post_c, 0.0).mean()),
        "diff_ci_95_low": float(np.percentile(diff, 2.5)),
        "diff_ci_95_high": float(np.percentile(diff, 97.5)),
    }


def holm_bonferroni(p_values: list[float], alpha: float = 0.05) -> list[dict]:
    """Holm-Bonferroni step-down multiple testing adjustment."""
    m = len(p_values)
    order = np.argsort(p_values)
    adjusted = np.empty(m)
    running_max = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, p_values[idx] * (m - rank))
        running_max = max(running_max, adj)
        adjusted[idx] = running_max
    return [
        {"raw_p": float(p_values[i]), "adj_p": float(adjusted[i]), "significant": bool(adjusted[i] < alpha)}
        for i in range(m)
    ]


def simulate_aa_fpr(baseline_rate: float, n_per_arm: int, n_sims: int = 1000, alpha: float = 0.05, seed: int = 42) -> dict:
    """Run Monte Carlo A/A simulations under the null to verify empirical FPR."""
    rng = np.random.default_rng(seed)
    x_a = rng.binomial(n_per_arm, baseline_rate, size=n_sims)
    x_b = rng.binomial(n_per_arm, baseline_rate, size=n_sims)
    p_a = x_a / n_per_arm
    p_b = x_b / n_per_arm
    p_pool = (x_a + x_b) / (2 * n_per_arm)
    se = np.sqrt(p_pool * (1.0 - p_pool) * (2.0 / n_per_arm))
    z = np.divide(p_b - p_a, se, out=np.zeros_like(se), where=se > 0)
    p_vals = 2.0 * (1.0 - stats.norm.cdf(np.abs(z)))
    return {
        "n_sims": int(n_sims),
        "alpha": float(alpha),
        "empirical_fpr": float((p_vals < alpha).mean()),
        "mean_p_value": float(p_vals.mean()),
    }
