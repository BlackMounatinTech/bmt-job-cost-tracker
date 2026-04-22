"""
Reports — One-click PDF and Excel exports.
"""

from bootstrap import bootstrap
bootstrap()

import streamlit as st

from data.store import (
    get_projects, get_project_summary, get_budget_vs_actual,
    get_change_orders, wip_schedule,
)
from tools.report_generator import (
    generate_project_cost_report_pdf,
    generate_project_cost_report_excel,
    generate_portfolio_summary_pdf,
    generate_portfolio_excel,
    generate_wip_schedule_pdf,
    generate_wip_schedule_excel,
)

st.title("Reports")
st.markdown("One-click export for bonding companies, accountants, and ownership.")

projects = get_projects()
if projects.empty:
    st.info("No jobs loaded.")
    st.stop()

st.markdown("")

# ── All Jobs Summary ────────────────────────────────────────────────
st.subheader("All Jobs Summary")

summary = get_project_summary()
if not summary.empty:
    st.dataframe(
        summary[["project_name", "original_budget", "total_actual", "variance", "variance_pct", "variance_status"]],
        use_container_width=True,
        column_config={
            "project_name": "Job",
            "original_budget": st.column_config.NumberColumn("Budget", format="$%,.0f"),
            "total_actual": st.column_config.NumberColumn("Actual", format="$%,.0f"),
            "variance": st.column_config.NumberColumn("Variance", format="$%,.0f"),
            "variance_pct": st.column_config.NumberColumn("Var %", format="%.1f%%"),
            "variance_status": "Status",
        },
        hide_index=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "Download Summary PDF",
            generate_portfolio_summary_pdf(summary),
            "jobs_summary.pdf",
            "application/pdf",
            type="primary",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            "Download Summary Excel",
            generate_portfolio_excel(summary),
            "jobs_summary.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

st.markdown("---")

# ── Single-Job Report ───────────────────────────────────────────────
st.subheader("Job Cost Report")

selected = st.selectbox("Select Job", projects["project_name"].tolist())

if selected:
    proj_summary = get_project_summary(selected)
    if not proj_summary.empty:
        proj = proj_summary.iloc[0].to_dict()
        merged = get_budget_vs_actual(selected)
        cos = get_change_orders(selected)

        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                "Download Job PDF",
                generate_project_cost_report_pdf(selected, proj, merged, cos),
                f"{selected.replace(' ', '_')}_report.pdf",
                "application/pdf",
                type="primary",
                use_container_width=True,
            )
        with col2:
            st.download_button(
                "Download Job Excel",
                generate_project_cost_report_excel(selected, proj, merged, cos),
                f"{selected.replace(' ', '_')}_report.xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

st.markdown("---")

# ── WIP Schedule ────────────────────────────────────────────────────
st.subheader("WIP Schedule")
st.caption("Work-in-progress report for bonding and surety.")

wip = wip_schedule()
if not wip.empty:
    display = wip[[
        "project_name", "contract_value", "approved_cos", "revised_contract",
        "adjusted_budget", "costs_to_date", "est_cost_to_complete",
        "est_cost_at_completion", "pct_complete", "earned_revenue",
        "billed_to_date", "over_under_billed", "backlog",
    ]].copy()

    display.columns = [
        "Job", "Contract", "Approved COs", "Revised Contract",
        "Total Est. Cost", "Costs to Date", "Cost to Complete",
        "EAC", "% Complete", "Earned Revenue",
        "Billed to Date", "Over/(Under) Billed", "Backlog",
    ]

    st.dataframe(
        display,
        use_container_width=True,
        column_config={
            "Contract": st.column_config.NumberColumn(format="$%,.0f"),
            "Approved COs": st.column_config.NumberColumn(format="$%,.0f"),
            "Revised Contract": st.column_config.NumberColumn(format="$%,.0f"),
            "Total Est. Cost": st.column_config.NumberColumn(format="$%,.0f"),
            "Costs to Date": st.column_config.NumberColumn(format="$%,.0f"),
            "Cost to Complete": st.column_config.NumberColumn(format="$%,.0f"),
            "EAC": st.column_config.NumberColumn(format="$%,.0f"),
            "% Complete": st.column_config.NumberColumn(format="%.0f%%"),
            "Earned Revenue": st.column_config.NumberColumn(format="$%,.0f"),
            "Billed to Date": st.column_config.NumberColumn(format="$%,.0f"),
            "Over/(Under) Billed": st.column_config.NumberColumn(format="$%,.0f"),
            "Backlog": st.column_config.NumberColumn(format="$%,.0f"),
        },
        hide_index=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "Download WIP PDF",
            generate_wip_schedule_pdf(wip),
            "wip_schedule.pdf",
            "application/pdf",
            type="primary",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            "Download WIP Excel",
            generate_wip_schedule_excel(wip),
            "wip_schedule.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

st.markdown("---")

# ── Change Order Log ────────────────────────────────────────────────
st.subheader("Change Order Log")

cos = get_change_orders()
if not cos.empty:
    st.download_button(
        "Download CO Log (CSV)",
        cos.to_csv(index=False),
        "change_order_log.csv",
        "text/csv",
    )
