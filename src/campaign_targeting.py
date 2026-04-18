"""Chronological telemarketing propensity modeling, lift evaluation, and profit targeting."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


LEAKY_COLS = ["duration"]


def prepare_bank_features(df: pd.DataFrame) -> tuple[pd.DataFrame, np.ndarray]:
    """Drop post-call `duration`, engineer pre-call indicators, and return (X, y)."""
    work = df.drop(columns=[c for c in LEAKY_COLS if c in df.columns]).copy()
    if "converted" in work.columns:
        y = work.pop("converted").astype(int).to_numpy()
    elif "y" in work.columns:
        y = (work.pop("y") == "yes").astype(int).to_numpy()
    else:
        raise ValueError("Target column ('converted' or 'y') not found.")

    if "pdays" in work.columns:
        work["previously_contacted"] = (work["pdays"] != 999).astype(int)
        work["pdays_clean"] = np.where(work["pdays"] == 999, 30, work["pdays"]).astype(float)
    if "campaign" in work.columns:
        work["over_2_calls"] = (work["campaign"] >= 3).astype(int)
    return work, y


def chronological_split(
    X: pd.DataFrame,
    y: np.ndarray,
    train_frac: float = 0.80,
) -> tuple[pd.DataFrame, pd.DataFrame, np.ndarray, np.ndarray]:
    """Split time-ordered campaign records into sequential train and out-of-time test sets."""
    if not 0.1 < train_frac < 0.95:
        raise ValueError("train_frac must be between 0.1 and 0.95.")
    cut = int(len(X) * train_frac)
    return X.iloc[:cut].copy(), X.iloc[cut:].copy(), y[:cut], y[cut:]


def train_and_evaluate_targeting(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    X_test: pd.DataFrame,
    y_test: np.ndarray,
) -> dict[str, object]:
    """Train Logistic Regression and HistGradientBoosting on pre-call features."""
    cat_cols = X_train.select_dtypes(include=["object", "category"]).columns.tolist()
    num_cols = [c for c in X_train.columns if c not in cat_cols]

    pre = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
        ]
    )

    models = {
        "Logistic Regression": Pipeline([
            ("pre", pre),
            ("clf", LogisticRegression(C=0.5, max_iter=1000, random_state=42)),
        ]),
        "HistGradientBoosting": Pipeline([
            ("pre", pre),
            ("clf", HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=150, random_state=42)),
        ]),
    }

    rows = []
    probs: dict[str, np.ndarray] = {}
    for name, pipe in models.items():
        pipe.fit(X_train, y_train)
        p = pipe.predict_proba(X_test)[:, 1]
        probs[name] = p
        rows.append(
            {
                "model": name,
                "roc_auc": round(float(roc_auc_score(y_test, p)), 4),
                "pr_auc": round(float(average_precision_score(y_test, p)), 4),
                "brier": round(float(brier_score_loss(y_test, p)), 4),
            }
        )
    return {"benchmarks": pd.DataFrame(rows), "probs": probs}


def compute_decile_lift(y_true: np.ndarray, y_prob: np.ndarray) -> pd.DataFrame:
    """Compute decile gains, conversion rate, and cumulative lift."""
    df = pd.DataFrame({"y": np.asarray(y_true, dtype=int), "p": np.asarray(y_prob, dtype=float)})
    df = df.sort_values("p", ascending=False).reset_index(drop=True)
    df["decile"] = pd.qcut(df.index, 10, labels=range(1, 11)).astype(int)
    base_rate = float(df["y"].mean())
    total_pos = max(int(df["y"].sum()), 1)

    agg = (
        df.groupby("decile", as_index=False)
        .agg(contacts=("y", "count"), conversions=("y", "sum"), conv_rate=("y", "mean"))
    )
    agg["cum_contacts_pct"] = (agg["contacts"].cumsum() / len(df) * 100.0).round(1)
    agg["cum_captured_pct"] = (agg["conversions"].cumsum() / total_pos * 100.0).round(2)
    agg["cum_lift"] = (agg["cum_captured_pct"] / agg["cum_contacts_pct"]).round(2)
    agg["decile_lift"] = (agg["conv_rate"] / max(base_rate, 1e-9)).round(2)
    return agg


def simulate_campaign_profit(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    call_cost: float = 8.0,
    deposit_margin: float = 120.0,
) -> pd.DataFrame:
    """Evaluate realized net profit across decile contact cutoffs."""
    lift = compute_decile_lift(y_true, y_prob)
    lift["cum_contacts"] = lift["contacts"].cumsum()
    lift["cum_conversions"] = lift["conversions"].cumsum()
    lift["net_profit"] = (
        lift["cum_conversions"] * deposit_margin - lift["cum_contacts"] * call_cost
    ).round(2)
    return lift
