"""
Data validation for imported cost data.
Handles outlier caps, required fields, non-numeric conversion, and fuzzy matching.
"""

from typing import List, Dict
import pandas as pd
import numpy as np
from thefuzz import fuzz, process as fuzz_process

# ── Outlier Caps (from build brief) ─────────────────────────────────
MAX_HOURS = 24
MAX_RATE = 500.0
MAX_CREW = 100

REQUIRED_BUDGET_FIELDS = ["project_name", "phase", "cost_category", "line_item", "budgeted_amount"]
REQUIRED_ACTUALS_FIELDS = ["project_name", "phase", "cost_category", "line_item", "actual_amount", "date"]
REQUIRED_CO_FIELDS = ["project_name", "co_number", "description", "cost_impact", "status"]


def validate_budget_import(df: pd.DataFrame) -> dict:
    """
    Validate a budget import DataFrame.
    Returns: {"valid": bool, "errors": [...], "warnings": [...], "cleaned": DataFrame}
    """
    errors = []
    warnings = []
    df = df.copy()

    # Check required fields
    missing = [f for f in REQUIRED_BUDGET_FIELDS if f not in df.columns]
    if missing:
        errors.append(f"Missing required columns: {', '.join(missing)}")
        return {"valid": False, "errors": errors, "warnings": warnings, "cleaned": df}

    # Coerce numeric
    df["budgeted_amount"] = pd.to_numeric(df["budgeted_amount"], errors="coerce")
    nan_count = df["budgeted_amount"].isna().sum()
    if nan_count > 0:
        warnings.append(f"{nan_count} rows had non-numeric budgeted_amount values (set to 0)")
        df["budgeted_amount"] = df["budgeted_amount"].fillna(0)

    # Check for negative amounts
    neg_count = (df["budgeted_amount"] < 0).sum()
    if neg_count > 0:
        warnings.append(f"{neg_count} rows have negative budget amounts")

    # Check for empty required string fields
    for field in ["project_name", "cost_category", "line_item"]:
        empty = df[field].isna() | (df[field].astype(str).str.strip() == "")
        if empty.any():
            warnings.append(f"{empty.sum()} rows have empty '{field}'")

    # Fill optional fields
    if "phase" not in df.columns or df["phase"].isna().all():
        df["phase"] = "General"
        warnings.append("No phase column found. Defaulting to 'General'")

    df["phase"] = df["phase"].fillna("General")

    valid = len(errors) == 0
    return {"valid": valid, "errors": errors, "warnings": warnings, "cleaned": df}


def validate_actuals_import(df: pd.DataFrame) -> dict:
    """
    Validate an actuals import DataFrame.
    Returns: {"valid": bool, "errors": [...], "warnings": [...], "cleaned": DataFrame}
    """
    errors = []
    warnings = []
    df = df.copy()

    # Check required fields
    missing = [f for f in REQUIRED_ACTUALS_FIELDS if f not in df.columns]
    if missing:
        errors.append(f"Missing required columns: {', '.join(missing)}")
        return {"valid": False, "errors": errors, "warnings": warnings, "cleaned": df}

    # Coerce numeric
    df["actual_amount"] = pd.to_numeric(df["actual_amount"], errors="coerce")
    nan_count = df["actual_amount"].isna().sum()
    if nan_count > 0:
        warnings.append(f"{nan_count} rows had non-numeric actual_amount values (set to 0)")
        df["actual_amount"] = df["actual_amount"].fillna(0)

    # Coerce date
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    bad_dates = df["date"].isna().sum()
    if bad_dates > 0:
        warnings.append(f"{bad_dates} rows had unparseable dates")

    # Fill optional fields
    for col in ["vendor", "description", "approver"]:
        if col not in df.columns:
            df[col] = ""
        else:
            df[col] = df[col].fillna("")

    if "phase" not in df.columns:
        df["phase"] = "General"
    df["phase"] = df["phase"].fillna("General")

    valid = len(errors) == 0
    return {"valid": valid, "errors": errors, "warnings": warnings, "cleaned": df}


def validate_timecard_import(df: pd.DataFrame) -> dict:
    """Validate timecard data with outlier caps."""
    errors = []
    warnings = []
    df = df.copy()

    if "hours" in df.columns:
        df["hours"] = pd.to_numeric(df["hours"], errors="coerce").fillna(0)
        over_cap = df["hours"] > MAX_HOURS
        if over_cap.any():
            warnings.append(
                f"{over_cap.sum()} rows have hours > {MAX_HOURS} (capped)"
            )
            df.loc[over_cap, "hours"] = MAX_HOURS

    if "hourly_rate" in df.columns:
        df["hourly_rate"] = pd.to_numeric(df["hourly_rate"], errors="coerce").fillna(0)
        over_rate = df["hourly_rate"] > MAX_RATE
        if over_rate.any():
            warnings.append(
                f"{over_rate.sum()} rows have hourly_rate > ${MAX_RATE} (capped)"
            )
            df.loc[over_rate, "hourly_rate"] = MAX_RATE

    if "crew" in df.columns:
        df["crew"] = pd.to_numeric(df["crew"], errors="coerce").fillna(1)
        over_crew = df["crew"] > MAX_CREW
        if over_crew.any():
            warnings.append(
                f"{over_crew.sum()} rows have crew > {MAX_CREW} (capped)"
            )
            df.loc[over_crew, "crew"] = MAX_CREW

    valid = len(errors) == 0
    return {"valid": valid, "errors": errors, "warnings": warnings, "cleaned": df}


def validate_change_order_import(df: pd.DataFrame) -> dict:
    """Validate change order import."""
    errors = []
    warnings = []
    df = df.copy()

    missing = [f for f in REQUIRED_CO_FIELDS if f not in df.columns]
    if missing:
        errors.append(f"Missing required columns: {', '.join(missing)}")
        return {"valid": False, "errors": errors, "warnings": warnings, "cleaned": df}

    df["cost_impact"] = pd.to_numeric(df["cost_impact"], errors="coerce").fillna(0)
    df["schedule_impact_days"] = pd.to_numeric(
        df.get("schedule_impact_days", 0), errors="coerce"
    ).fillna(0).astype(int)

    valid_statuses = {"pending", "approved", "rejected"}
    if "status" in df.columns:
        invalid = ~df["status"].str.lower().isin(valid_statuses)
        if invalid.any():
            warnings.append(
                f"{invalid.sum()} rows have invalid status. Valid: {valid_statuses}"
            )
            df.loc[invalid, "status"] = "pending"
        df["status"] = df["status"].str.lower()

    for col in ["phase", "date_submitted", "date_approved"]:
        if col not in df.columns:
            df[col] = ""
        df[col] = df[col].fillna("")

    valid = len(errors) == 0
    return {"valid": valid, "errors": errors, "warnings": warnings, "cleaned": df}


# ── Fuzzy Matching ──────────────────────────────────────────────────

def fuzzy_match_cost_codes(
    input_items: List[str],
    template_items: List[str],
    threshold: int = 70,
) -> List[Dict]:
    """
    Match imported cost code names to template items using fuzzy matching.
    Returns list of {"input": str, "match": str, "score": int, "confident": bool}
    """
    results = []
    for item in input_items:
        if not item or not item.strip():
            results.append({"input": item, "match": None, "score": 0, "confident": False})
            continue
        match, score = fuzz_process.extractOne(item, template_items, scorer=fuzz.token_sort_ratio)
        results.append({
            "input": item,
            "match": match,
            "score": score,
            "confident": score >= threshold,
        })
    return results


def map_cost_codes(
    df: pd.DataFrame,
    column: str,
    template_items: List[str],
    threshold: int = 70,
) -> pd.DataFrame:
    """
    Add a 'mapped_item' column with fuzzy-matched template cost codes.
    Items below threshold keep their original value with a flag.
    """
    df = df.copy()
    unique_items = df[column].dropna().unique().tolist()
    matches = fuzzy_match_cost_codes(unique_items, template_items, threshold)
    mapping = {}
    flags = {}
    for m in matches:
        if m["confident"]:
            mapping[m["input"]] = m["match"]
            flags[m["input"]] = False
        else:
            mapping[m["input"]] = m["input"]  # keep original
            flags[m["input"]] = True

    df["mapped_item"] = df[column].map(mapping)
    df["fuzzy_flag"] = df[column].map(flags)
    return df
