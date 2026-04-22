"""
Project Detail — Pick a project, see where the money is. Edit, forecast, delete.
"""

from bootstrap import bootstrap
bootstrap()

import streamlit as st
import plotly.graph_objects as go

from data.store import (
    get_projects, get_budget_vs_actual, get_change_orders,
    get_project_summary, update_project, delete_project,
)
from tools.cost_calculations import phase_breakdown, forecast_cpi

st.title("Jobs")

projects = get_projects()
if projects.empty:
    st.info("No jobs loaded yet.")
    st.stop()

selected = st.selectbox("Select Job", projects["project_name"].tolist())
if not selected:
    st.stop()

proj_row = projects[projects["project_name"] == selected].iloc[0]
summary = get_project_summary(selected)
if summary.empty:
    st.warning("No data for this job.")
    st.stop()

proj = summary.iloc[0]
merged = get_budget_vs_actual(selected)
cos = get_change_orders(selected)

st.markdown("")

# ── Headline metrics ────────────────────────────────────────────────
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Budget", f"${proj['original_budget']:,.0f}")
with col2:
    st.metric("Spent to Date", f"${proj['total_actual']:,.0f}")
with col3:
    rag = proj["variance_status"]
    delta_color = {"green": "normal", "yellow": "off", "red": "inverse"}.get(rag, "normal")
    st.metric(
        "Variance",
        f"${proj['variance']:,.0f}",
        delta=f"{proj['variance_pct']:.1%}",
        delta_color=delta_color,
    )

if proj.get("approved_cos", 0) > 0:
    co1, co2 = st.columns(2)
    with co1:
        st.metric("Approved Change Orders", f"${proj['approved_cos']:,.0f}")
    with co2:
        st.metric("Adjusted Budget", f"${proj['adjusted_budget']:,.0f}")

st.markdown("")

# ── Edit job details ────────────────────────────────────────────
with st.expander("Edit job details", expanded=False):
    with st.form(f"edit_{selected}"):
        c1, c2, c3 = st.columns(3)
        with c1:
            new_contract = st.number_input(
                "Contract Value ($)",
                value=float(proj_row.get("contract_value") or 0),
                step=10_000.0,
            )
        with c2:
            pct_raw = proj_row.get("pct_complete")
            try:
                pct_default = float(pct_raw) * 100 if pct_raw and float(pct_raw) > 0 else 0.0
            except (TypeError, ValueError):
                pct_default = 0.0
            new_pct = st.number_input(
                "% Complete",
                min_value=0.0, max_value=100.0,
                value=pct_default,
                step=5.0,
            )
        with c3:
            new_billed = st.number_input(
                "Billed to Date ($)",
                value=float(proj_row.get("billed_to_date") or 0),
                step=10_000.0,
            )

        c4, c5 = st.columns(2)
        with c4:
            new_status = st.selectbox(
                "Status",
                ["active", "on_hold", "closed"],
                index=["active", "on_hold", "closed"].index(proj_row.get("status") or "active"),
            )
        with c5:
            st.markdown("")  # spacer

        if st.form_submit_button("Save changes", type="primary"):
            update_project(
                selected,
                contract_value=new_contract,
                pct_complete=new_pct / 100.0,
                billed_to_date=new_billed,
                status=new_status,
            )
            st.success("Updated.")
            st.rerun()

# ── Forecast ────────────────────────────────────────────────────────
pct_complete_raw = proj_row.get("pct_complete") or 0
try:
    pct_complete = float(pct_complete_raw)
except (TypeError, ValueError):
    pct_complete = 0.0

if pct_complete > 0 and proj["original_budget"] > 0 and proj["total_actual"] > 0:
    fc = forecast_cpi(
        budget_total=float(proj["adjusted_budget"] or proj["original_budget"]),
        actual_total=float(proj["total_actual"]),
        pct_complete=pct_complete,
    )
    f1, f2, f3 = st.columns(3)
    f1.metric("Forecast at Completion", f"${fc['forecast']:,.0f}")
    forecast_delta = f"{fc['forecast_variance_pct']:.1%}"
    f2.metric(
        "Forecast Variance",
        f"${fc['forecast_variance']:,.0f}",
        delta=forecast_delta,
        delta_color="inverse" if fc["forecast_variance"] > 0 else "normal",
    )
    f3.metric("CPI", f"{fc['cpi']:.2f}", help="Cost Performance Index. <1.0 = overspending.")
    st.caption(f"Forecast confidence: **{fc['confidence']}** (based on {pct_complete:.0%} complete).")
    st.markdown("")

# ── Cost by Phase ───────────────────────────────────────────────────
if not merged.empty:
    phase_data = phase_breakdown(merged)
    if not phase_data.empty:
        st.subheader("Cost by Phase")
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Budget",
            x=phase_data["phase"],
            y=phase_data["budgeted"],
            marker_color="#334155",
        ))

        actual_colors = []
        for _, r in phase_data.iterrows():
            pct = r["variance_pct"]
            if pct > 0.10:
                actual_colors.append("#ef4444")
            elif pct > 0.05:
                actual_colors.append("#f59e0b")
            else:
                actual_colors.append("#22c55e")

        fig.add_trace(go.Bar(
            name="Actual",
            x=phase_data["phase"],
            y=phase_data["actual"],
            marker_color=actual_colors,
        ))
        fig.update_layout(
            barmode="group",
            height=350,
            margin=dict(t=10, b=40, l=60, r=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            font=dict(color="#cbd5e1", size=12),
            yaxis=dict(tickformat="$,.0f", gridcolor="#1e293b", color="#94a3b8"),
            xaxis=dict(color="#94a3b8"),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, use_container_width=True)

st.markdown("")

# ── Line Items Table with search ────────────────────────────────────
if not merged.empty:
    st.subheader("Line Item Detail")

    fc1, fc2, fc3 = st.columns([3, 2, 2])
    with fc1:
        search = st.text_input("Search", placeholder="Filter by line item, vendor, or category...")
    with fc2:
        phase_filter = st.selectbox(
            "Phase",
            ["All"] + sorted(merged["phase"].dropna().unique().tolist()),
        )
    with fc3:
        status_filter = st.selectbox(
            "Status",
            ["All", "green", "yellow", "red"],
        )

    filtered = merged.copy()
    if search:
        needle = search.lower()
        mask = (
            filtered["line_item"].astype(str).str.lower().str.contains(needle, na=False)
            | filtered["cost_category"].astype(str).str.lower().str.contains(needle, na=False)
            | filtered["phase"].astype(str).str.lower().str.contains(needle, na=False)
        )
        filtered = filtered[mask]
    if phase_filter != "All":
        filtered = filtered[filtered["phase"] == phase_filter]
    if status_filter != "All":
        filtered = filtered[filtered["variance_status"] == status_filter]

    display = filtered[
        ["phase", "cost_category", "line_item", "budgeted_amount",
         "actual_amount", "variance", "variance_pct", "variance_status"]
    ].copy()
    display.columns = ["Phase", "Category", "Line Item", "Budget", "Actual", "Variance", "Var %", "Status"]

    st.dataframe(
        display,
        use_container_width=True,
        column_config={
            "Budget": st.column_config.NumberColumn(format="$%,.0f"),
            "Actual": st.column_config.NumberColumn(format="$%,.0f"),
            "Variance": st.column_config.NumberColumn(format="$%,.0f"),
            "Var %": st.column_config.NumberColumn(format="%.1f%%"),
        },
        height=400,
        hide_index=True,
    )

# ── Change Orders ───────────────────────────────────────────────────
if not cos.empty:
    st.markdown("")
    st.subheader("Change Orders")
    st.dataframe(
        cos[["co_number", "description", "cost_impact", "status", "schedule_impact_days", "date_submitted"]],
        use_container_width=True,
        column_config={
            "cost_impact": st.column_config.NumberColumn("Amount", format="$%,.0f"),
        },
        hide_index=True,
    )

# ── Delete job ──────────────────────────────────────────────────────
st.markdown("---")
with st.expander("Danger zone"):
    st.caption(f"Delete {selected!r} and every related budget item, actual, and change order. This cannot be undone.")
    confirm = st.text_input("Type the job name to confirm", key=f"del_confirm_{selected}")
    if st.button("Delete job", type="secondary"):
        if confirm == selected:
            delete_project(selected)
            st.success(f"Deleted {selected}.")
            st.rerun()
        else:
            st.error("Job name didn't match.")
