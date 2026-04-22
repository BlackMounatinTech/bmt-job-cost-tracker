"""
Data persistence layer for BMT Job Cost Tracker.
MVP uses CSV files with Parquet as optional high-performance format.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).parent.parent / "data" / "projects"


def _ensure_dir():
    """Ensure the data directory exists."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _csv_path(name: str) -> Path:
    return DATA_DIR / f"{name}.csv"


# ── Schema Definitions ──────────────────────────────────────────────

PROJECTS_COLS = {
    "project_name": "str",
    "project_id": "str",
    "contract_value": "float64",
    "original_budget": "float64",
    "adjusted_budget": "float64",
    "phase": "str",
    "status": "str",
    "created_date": "str",
    "pct_complete": "float64",    # 0.0–1.0, manually entered
    "billed_to_date": "float64",  # cumulative amount billed to owner
}

BUDGET_COLS = {
    "project_name": "str",
    "phase": "str",
    "cost_category": "str",
    "line_item": "str",
    "budgeted_amount": "float64",
}

ACTUALS_COLS = {
    "project_name": "str",
    "phase": "str",
    "cost_category": "str",
    "line_item": "str",
    "actual_amount": "float64",
    "date": "str",
    "vendor": "str",
    "description": "str",
    "approver": "str",
}

CHANGE_ORDERS_COLS = {
    "project_name": "str",
    "co_number": "str",
    "description": "str",
    "cost_impact": "float64",
    "phase": "str",
    "status": "str",
    "schedule_impact_days": "Int64",
    "date_submitted": "str",
    "date_approved": "str",
}

TIMECARDS_COLS = {
    "project_name": "str",
    "worker_name": "str",
    "date": "str",
    "hours": "float64",
    "phase": "str",
    "hourly_rate": "float64",
    "overtime_hours": "float64",
    "crew": "str",
    "labor_cost": "float64",
    "overtime_cost": "float64",
}

MATERIALS_COLS = {
    "project_name": "str",
    "material": "str",
    "quantity": "float64",
    "unit_cost": "float64",
    "phase": "str",
    "vendor": "str",
    "order_date": "str",
    "delivery_date": "str",
    "status": "str",
    "total_cost": "float64",
    "lead_time_days": "Int64",
    "delivery_risk": "str",
}

SCHEDULE_COLS = {
    "project_name": "str",
    "task_name": "str",
    "phase": "str",
    "planned_start": "str",
    "planned_end": "str",
    "actual_start": "str",
    "actual_end": "str",
    "pct_complete": "float64",
    "planned_duration": "Int64",
    "start_slip_days": "Int64",
    "end_slip_days": "Int64",
    "projected_end": "str",
    "projected_slip_days": "Int64",
}

TABLES = {
    "projects": PROJECTS_COLS,
    "budget_items": BUDGET_COLS,
    "actuals": ACTUALS_COLS,
    "change_orders": CHANGE_ORDERS_COLS,
    "timecards": TIMECARDS_COLS,
    "materials": MATERIALS_COLS,
    "schedule": SCHEDULE_COLS,
}


# ── Read / Write ────────────────────────────────────────────────────

def _empty_df(schema: dict) -> pd.DataFrame:
    """Create an empty DataFrame with the correct dtypes."""
    df = pd.DataFrame(columns=list(schema.keys()))
    for col, dtype in schema.items():
        if dtype == "Int64":
            df[col] = pd.array([], dtype="Int64")
        elif dtype == "float64":
            df[col] = pd.array([], dtype="float64")
        else:
            df[col] = pd.array([], dtype="object")
    return df


def load_table(name: str) -> pd.DataFrame:
    """Load a CSV table. Returns empty DataFrame if file doesn't exist."""
    _ensure_dir()
    path = _csv_path(name)
    schema = TABLES.get(name, {})
    if not path.exists():
        return _empty_df(schema)
    df = pd.read_csv(path, dtype={k: v for k, v in schema.items() if v == "str"})
    # Coerce numeric columns
    for col, dtype in schema.items():
        if col in df.columns:
            if dtype == "float64":
                df[col] = pd.to_numeric(df[col], errors="coerce")
            elif dtype == "Int64":
                df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    return df


def save_table(name: str, df: pd.DataFrame):
    """Save a DataFrame as CSV."""
    _ensure_dir()
    df.to_csv(_csv_path(name), index=False)


def append_rows(name: str, new_rows: pd.DataFrame):
    """Append rows to an existing table."""
    existing = load_table(name)
    combined = pd.concat([existing, new_rows], ignore_index=True)
    save_table(name, combined)


def delete_rows(name: str, mask: pd.Series):
    """Delete rows matching a boolean mask."""
    df = load_table(name)
    df = df[~mask].reset_index(drop=True)
    save_table(name, df)


# ── Project CRUD ────────────────────────────────────────────────────

def get_projects() -> pd.DataFrame:
    return load_table("projects")


def get_project(project_id: str) -> Optional[pd.Series]:
    df = get_projects()
    match = df[df["project_id"] == project_id]
    if match.empty:
        return None
    return match.iloc[0]


def create_project(
    project_name: str,
    project_id: str,
    contract_value: float,
    original_budget: float,
    status: str = "active",
) -> pd.DataFrame:
    row = pd.DataFrame([{
        "project_name": project_name,
        "project_id": project_id,
        "contract_value": contract_value,
        "original_budget": original_budget,
        "adjusted_budget": original_budget,
        "phase": "",
        "status": status,
        "created_date": datetime.now().strftime("%Y-%m-%d"),
        "pct_complete": 0.0,
        "billed_to_date": 0.0,
    }])
    append_rows("projects", row)
    return row


def update_project(project_name: str, **fields) -> bool:
    """Update arbitrary fields on a project. Returns True if a row was updated."""
    df = load_table("projects")
    mask = df["project_name"] == project_name
    if not mask.any():
        return False
    for key, value in fields.items():
        if key in df.columns:
            df.loc[mask, key] = value
    save_table("projects", df)
    return True


def delete_project(project_name: str) -> bool:
    """Delete a project and every related row (budget, actuals, COs, etc.)."""
    projects = load_table("projects")
    if not (projects["project_name"] == project_name).any():
        return False
    for table in TABLES:
        df = load_table(table)
        if "project_name" in df.columns and not df.empty:
            df = df[df["project_name"] != project_name].reset_index(drop=True)
            save_table(table, df)
    return True


def update_project_adjusted_budget(project_name: str):
    """Recalculate adjusted budget = original + approved COs."""
    projects = load_table("projects")
    cos = load_table("change_orders")
    approved = cos[(cos["project_name"] == project_name) & (cos["status"] == "approved")]
    co_total = approved["cost_impact"].sum() if not approved.empty else 0.0
    mask = projects["project_name"] == project_name
    if mask.any():
        projects.loc[mask, "adjusted_budget"] = (
            projects.loc[mask, "original_budget"].values[0] + co_total
        )
        save_table("projects", projects)


# ── Budget Items ────────────────────────────────────────────────────

def get_budget_items(project_name: str = None) -> pd.DataFrame:
    df = load_table("budget_items")
    if project_name:
        df = df[df["project_name"] == project_name]
    return df


def add_budget_items(items: pd.DataFrame):
    append_rows("budget_items", items)


# ── Actuals ─────────────────────────────────────────────────────────

def get_actuals(project_name: str = None) -> pd.DataFrame:
    df = load_table("actuals")
    if project_name:
        df = df[df["project_name"] == project_name]
    return df


def add_actuals(items: pd.DataFrame):
    append_rows("actuals", items)


# ── Change Orders ───────────────────────────────────────────────────

def get_change_orders(project_name: str = None) -> pd.DataFrame:
    df = load_table("change_orders")
    if project_name:
        df = df[df["project_name"] == project_name]
    return df


def add_change_order(co: dict):
    row = pd.DataFrame([co])
    append_rows("change_orders", row)
    if co.get("status") == "approved":
        update_project_adjusted_budget(co["project_name"])


def update_change_order_status(co_number: str, new_status: str):
    df = load_table("change_orders")
    mask = df["co_number"] == co_number
    if mask.any():
        df.loc[mask, "status"] = new_status
        if new_status == "approved":
            df.loc[mask, "date_approved"] = datetime.now().strftime("%Y-%m-%d")
        save_table("change_orders", df)
        project_name = df.loc[mask, "project_name"].values[0]
        update_project_adjusted_budget(project_name)


def delete_change_order(co_number: str) -> bool:
    """Delete a change order and recompute the affected project's adjusted budget."""
    df = load_table("change_orders")
    mask = df["co_number"] == co_number
    if not mask.any():
        return False
    project_name = df.loc[mask, "project_name"].values[0]
    df = df[~mask].reset_index(drop=True)
    save_table("change_orders", df)
    update_project_adjusted_budget(project_name)
    return True


# ── Timecards ───────────────────────────────────────────────────────

def get_timecards(project_name: str = None) -> pd.DataFrame:
    df = load_table("timecards")
    if project_name:
        df = df[df["project_name"] == project_name]
    return df


# ── Materials ───────────────────────────────────────────────────────

def get_materials(project_name: str = None) -> pd.DataFrame:
    df = load_table("materials")
    if project_name:
        df = df[df["project_name"] == project_name]
    return df


# ── Schedule ────────────────────────────────────────────────────────

def get_schedule(project_name: str = None) -> pd.DataFrame:
    df = load_table("schedule")
    if project_name:
        df = df[df["project_name"] == project_name]
    return df


# ── Merged Views ────────────────────────────────────────────────────

def get_budget_vs_actual(project_name: str = None) -> pd.DataFrame:
    """
    Merge budget and actuals on composite key.
    Outer join so unbudgeted actuals surface as over-budget rows
    (budgeted_amount=0) instead of being silently dropped.
    """
    budget = get_budget_items(project_name)
    actuals = get_actuals(project_name)

    merge_keys = ["project_name", "phase", "cost_category", "line_item"]

    if actuals.empty and budget.empty:
        return budget.assign(
            actual_amount=pd.Series(dtype=float),
            variance=pd.Series(dtype=float),
            variance_pct=pd.Series(dtype=float),
            variance_status=pd.Series(dtype=object),
        )

    if actuals.empty:
        merged = budget.copy()
        merged["actual_amount"] = 0.0
    else:
        actuals_agg = (
            actuals.groupby(merge_keys, as_index=False)["actual_amount"].sum()
        )
        merged = budget.merge(actuals_agg, on=merge_keys, how="outer")
        merged["budgeted_amount"] = merged["budgeted_amount"].fillna(0.0)
        merged["actual_amount"] = merged["actual_amount"].fillna(0.0)

    merged["variance"] = merged["actual_amount"] - merged["budgeted_amount"]
    # Unbudgeted lines: every dollar spent is 100% over. Flag as red.
    merged["variance_pct"] = np.where(
        merged["budgeted_amount"] != 0,
        merged["variance"] / merged["budgeted_amount"],
        np.where(merged["actual_amount"] > 0, 1.0, 0.0),
    )
    merged["variance_status"] = merged["variance_pct"].apply(_rag_status)

    return merged


def _rag_status(pct: float) -> str:
    """RAG status based on variance percentage."""
    if pct <= 0.05:
        return "green"
    elif pct <= 0.10:
        return "yellow"
    else:
        return "red"


def wip_schedule(as_of_date: str = None) -> pd.DataFrame:
    """
    Work-in-progress schedule — the standard deliverable for sureties/bonding.

    Columns:
      - revised_contract = contract_value + approved COs
      - pct_complete_cost = cost-based completion (actuals / adjusted_budget)
      - pct_complete = manual override if set, else cost-based
      - earned_revenue = pct_complete * revised_contract
      - est_cost_to_complete = adjusted_budget - actuals (floored at 0)
      - est_cost_at_completion = actuals + est_cost_to_complete
      - over_under_billed = billed_to_date - earned_revenue
         (positive = over-billed; negative = under-billed / backlog at risk)
      - backlog = revised_contract - earned_revenue
    """
    from datetime import datetime as _dt

    projects = get_projects()
    if projects.empty:
        return pd.DataFrame()

    budget = load_table("budget_items")
    actuals = load_table("actuals")
    cos = load_table("change_orders")

    rows = []
    for _, proj in projects.iterrows():
        pname = proj["project_name"]
        contract_value = float(proj.get("contract_value") or 0)
        billed = float(proj.get("billed_to_date") or 0)
        manual_pct = proj.get("pct_complete")
        try:
            manual_pct = float(manual_pct) if pd.notna(manual_pct) else None
        except (TypeError, ValueError):
            manual_pct = None

        p_budget = budget[budget["project_name"] == pname]["budgeted_amount"].sum()
        p_actual = actuals[actuals["project_name"] == pname]["actual_amount"].sum()
        p_cos_approved = cos[
            (cos["project_name"] == pname) & (cos["status"] == "approved")
        ]["cost_impact"].sum()

        adjusted_budget = p_budget + p_cos_approved
        revised_contract = contract_value + p_cos_approved

        pct_cost = min(1.0, p_actual / adjusted_budget) if adjusted_budget else 0.0
        pct = manual_pct if manual_pct is not None and manual_pct > 0 else pct_cost
        pct = max(0.0, min(1.0, pct))

        earned_revenue = pct * revised_contract
        est_cost_to_complete = max(0.0, adjusted_budget - p_actual)
        est_cost_at_completion = p_actual + est_cost_to_complete
        over_under_billed = billed - earned_revenue
        backlog = max(0.0, revised_contract - earned_revenue)

        rows.append({
            "project_name": pname,
            "project_id": proj["project_id"],
            "status": proj["status"],
            "contract_value": contract_value,
            "approved_cos": p_cos_approved,
            "revised_contract": revised_contract,
            "adjusted_budget": adjusted_budget,
            "costs_to_date": p_actual,
            "pct_complete": pct,
            "pct_complete_source": "manual" if manual_pct is not None and manual_pct > 0 else "cost",
            "earned_revenue": earned_revenue,
            "billed_to_date": billed,
            "over_under_billed": over_under_billed,
            "est_cost_to_complete": est_cost_to_complete,
            "est_cost_at_completion": est_cost_at_completion,
            "backlog": backlog,
        })

    df = pd.DataFrame(rows)
    df.attrs["as_of_date"] = as_of_date or _dt.now().strftime("%Y-%m-%d")
    return df


def get_project_summary(project_name: str = None) -> pd.DataFrame:
    """Get project-level cost summary."""
    projects = get_projects()
    if project_name:
        projects = projects[projects["project_name"] == project_name]

    budget = get_budget_items()
    actuals = get_actuals()
    cos = get_change_orders()

    summaries = []
    for _, proj in projects.iterrows():
        pname = proj["project_name"]
        p_budget = budget[budget["project_name"] == pname]["budgeted_amount"].sum()
        p_actual = actuals[actuals["project_name"] == pname]["actual_amount"].sum()
        p_cos_approved = cos[
            (cos["project_name"] == pname) & (cos["status"] == "approved")
        ]["cost_impact"].sum()
        p_cos_pending = cos[
            (cos["project_name"] == pname) & (cos["status"] == "pending")
        ]["cost_impact"].sum()

        adjusted = p_budget + p_cos_approved
        variance = p_actual - p_budget
        adj_variance = p_actual - adjusted
        variance_pct = variance / p_budget if p_budget else 0.0
        adj_variance_pct = adj_variance / adjusted if adjusted else 0.0

        summaries.append({
            "project_name": pname,
            "project_id": proj["project_id"],
            "status": proj["status"],
            "contract_value": proj["contract_value"],
            "original_budget": p_budget,
            "approved_cos": p_cos_approved,
            "pending_cos": p_cos_pending,
            "adjusted_budget": adjusted,
            "total_actual": p_actual,
            "variance": variance,
            "variance_pct": variance_pct,
            "adjusted_variance": adj_variance,
            "adjusted_variance_pct": adj_variance_pct,
            "variance_status": _rag_status(variance_pct),
        })

    return pd.DataFrame(summaries)
