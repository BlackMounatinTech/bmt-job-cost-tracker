"""
Change Orders — Track, approve, reject.
"""

from bootstrap import bootstrap
bootstrap()

from datetime import datetime

import streamlit as st

from data.store import (
    get_projects, get_change_orders, add_change_order,
    update_change_order_status, delete_change_order,
)

st.title("Change Orders")

projects = get_projects()
if projects.empty:
    st.info("No projects loaded.")
    st.stop()

cos = get_change_orders()

# ── Summary ─────────────────────────────────────────────────────────
if not cos.empty:
    approved = cos[cos["status"] == "approved"]
    pending = cos[cos["status"] == "pending"]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Approved", f"${approved['cost_impact'].sum():,.0f}", delta=f"{len(approved)} orders")
    with col2:
        st.metric("Pending", f"${pending['cost_impact'].sum():,.0f}", delta=f"{len(pending)} orders")
    with col3:
        total_days = approved["schedule_impact_days"].sum()
        st.metric("Schedule Impact", f"{total_days} days")

    st.markdown("")

# ── Pending Approvals ───────────────────────────────────────────────
pending = cos[cos["status"] == "pending"] if not cos.empty else cos

if not pending.empty:
    st.subheader("Pending Approvals")

    for _, co in pending.iterrows():
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([4, 2, 1, 1, 1])
            with col1:
                st.markdown(f"**{co['co_number']}** · {co['description']}")
                st.caption(f"{co['project_name']} · {co['phase']} · Submitted {co['date_submitted']}")
            with col2:
                st.markdown(f"**${co['cost_impact']:,.0f}** · {co['schedule_impact_days']} days")
            with col3:
                if st.button("Approve", key=f"a_{co['co_number']}"):
                    update_change_order_status(co["co_number"], "approved")
                    st.rerun()
            with col4:
                if st.button("Reject", key=f"r_{co['co_number']}"):
                    update_change_order_status(co["co_number"], "rejected")
                    st.rerun()
            with col5:
                if st.button("Delete", key=f"d_{co['co_number']}"):
                    delete_change_order(co["co_number"])
                    st.rerun()

    st.markdown("---")

# ── All Change Orders ───────────────────────────────────────────────
st.subheader("All Change Orders")

filter_proj = st.selectbox(
    "Filter by Project",
    ["All"] + projects["project_name"].tolist(),
)

display = cos if filter_proj == "All" else cos[cos["project_name"] == filter_proj]

if not display.empty:
    st.dataframe(
        display[["project_name", "co_number", "description", "cost_impact",
                 "status", "schedule_impact_days", "date_submitted", "date_approved"]],
        use_container_width=True,
        column_config={
            "cost_impact": st.column_config.NumberColumn("Amount", format="$%,.0f"),
        },
        hide_index=True,
    )

    with st.expander("Delete a change order"):
        to_delete = st.selectbox(
            "Select CO to delete",
            [""] + display["co_number"].tolist(),
            key="delete_co_select",
        )
        if to_delete and st.button(f"Delete {to_delete}", type="secondary"):
            delete_change_order(to_delete)
            st.success(f"Deleted {to_delete}.")
            st.rerun()
else:
    st.info("No change orders to show.")

# ── New CO Form ─────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Submit Change Order")

with st.form("new_co"):
    col1, col2 = st.columns(2)
    with col1:
        co_project = st.selectbox("Project", projects["project_name"].tolist())
        co_number = st.text_input("CO Number (e.g. CO-006)")
        co_desc = st.text_area("Description", height=80)
    with col2:
        co_amount = st.number_input("Cost Impact ($)", step=1000.0)
        co_phase = st.text_input("Phase")
        co_days = st.number_input("Schedule Impact (days)", min_value=0, step=1)

    if st.form_submit_button("Submit"):
        if not co_number or not co_desc:
            st.error("CO number and description required.")
        else:
            add_change_order({
                "project_name": co_project,
                "co_number": co_number,
                "description": co_desc,
                "cost_impact": co_amount,
                "phase": co_phase,
                "status": "pending",
                "schedule_impact_days": int(co_days),
                "date_submitted": datetime.now().strftime("%Y-%m-%d"),
                "date_approved": "",
            })
            st.success(f"CO {co_number} submitted.")
            st.rerun()
