"""
Cost calculation engine for BMT Job Cost Tracker.
Variance analysis, forecasting, and outlier detection.
"""

import pandas as pd
import numpy as np


# ── Variance Calculations ───────────────────────────────────────────

def calculate_line_item_variance(merged: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate variance fields on a budget-vs-actual merged DataFrame.
    Expects columns: budgeted_amount, actual_amount
    """
    df = merged.copy()
    df["variance"] = df["actual_amount"] - df["budgeted_amount"]
    df["variance_pct"] = np.where(
        df["budgeted_amount"] != 0,
        df["variance"] / df["budgeted_amount"],
        0.0,
    )
    df["variance_status"] = df["variance_pct"].apply(_rag_status)
    return df


def _rag_status(pct: float) -> str:
    if pct <= 0.05:
        return "green"
    elif pct <= 0.10:
        return "yellow"
    else:
        return "red"


def severity_label(pct: float) -> str:
    """Classify overrun severity."""
    if pct >= 0.25:
        return "Critical"
    elif pct >= 0.15:
        return "High"
    elif pct >= 0.08:
        return "Medium"
    else:
        return "Low"


# ── Forecast at Completion ──────────────────────────────────────────

def forecast_at_completion(
    budgeted: float,
    actual_to_date: float,
    pct_complete: float,
) -> dict:
    """
    Project final cost based on burn rate and percent complete.
    Returns forecast, variance, and confidence.
    """
    if pct_complete <= 0:
        return {
            "forecast": budgeted,
            "forecast_variance": 0.0,
            "forecast_variance_pct": 0.0,
            "confidence": "low",
        }

    # EAC = actual_to_date + (budgeted - actual_to_date * (budgeted / actual_to_date)) * (1 - pct_complete)
    # Simplified: EAC = actual_to_date / pct_complete
    eac = actual_to_date / pct_complete
    variance = eac - budgeted
    variance_pct = variance / budgeted if budgeted else 0.0

    # Confidence based on % complete
    if pct_complete >= 0.75:
        confidence = "high"
    elif pct_complete >= 0.40:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "forecast": round(eac, 2),
        "forecast_variance": round(variance, 2),
        "forecast_variance_pct": round(variance_pct, 4),
        "confidence": confidence,
    }


def forecast_project(
    budget_total: float,
    actual_total: float,
    pct_complete: float,
) -> dict:
    """Forecast at completion for an entire project."""
    return forecast_at_completion(budget_total, actual_total, pct_complete)


def forecast_cpi(
    budget_total: float,
    actual_total: float,
    pct_complete: float,
) -> dict:
    """
    Industry-standard CPI-based forecast.
      EV  = budget_total * pct_complete    (earned value)
      CPI = EV / actual_to_date            (cost performance index)
      EAC = budget_total / CPI

    CPI < 1.0 means you're spending faster than you're earning.
    Returns the same shape as forecast_at_completion plus a 'cpi' field.
    """
    if budget_total <= 0 or pct_complete <= 0 or actual_total <= 0:
        return {
            "forecast": budget_total,
            "forecast_variance": 0.0,
            "forecast_variance_pct": 0.0,
            "cpi": 1.0,
            "confidence": "low",
        }

    earned_value = budget_total * pct_complete
    cpi = earned_value / actual_total
    eac = budget_total / cpi if cpi > 0 else budget_total
    variance = eac - budget_total
    variance_pct = variance / budget_total

    if pct_complete >= 0.75:
        confidence = "high"
    elif pct_complete >= 0.40:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        "forecast": round(eac, 2),
        "forecast_variance": round(variance, 2),
        "forecast_variance_pct": round(variance_pct, 4),
        "cpi": round(cpi, 3),
        "confidence": confidence,
    }


# ── Outlier Detection ───────────────────────────────────────────────

def detect_outliers_iqr(df: pd.DataFrame, col: str = "variance_pct") -> pd.DataFrame:
    """
    IQR method: flag line items with variance > Q3 + 1.5 x IQR.
    Returns rows flagged as outliers.
    """
    if df.empty or col not in df.columns:
        return pd.DataFrame()
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr
    return df[df[col] > upper].copy()


def detect_outliers_zscore(df: pd.DataFrame, col: str = "variance_pct", threshold: float = 2.0) -> pd.DataFrame:
    """
    Z-Score method: flag items > threshold std deviations above mean.
    """
    if df.empty or col not in df.columns or df[col].std() == 0:
        return pd.DataFrame()
    mean = df[col].mean()
    std = df[col].std()
    df = df.copy()
    df["z_score"] = (df[col] - mean) / std
    return df[df["z_score"] > threshold].copy()


def detect_outliers_peer(df: pd.DataFrame) -> pd.DataFrame:
    """
    Peer comparison: compare each line item to peers in same phase + cost_category.
    Flag if > 1.5 std above peer median.
    """
    if df.empty or "variance_pct" not in df.columns:
        return pd.DataFrame()

    flagged = []
    for (phase, cat), group in df.groupby(["phase", "cost_category"]):
        if len(group) < 2:
            continue
        median = group["variance_pct"].median()
        std = group["variance_pct"].std()
        if std == 0:
            continue
        threshold = median + 1.5 * std
        outliers = group[group["variance_pct"] > threshold]
        flagged.append(outliers)

    if not flagged:
        return pd.DataFrame()
    return pd.concat(flagged).drop_duplicates()


def detect_all_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """
    Run all three detection methods. Deduplicate and sort by dollar impact.
    Adds severity and detection_method columns.
    """
    if df.empty:
        return pd.DataFrame()

    iqr_hits = detect_outliers_iqr(df)
    if not iqr_hits.empty:
        iqr_hits["detection_method"] = "IQR"

    zscore_hits = detect_outliers_zscore(df)
    if not zscore_hits.empty:
        zscore_hits["detection_method"] = "Z-Score"

    peer_hits = detect_outliers_peer(df)
    if not peer_hits.empty:
        peer_hits["detection_method"] = "Peer Comparison"

    parts = [x for x in [iqr_hits, zscore_hits, peer_hits] if not x.empty]
    if not parts:
        return pd.DataFrame()

    combined = pd.concat(parts)

    # Deduplicate: keep first detection method per line item
    key_cols = ["project_name", "phase", "cost_category", "line_item"]
    available_keys = [c for c in key_cols if c in combined.columns]
    combined = combined.drop_duplicates(subset=available_keys, keep="first")

    # Add severity
    combined["severity"] = combined["variance_pct"].apply(severity_label)

    # Sort by absolute dollar variance descending
    if "variance" in combined.columns:
        combined = combined.sort_values("variance", ascending=False)

    return combined.reset_index(drop=True)


# ── Summary Calculations ────────────────────────────────────────────

def project_cost_summary(budget_df: pd.DataFrame, actuals_df: pd.DataFrame) -> dict:
    """Calculate summary stats for a single project's data."""
    total_budget = budget_df["budgeted_amount"].sum()
    total_actual = actuals_df["actual_amount"].sum() if not actuals_df.empty else 0.0
    variance = total_actual - total_budget
    variance_pct = variance / total_budget if total_budget else 0.0

    return {
        "total_budget": total_budget,
        "total_actual": total_actual,
        "variance": variance,
        "variance_pct": variance_pct,
        "variance_status": _rag_status(variance_pct),
        "severity": severity_label(variance_pct),
    }


def category_breakdown(merged: pd.DataFrame) -> pd.DataFrame:
    """Summarize budget vs actual by cost category."""
    if merged.empty:
        return pd.DataFrame()
    return (
        merged.groupby("cost_category")
        .agg(
            budgeted=("budgeted_amount", "sum"),
            actual=("actual_amount", "sum"),
        )
        .assign(
            variance=lambda x: x["actual"] - x["budgeted"],
            variance_pct=lambda x: np.where(
                x["budgeted"] != 0, x["variance"] / x["budgeted"], 0.0
            ),
        )
        .reset_index()
    )


def phase_breakdown(merged: pd.DataFrame) -> pd.DataFrame:
    """Summarize budget vs actual by phase."""
    if merged.empty:
        return pd.DataFrame()
    return (
        merged.groupby("phase")
        .agg(
            budgeted=("budgeted_amount", "sum"),
            actual=("actual_amount", "sum"),
        )
        .assign(
            variance=lambda x: x["actual"] - x["budgeted"],
            variance_pct=lambda x: np.where(
                x["budgeted"] != 0, x["variance"] / x["budgeted"], 0.0
            ),
        )
        .reset_index()
    )
