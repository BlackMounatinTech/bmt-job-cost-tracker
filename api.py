"""
FastAPI backend for BMT Job Cost Tracker.
Provides REST API endpoints for data access and reporting.
"""

import os
import sys
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import Response
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from data.store import (
    get_projects, get_project_summary, get_budget_vs_actual,
    get_change_orders,
    create_project, add_change_order, update_change_order_status,
)
from tools.cost_calculations import (
    category_breakdown, phase_breakdown, detect_all_outliers, forecast_project,
)
from tools.report_generator import (
    generate_project_cost_report_pdf, generate_portfolio_summary_pdf,
)

app = FastAPI(
    title="BMT Job Cost Tracker API",
    description="REST API for construction job cost tracking",
    version="1.0.0",
)

# ── Auth ────────────────────────────────────────────────────────────
API_TOKEN = os.getenv("BMT_API_TOKEN")
if not API_TOKEN:
    raise RuntimeError(
        "BMT_API_TOKEN is not set. Generate one with `openssl rand -hex 32` "
        "and add it to .env before starting the API."
    )


async def verify_token(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    token = authorization.replace("Bearer ", "")
    if token != API_TOKEN:
        raise HTTPException(status_code=403, detail="Invalid token")
    return token


# ── Models ──────────────────────────────────────────────────────────

class ProjectCreate(BaseModel):
    project_name: str
    project_id: str
    contract_value: float
    original_budget: float


class ChangeOrderCreate(BaseModel):
    project_name: str
    co_number: str
    description: str
    cost_impact: float
    phase: str = ""
    schedule_impact_days: int = 0


class ChangeOrderUpdate(BaseModel):
    status: str  # approved, rejected


# ── Endpoints ───────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "service": "BMT Job Cost Tracker"}


# Projects
@app.get("/api/projects")
async def list_projects(token: str = Depends(verify_token)):
    projects = get_projects()
    return projects.to_dict(orient="records")


@app.get("/api/projects/summary")
async def portfolio_summary(token: str = Depends(verify_token)):
    summary = get_project_summary()
    return summary.to_dict(orient="records")


@app.get("/api/projects/{project_name}")
async def project_detail(project_name: str, token: str = Depends(verify_token)):
    summary = get_project_summary(project_name)
    if summary.empty:
        raise HTTPException(status_code=404, detail="Project not found")
    return summary.iloc[0].to_dict()


@app.post("/api/projects")
async def create_new_project(data: ProjectCreate, token: str = Depends(verify_token)):
    create_project(data.project_name, data.project_id, data.contract_value, data.original_budget)
    return {"message": "Project created", "project_id": data.project_id}


# Budget vs Actual
@app.get("/api/projects/{project_name}/budget-vs-actual")
async def budget_vs_actual(project_name: str, token: str = Depends(verify_token)):
    merged = get_budget_vs_actual(project_name)
    if merged.empty:
        raise HTTPException(status_code=404, detail="No data found")
    return merged.to_dict(orient="records")


@app.get("/api/projects/{project_name}/by-phase")
async def by_phase(project_name: str, token: str = Depends(verify_token)):
    merged = get_budget_vs_actual(project_name)
    breakdown = phase_breakdown(merged)
    return breakdown.to_dict(orient="records")


@app.get("/api/projects/{project_name}/by-category")
async def by_category(project_name: str, token: str = Depends(verify_token)):
    merged = get_budget_vs_actual(project_name)
    breakdown = category_breakdown(merged)
    return breakdown.to_dict(orient="records")


# Change Orders
@app.get("/api/change-orders")
async def list_change_orders(
    project_name: Optional[str] = None,
    token: str = Depends(verify_token),
):
    cos = get_change_orders(project_name)
    return cos.to_dict(orient="records")


@app.post("/api/change-orders")
async def create_change_order(data: ChangeOrderCreate, token: str = Depends(verify_token)):
    from datetime import datetime
    add_change_order({
        "project_name": data.project_name,
        "co_number": data.co_number,
        "description": data.description,
        "cost_impact": data.cost_impact,
        "phase": data.phase,
        "status": "pending",
        "schedule_impact_days": data.schedule_impact_days,
        "date_submitted": datetime.now().strftime("%Y-%m-%d"),
        "date_approved": "",
    })
    return {"message": "Change order created", "co_number": data.co_number}


@app.put("/api/change-orders/{co_number}")
async def update_co_status(
    co_number: str,
    data: ChangeOrderUpdate,
    token: str = Depends(verify_token),
):
    if data.status not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Status must be 'approved' or 'rejected'")
    update_change_order_status(co_number, data.status)
    return {"message": f"CO {co_number} updated to {data.status}"}


# Outlier Detection
@app.get("/api/projects/{project_name}/outliers")
async def project_outliers(project_name: str, token: str = Depends(verify_token)):
    merged = get_budget_vs_actual(project_name)
    outliers = detect_all_outliers(merged)
    if outliers.empty:
        return []
    return outliers.to_dict(orient="records")


# Forecast
@app.get("/api/projects/{project_name}/forecast")
async def project_forecast(
    project_name: str,
    pct_complete: float = 0.5,
    token: str = Depends(verify_token),
):
    summary = get_project_summary(project_name)
    if summary.empty:
        raise HTTPException(status_code=404, detail="Project not found")
    proj = summary.iloc[0]
    forecast = forecast_project(proj["original_budget"], proj["total_actual"], pct_complete)
    return forecast


# Reports
@app.get("/api/reports/portfolio/pdf")
async def portfolio_pdf(token: str = Depends(verify_token)):
    summary = get_project_summary()
    pdf_bytes = generate_portfolio_summary_pdf(summary)
    return Response(content=pdf_bytes, media_type="application/pdf")


@app.get("/api/reports/project/{project_name}/pdf")
async def project_pdf(project_name: str, token: str = Depends(verify_token)):
    summary = get_project_summary(project_name)
    if summary.empty:
        raise HTTPException(status_code=404, detail="Project not found")
    proj = summary.iloc[0].to_dict()
    merged = get_budget_vs_actual(project_name)
    cos = get_change_orders(project_name)
    pdf_bytes = generate_project_cost_report_pdf(project_name, proj, merged, cos)
    return Response(content=pdf_bytes, media_type="application/pdf")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
