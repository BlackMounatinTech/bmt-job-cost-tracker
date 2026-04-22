"""
Settings — connect QuickBooks, manage phone numbers and team, import data.
"""

from bootstrap import bootstrap
bootstrap()

import streamlit as st
import pandas as pd

from tools.csv_importer import import_budget, import_actuals, import_change_orders, read_file, detect_import_type
from data.store import add_budget_items, add_actuals, add_change_order, create_project

st.title("Settings")
st.caption("Connect QuickBooks, add your team, manage data.")

# ── QuickBooks connection ───────────────────────────────────────────
st.subheader("QuickBooks")

qb_connected = False  # wired to real Intuit OAuth token state once integration lives

if qb_connected:
    st.markdown(
        """<div style="
            background: #111827;
            border: 1px solid #1e293b;
            border-left: 3px solid #22c55e;
            border-radius: 12px;
            padding: 14px 18px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        ">
            <div>
                <div style="color: #f1f5f9; font-weight: 600;">Connected to QuickBooks Online</div>
                <div style="color: #94a3b8; font-size: 12px; margin-top: 2px;">Last sync: never</div>
            </div>
            <span style="background: #22c55e; color: white; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 4px; text-transform: uppercase;">Active</span>
        </div>""",
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """<div style="
            background: #111827;
            border: 1px solid #1e293b;
            border-left: 3px solid #ff6b35;
            border-radius: 12px;
            padding: 16px 20px;
        ">
            <div style="color: #f1f5f9; font-weight: 600; font-size: 14px;">QuickBooks not connected yet</div>
            <div style="color: #cbd5e1; font-size: 13px; margin-top: 6px; line-height: 1.5;">
                Connect once. JCT will push receipts, hours, and change orders into QuickBooks automatically.
                No double-entry. Your bookkeeper opens QuickBooks biweekly and everything is already there.
            </div>
        </div>""",
        unsafe_allow_html=True,
    )
    st.button("Connect QuickBooks", type="primary", disabled=True,
              help="Intuit OAuth integration. Coming in the next build.")
    st.caption("QuickBooks Online first. Desktop via Web Connector coming after.")

st.markdown("")

# ── JCT phone number ────────────────────────────────────────────────
st.subheader("Your JCT Phone Number")

st.markdown(
    """<div style="
        background: #111827;
        border: 1px solid #1e293b;
        border-left: 3px solid #ff6b35;
        border-radius: 12px;
        padding: 16px 20px;
    ">
        <div style="color: #64748b; font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600;">Your Crew Texts This Number</div>
        <div style="color: #94a3b8; font-weight: 500; font-size: 22px; margin-top: 6px; font-variant-numeric: tabular-nums;">Provisioning pending</div>
        <div style="color: #cbd5e1; font-size: 12px; margin-top: 8px; line-height: 1.5;">
            When SMS ingest goes live, your dedicated JCT number shows here. Foremen save it as "JCT" and
            text end-of-day updates, receipt photos, and verbal change orders. Nothing to install.
        </div>
    </div>""",
    unsafe_allow_html=True,
)
st.caption("Twilio-backed SMS + MMS. Coming in the next build.")

st.markdown("")

# ── Team (who can text JCT) ─────────────────────────────────────────
st.subheader("Team")
st.caption("Only these phone numbers can submit to JCT. Crew members can't. They hand things to the foreman.")

with st.expander("Add someone to the whitelist", expanded=False):
    with st.form("add_person"):
        c1, c2, c3 = st.columns([2, 2, 2])
        with c1:
            name = st.text_input("Name")
        with c2:
            phone = st.text_input("Phone", placeholder="+1 (555) 123-4567")
        with c3:
            role = st.selectbox("Role", ["Foreman", "Ops Manager", "Owner"])
        if st.form_submit_button("Add to whitelist"):
            st.info(f"Would add {name or '(no name)'} ({role}) at {phone or '(no phone)'}. Team-management table coming with the SMS integration.")

# Sample roster — shown as a format preview. Real team data persists once the schema is wired.
st.caption("Sample roster for layout preview. Live team management arrives with the SMS integration.")
roster = pd.DataFrame([
    {"Name": "Sample Foreman",       "Role": "Foreman",      "Phone": "+1 (555) 000-0001", "Status": "Demo"},
    {"Name": "Sample Foreman 2",     "Role": "Foreman",      "Phone": "+1 (555) 000-0002", "Status": "Demo"},
    {"Name": "Sample Ops Manager",   "Role": "Ops Manager",  "Phone": "+1 (555) 000-0003", "Status": "Demo"},
])
st.dataframe(roster, use_container_width=True, hide_index=True)

st.markdown("")

# ── Data (import + templates) ───────────────────────────────────────
st.subheader("Data")

with st.expander("Import CSV or Excel", expanded=False):
    st.caption("Migrate existing budget, actuals, or change-order data.")

    import_type = st.selectbox(
        "What are you importing?",
        ["Auto-Detect", "Budget", "Actuals", "Change Orders"],
    )

    uploaded = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])

    if uploaded is not None:
        try:
            raw_df = read_file(uploaded)
            st.markdown("**Preview**")
            st.dataframe(raw_df.head(10), use_container_width=True)
            st.caption(f"{len(raw_df)} rows")

            if import_type == "Auto-Detect":
                detected = detect_import_type(raw_df)
                if detected == "unknown":
                    st.warning("Couldn't auto-detect. Pick the type above.")
                    st.stop()
                st.info(f"Detected: **{detected.replace('_', ' ').title()}**")
                import_type = {
                    "budget": "Budget",
                    "actuals": "Actuals",
                    "change_orders": "Change Orders",
                }.get(detected, import_type)
        except Exception as e:
            st.error(f"Error reading file: {e}")
            st.stop()

        uploaded.seek(0)

        if import_type == "Budget":
            result = import_budget(uploaded)
        elif import_type == "Actuals":
            result = import_actuals(uploaded)
        elif import_type == "Change Orders":
            result = import_change_orders(uploaded)
        else:
            st.stop()

        if result["errors"]:
            for err in result["errors"]:
                st.error(err)

        if result["warnings"]:
            with st.expander(f"{len(result['warnings'])} warnings"):
                for w in result["warnings"]:
                    st.warning(w)

        if result["valid"] and result["data"] is not None:
            st.success("Validation passed.")

            if st.button("Confirm Import", type="primary"):
                try:
                    if import_type == "Budget":
                        add_budget_items(result["data"])
                        st.success(f"Imported {len(result['data'])} budget items.")
                    elif import_type == "Actuals":
                        add_actuals(result["data"])
                        st.success(f"Imported {len(result['data'])} cost entries.")
                    elif import_type == "Change Orders":
                        for _, row in result["data"].iterrows():
                            add_change_order(row.to_dict())
                        st.success(f"Imported {len(result['data'])} change orders.")
                except Exception as e:
                    st.error(f"Import failed: {e}")

with st.expander("Create a new job", expanded=False):
    with st.form("new_project"):
        col1, col2 = st.columns(2)
        with col1:
            proj_name = st.text_input("Job Name")
            proj_id = st.text_input("Job ID")
        with col2:
            contract_val = st.number_input("Contract Value ($)", min_value=0.0, step=10000.0)
            budget = st.number_input("Original Budget ($)", min_value=0.0, step=10000.0)

        if st.form_submit_button("Create Job"):
            if not proj_name or not proj_id:
                st.error("Name and ID are required.")
            else:
                create_project(proj_name, proj_id, contract_val, budget)
                st.success(f"**{proj_name}** created.")
                st.rerun()

with st.expander("Download CSV templates", expanded=False):
    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            "Budget template",
            pd.DataFrame({
                "project_name": ["My Job"], "phase": ["Sitework"],
                "cost_category": ["Labor"], "line_item": ["Excavation Labor"],
                "budgeted_amount": [100000],
            }).to_csv(index=False),
            "budget_template.csv", "text/csv",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            "Actuals template",
            pd.DataFrame({
                "project_name": ["My Job"], "phase": ["Sitework"],
                "cost_category": ["Labor"], "line_item": ["Excavation Labor"],
                "actual_amount": [105000], "date": ["2026-04-21"],
                "vendor": ["ABC Contractor"], "description": [""], "approver": [""],
            }).to_csv(index=False),
            "actuals_template.csv", "text/csv",
            use_container_width=True,
        )
    with col3:
        st.download_button(
            "Change Order template",
            pd.DataFrame({
                "project_name": ["My Job"], "co_number": ["CO-001"],
                "description": ["Owner change"], "cost_impact": [25000],
                "phase": ["Structural"], "status": ["pending"],
                "schedule_impact_days": [5], "date_submitted": ["2026-04-21"],
                "date_approved": [""],
            }).to_csv(index=False),
            "co_template.csv", "text/csv",
            use_container_width=True,
        )

with st.expander("Load demo data", expanded=False):
    st.caption("Overwrites any existing data. Use only for a clean demo.")
    if st.button("Reseed demo", type="secondary"):
        from data.seed_data import seed
        seed()
        st.success("Demo data seeded.")
        st.rerun()
