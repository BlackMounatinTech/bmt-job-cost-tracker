"""
Activity — audit trail of every text, photo, receipt, and CO logged to JCT.
Filterable by job, person, and type.
"""

from bootstrap import bootstrap
bootstrap()

import streamlit as st

from data.store import get_projects, get_actuals, get_change_orders

st.title("Activity")
st.caption("Everything your team has texted in. The audit trail.")

projects = get_projects()
if projects.empty:
    st.info("No jobs loaded yet.")
    st.stop()

# ── Filters ─────────────────────────────────────────────────────────
c1, c2, c3 = st.columns([2, 2, 2])
with c1:
    job_filter = st.selectbox("Job", ["All"] + projects["project_name"].tolist())
with c2:
    kind_filter = st.selectbox(
        "Type",
        ["All", "Receipt", "Verbal CO", "Hours", "Incident"],
    )
with c3:
    person_filter = st.selectbox(
        "From",
        ["Everyone", "Foreman", "Ops Manager", "Owner"],
    )

st.markdown("")

# ── Unified activity feed (real data; SMS ingest will add to this once wired) ──
events = []

actuals = get_actuals()
if not actuals.empty:
    for _, r in actuals.iterrows():
        events.append({
            "date": str(r.get("date", "")),
            "kind": "Receipt",
            "project": r["project_name"],
            "summary": f"{r.get('line_item', '')} · {r.get('vendor') or 'material'}",
            "amount": float(r.get("actual_amount") or 0),
            "person": r.get("approver") or "—",
        })

cos = get_change_orders()
if not cos.empty:
    for _, r in cos.iterrows():
        label = "Verbal CO" if r.get("status") == "pending" else "Change Order"
        events.append({
            "date": str(r.get("date_submitted", "")),
            "kind": label,
            "project": r["project_name"],
            "summary": r.get("description", ""),
            "amount": float(r.get("cost_impact") or 0),
            "person": "—",
        })

events.sort(key=lambda e: e["date"], reverse=True)

# Apply filters
if job_filter != "All":
    events = [e for e in events if e["project"] == job_filter]
if kind_filter != "All":
    events = [e for e in events if e["kind"] == kind_filter or (kind_filter == "Verbal CO" and e["kind"] in ("Verbal CO", "Change Order"))]

# ── Render ──────────────────────────────────────────────────────────
if not events:
    st.markdown(
        """<div style="
            background: #111827;
            border: 1px solid #1e293b;
            border-radius: 12px;
            padding: 14px 18px;
            color: #64748b;
            font-size: 13px;
        ">Nothing matches those filters.</div>""",
        unsafe_allow_html=True,
    )
    st.stop()


def _icon(kind: str) -> tuple:
    return {
        "Receipt":      ("▣", "#94a3b8"),
        "Verbal CO":    ("◆", "#ff6b35"),
        "Change Order": ("◆", "#22c55e"),
        "Hours":        ("●", "#22c55e"),
        "Incident":     ("▲", "#ef4444"),
    }.get(kind, ("·", "#64748b"))


for ev in events[:80]:
    glyph, color = _icon(ev["kind"])
    st.markdown(
        f"""<div style="
            background: #111827;
            border: 1px solid #1e293b;
            border-left: 3px solid {color};
            border-radius: 12px;
            padding: 12px 18px;
            margin-bottom: 6px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
        ">
            <div style="display: flex; gap: 14px; align-items: center; min-width: 0;">
                <div style="color: {color}; font-size: 16px;">{glyph}</div>
                <div style="min-width: 0;">
                    <div style="color: #f1f5f9; font-weight: 600; font-size: 13px;">{ev['summary']}</div>
                    <div style="color: #64748b; font-size: 11px; margin-top: 2px; text-transform: uppercase; letter-spacing: 0.06em;">
                        {ev['kind']} &nbsp;·&nbsp; {ev['project']} &nbsp;·&nbsp; {ev['date']}
                    </div>
                </div>
            </div>
            <div style="color: #e2e8f0; font-weight: 700; font-size: 14px; white-space: nowrap;">${ev['amount']:,.0f}</div>
        </div>""",
        unsafe_allow_html=True,
    )

st.caption(f"Showing {min(80, len(events))} of {len(events)} events.")
