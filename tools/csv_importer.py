"""
CSV/Excel import handler for BMT Job Cost Tracker.
Reads files, detects format, validates, and returns clean DataFrames.
"""

import pandas as pd
import io
from pathlib import Path
from tools.data_validation import (
    validate_budget_import,
    validate_actuals_import,
    validate_change_order_import,
    validate_timecard_import,
)


# ── Column Name Normalization ───────────────────────────────────────

COLUMN_ALIASES = {
    # Budget
    "budget": "budgeted_amount",
    "budget_amount": "budgeted_amount",
    "budgeted": "budgeted_amount",
    "estimated_amount": "budgeted_amount",
    "estimate": "budgeted_amount",
    # Actuals
    "actual": "actual_amount",
    "cost": "actual_amount",
    "amount": "actual_amount",
    "spent": "actual_amount",
    "total_cost": "actual_amount",
    # Common fields
    "project": "project_name",
    "proj_name": "project_name",
    "proj": "project_name",
    "category": "cost_category",
    "cost_code": "cost_category",
    "item": "line_item",
    "line": "line_item",
    "line_description": "line_item",
    # Change orders
    "co_num": "co_number",
    "co_no": "co_number",
    "change_order_number": "co_number",
    "impact": "cost_impact",
    "co_amount": "cost_impact",
    "schedule_days": "schedule_impact_days",
    "days_impact": "schedule_impact_days",
}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names: lowercase, strip, apply aliases."""
    df = df.copy()
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    df = df.rename(columns=COLUMN_ALIASES)
    return df


# ── File Reading ────────────────────────────────────────────────────

def read_file(file_or_path, sheet_name=0) -> pd.DataFrame:
    """
    Read a CSV or Excel file into a DataFrame.
    Accepts file path (str/Path), file-like object, or bytes.
    """
    if isinstance(file_or_path, (str, Path)):
        path = Path(file_or_path)
        if path.suffix.lower() in (".xlsx", ".xls"):
            df = pd.read_excel(path, sheet_name=sheet_name)
        else:
            df = pd.read_csv(path)
    elif hasattr(file_or_path, "name"):
        # Streamlit UploadedFile
        name = file_or_path.name
        if name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file_or_path, sheet_name=sheet_name)
        else:
            df = pd.read_csv(file_or_path)
    elif isinstance(file_or_path, bytes):
        df = pd.read_csv(io.BytesIO(file_or_path))
    else:
        df = pd.read_csv(file_or_path)

    return normalize_columns(df)


# ── Import Pipelines ───────────────────────────────────────────────

def import_budget(file_or_path, sheet_name=0) -> dict:
    """
    Full budget import pipeline: read -> normalize -> validate -> return.
    Returns: {"valid": bool, "errors": [...], "warnings": [...], "data": DataFrame}
    """
    try:
        df = read_file(file_or_path, sheet_name)
    except Exception as e:
        return {"valid": False, "errors": [f"File read error: {str(e)}"], "warnings": [], "data": None}

    result = validate_budget_import(df)
    return {
        "valid": result["valid"],
        "errors": result["errors"],
        "warnings": result["warnings"],
        "data": result["cleaned"] if result["valid"] else df,
    }


def import_actuals(file_or_path, sheet_name=0) -> dict:
    """Full actuals import pipeline."""
    try:
        df = read_file(file_or_path, sheet_name)
    except Exception as e:
        return {"valid": False, "errors": [f"File read error: {str(e)}"], "warnings": [], "data": None}

    result = validate_actuals_import(df)
    return {
        "valid": result["valid"],
        "errors": result["errors"],
        "warnings": result["warnings"],
        "data": result["cleaned"] if result["valid"] else df,
    }


def import_change_orders(file_or_path, sheet_name=0) -> dict:
    """Full change order import pipeline."""
    try:
        df = read_file(file_or_path, sheet_name)
    except Exception as e:
        return {"valid": False, "errors": [f"File read error: {str(e)}"], "warnings": [], "data": None}

    result = validate_change_order_import(df)
    return {
        "valid": result["valid"],
        "errors": result["errors"],
        "warnings": result["warnings"],
        "data": result["cleaned"] if result["valid"] else df,
    }


def import_timecards(file_or_path, sheet_name=0) -> dict:
    """Full timecard import pipeline."""
    try:
        df = read_file(file_or_path, sheet_name)
    except Exception as e:
        return {"valid": False, "errors": [f"File read error: {str(e)}"], "warnings": [], "data": None}

    result = validate_timecard_import(df)
    return {
        "valid": result["valid"],
        "errors": result["errors"],
        "warnings": result["warnings"],
        "data": result["cleaned"] if result["valid"] else df,
    }


def detect_import_type(df: pd.DataFrame) -> str:
    """
    Auto-detect what type of data a file contains based on columns present.
    Returns: 'budget', 'actuals', 'change_orders', 'timecards', or 'unknown'
    """
    cols = set(df.columns)

    if "budgeted_amount" in cols:
        return "budget"
    if "co_number" in cols or "change_order" in cols.union({"co_num"}):
        return "change_orders"
    if "hours" in cols and "hourly_rate" in cols:
        return "timecards"
    if "actual_amount" in cols or "date" in cols:
        return "actuals"

    return "unknown"
