"""
BMT Job Cost Tracker — Home
Black Mountain Technologies Inc.
"""

import streamlit as st

st.set_page_config(
    page_title="BMT Job Cost Tracker",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

from bootstrap import bootstrap
bootstrap()

from datetime import datetime, timedelta

from data.store import (
    get_projects, get_project_summary,
    get_change_orders, get_actuals,
)

projects = get_projects()

# ── No Data State ───────────────────────────────────────────────────
if projects.empty:
    st.title("Welcome to BMT Job Cost Tracker")
    st.markdown("Get started by loading your job data or trying the demo.")

    st.markdown("")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Connect QuickBooks")
        st.markdown("Head to **Settings** to connect QuickBooks and add your foremen's phone numbers.")
    with col2:
        st.markdown("#### Try the Demo")
        st.markdown("Load 3 sample jobs to see how everything works.")
        if st.button("Load Demo Data"):
            from data.seed_data import seed
            seed()
            st.rerun()

    st.stop()


# ── Helper: today's pulse (proxy built from actuals + COs as a stand-in
#    until real SMS/photo ingest is wired via Twilio) ─────────────────
def _today_pulse():
    today = datetime.now().date()
    cutoff = today - timedelta(days=1)
    events = []

    actuals = get_actuals()
    if not actuals.empty:
        actuals = actuals.copy()
        actuals["date"] = actuals["date"].astype(str)
        recent = actuals[actuals["date"] >= str(cutoff)].tail(6)
        for _, r in recent.iterrows():
            events.append({
                "time": r["date"],
                "kind": "receipt",
                "project": r["project_name"],
                "summary": f"{r.get('line_item', '')} · {r.get('vendor') or 'material'}",
                "amount": float(r["actual_amount"] or 0),
            })

    cos = get_change_orders()
    if not cos.empty:
        cos = cos.copy()
        recent_cos = cos[cos["status"] == "pending"].head(3)
        for _, r in recent_cos.iterrows():
            events.append({
                "time": r.get("date_submitted", ""),
                "kind": "verbal_co",
                "project": r["project_name"],
                "summary": r.get("description", ""),
                "amount": float(r.get("cost_impact") or 0),
            })

    return events[:6]


def _pulse_icon(kind: str) -> str:
    return {
        "receipt": "▣",
        "verbal_co": "◆",
        "hours": "●",
        "incident": "▲",
    }.get(kind, "·")


def _pulse_color(kind: str) -> str:
    return {
        "receipt": "#94a3b8",
        "verbal_co": "#ff6b35",
        "hours": "#22c55e",
        "incident": "#ef4444",
    }.get(kind, "#64748b")


summary = get_project_summary()

# ── 1. Recent activity ──────────────────────────────────────────────
st.title("Recent Activity")
st.caption("Latest receipts, verbal COs, and logs on your jobs. Once SMS ingest is live, end-of-day texts land here in real time.")

pulse = _today_pulse()
if pulse:
    for ev in pulse:
        color = _pulse_color(ev["kind"])
        icon = _pulse_icon(ev["kind"])
        st.markdown(
            f"""<div style="
                background: #111827;
                border: 1px solid #1e293b;
                border-left: 3px solid {color};
                border-radius: 12px;
                padding: 10px 16px;
                margin-bottom: 6px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 12px;
            ">
                <div style="display: flex; align-items: center; gap: 12px; min-width: 0;">
                    <div style="color: {color}; font-size: 14px;">{icon}</div>
                    <div style="min-width: 0;">
                        <div style="color: #f1f5f9; font-size: 13px; font-weight: 600;">{ev['summary']}</div>
                        <div style="color: #64748b; font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; margin-top: 2px;">{ev['project']} &nbsp;·&nbsp; {ev['time']}</div>
                    </div>
                </div>
                <div style="color: #e2e8f0; font-weight: 700; font-size: 14px; white-space: nowrap;">${ev['amount']:,.0f}</div>
            </div>""",
            unsafe_allow_html=True,
        )
else:
    st.markdown(
        """<div style="
            background: #111827;
            border: 1px solid #1e293b;
            border-radius: 12px;
            padding: 14px 18px;
            color: #64748b;
            font-size: 13px;
        ">Nothing in from crews yet today.</div>""",
        unsafe_allow_html=True,
    )

st.markdown("")

# ── 2. Weekly approvals needed ──────────────────────────────────────
st.subheader("Weekly Approvals")

# Placeholder counts — wired to real foreman sign-off data once SMS ingest lives.
foremen_total = 3
foremen_done = 1
foremen_pending = foremen_total - foremen_done

st.markdown(
    f"""<div style="
        background: linear-gradient(135deg, #ff6b3515 0%, #ff6b3508 100%);
        border: 1px solid #1e293b;
        border-left: 3px solid #ff6b35;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 6px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
    ">
        <div>
            <div style="color: #f1f5f9; font-weight: 600; font-size: 14px;">{foremen_pending} of {foremen_total} foremen haven't signed off this week</div>
            <div style="color: #94a3b8; font-size: 12px; margin-top: 2px;">Nothing pushes to QuickBooks until they approve.</div>
        </div>
        <span style="
            background: #ff6b35;
            color: white;
            font-size: 11px;
            font-weight: 700;
            padding: 6px 14px;
            border-radius: 6px;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        ">Nudge Crews</span>
    </div>""",
    unsafe_allow_html=True,
)

st.markdown("")

# ── 3. JCT value — what's been captured that needs action ──────────
st.subheader("Captured, Waiting for You")
st.caption("Value JCT has flagged for you to review or send. Once SMS ingest is live, this fills from the foreman's daily pulse automatically.")

cos = get_change_orders()
pending_cos = cos[cos["status"] == "pending"] if not cos.empty else cos
pending_value = float(pending_cos["cost_impact"].sum()) if not pending_cos.empty else 0.0
pending_count = int(len(pending_cos)) if not pending_cos.empty else 0

approved = cos[cos["status"] == "approved"] if not cos.empty else cos
approved_count = int(len(approved)) if not approved.empty else 0

actuals = get_actuals()
receipt_count = int(len(actuals)) if not actuals.empty else 0

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Pending CO Value", f"${pending_value:,.0f}")
with c2:
    st.metric("Drafts to Send", pending_count)
with c3:
    st.metric("Receipts on File", receipt_count)
with c4:
    st.metric("Approved COs", approved_count)

st.markdown("")

# ── 4. Active jobs ──────────────────────────────────────────────────
st.subheader("Active Jobs")

rag_config = {
    "green":  {"color": "#22c55e", "label": "On Track"},
    "yellow": {"color": "#f59e0b", "label": "Watch"},
    "red":    {"color": "#ef4444", "label": "Over Budget"},
}

for _, row in summary.iterrows():
    rag = rag_config.get(row["variance_status"], rag_config["green"])

    st.markdown(
        f"""<div style="
            background: linear-gradient(135deg, #111827 0%, #1a1f2e 100%);
            border: 1px solid #1e293b;
            border-left: 4px solid {rag['color']};
            border-radius: 16px;
            padding: 18px 22px;
            margin-bottom: 12px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 16px;
            transition: all 0.2s;
        ">
            <div style="min-width: 220px;">
                <div style="color: #f1f5f9; font-weight: 600; font-size: 16px; letter-spacing: -0.01em;">{row['project_name']}</div>
                <div style="color: #64748b; font-size: 11px; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 500;">
                    Budget ${row['original_budget']:,.0f}{f" &nbsp;·&nbsp; COs ${row['approved_cos']:,.0f}" if row.get('approved_cos', 0) > 0 else ""}
                </div>
            </div>
            <div style="display: flex; gap: 28px; align-items: center; flex-wrap: wrap;">
                <div style="text-align: right;">
                    <div style="color: #64748b; font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600;">Spent</div>
                    <div style="color: #f1f5f9; font-weight: 700; font-size: 17px;">${row['total_actual']:,.0f}</div>
                </div>
                <div style="text-align: right;">
                    <div style="color: #64748b; font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em; font-weight: 600;">Variance</div>
                    <div style="color: {rag['color']}; font-weight: 700; font-size: 17px;">${row['variance']:,.0f} ({row['variance_pct']:.1%})</div>
                </div>
                <span style="
                    background: {rag['color']};
                    color: white;
                    font-size: 10px;
                    font-weight: 700;
                    padding: 4px 10px;
                    border-radius: 4px;
                    text-transform: uppercase;
                    letter-spacing: 0.04em;
                ">{rag['label']}</span>
            </div>
        </div>""",
        unsafe_allow_html=True,
    )

# ── 5. Alerts / action items ────────────────────────────────────────
st.markdown("")
st.subheader("Needs Your Eyes")

alerts = []
pending_cos = cos[cos["status"] == "pending"] if not cos.empty else cos
if not pending_cos.empty:
    alerts.append({
        "color": "#ff6b35",
        "title": f"{len(pending_cos)} draft change orders ready to send",
        "detail": f"${pending_cos['cost_impact'].sum():,.0f} total. Review in Change Orders.",
    })

if summary["variance_status"].eq("red").any():
    red_jobs = summary[summary["variance_status"] == "red"]["project_name"].tolist()
    alerts.append({
        "color": "#ef4444",
        "title": f"{len(red_jobs)} job{'s' if len(red_jobs) > 1 else ''} over budget",
        "detail": ", ".join(red_jobs),
    })

if alerts:
    for a in alerts:
        st.markdown(
            f"""<div style="
                background: #111827;
                border: 1px solid #1e293b;
                border-left: 4px solid {a['color']};
                border-radius: 12px;
                padding: 12px 18px;
                margin-bottom: 8px;
            ">
                <div style="color: #f1f5f9; font-weight: 600; font-size: 14px;">{a['title']}</div>
                <div style="color: #94a3b8; font-size: 12px; margin-top: 2px;">{a['detail']}</div>
            </div>""",
            unsafe_allow_html=True,
        )
else:
    st.markdown(
        """<div style="
            background: #111827;
            border: 1px solid #1e293b;
            border-radius: 12px;
            padding: 12px 18px;
            color: #64748b;
            font-size: 13px;
        ">Nothing needs your attention right now.</div>""",
        unsafe_allow_html=True,
    )
