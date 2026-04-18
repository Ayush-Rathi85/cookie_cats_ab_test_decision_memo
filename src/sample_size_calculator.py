"""Sample size & MDE calculator for two-proportion A/B tests."""

from __future__ import annotations
import argparse
import math
from scipy import stats


def required_sample_size_per_arm(
    baseline_rate: float,
    mde_abs: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> int:
    """Two-sided normal approximation sample size per arm."""
    if not (0 < baseline_rate < 1):
        raise ValueError("baseline_rate must be in (0, 1).")
    if mde_abs <= 0:
        raise ValueError("mde_abs must be positive.")
    p1 = baseline_rate
    p2 = baseline_rate + mde_abs
    p_bar = 0.5 * (p1 + p2)
    z_alpha = stats.norm.ppf(1.0 - alpha / 2.0)
    z_beta = stats.norm.ppf(power)
    num = (z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar)) + z_beta * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))) ** 2
    return int(math.ceil(num / (mde_abs ** 2)))


def achieved_power(baseline_rate: float, mde_abs: float, n_per_arm: int, alpha: float = 0.05) -> float:
    """Compute statistical power for a given per-arm sample size."""
    p1 = baseline_rate
    p2 = baseline_rate + mde_abs
    se_null = math.sqrt(2.0 * ((p1 + p2) / 2.0) * (1.0 - (p1 + p2) / 2.0) / n_per_arm)
    se_alt = math.sqrt((p1 * (1.0 - p1) + p2 * (1.0 - p2)) / n_per_arm)
    z_crit = stats.norm.ppf(1.0 - alpha / 2.0)
    z_power = (abs(mde_abs) - z_crit * se_null) / se_alt
    return float(stats.norm.cdf(z_power))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Two-proportion A/B test sample size calculator.")
    parser.add_argument("--baseline", type=float, default=0.1902, help="Baseline conversion/retention rate.")
    parser.add_argument("--mde", type=float, default=0.005, help="Minimum detectable effect (absolute).")
    parser.add_argument("--alpha", type=float, default=0.05, help="Significance level.")
    parser.add_argument("--power", type=float, default=0.80, help="Desired statistical power.")
    args = parser.parse_args()
    n = required_sample_size_per_arm(args.baseline, args.mde, args.alpha, args.power)
    print(f"Required sample size per arm: {n:,} (total: {2 * n:,})")
