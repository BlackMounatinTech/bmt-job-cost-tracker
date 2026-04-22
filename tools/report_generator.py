"""
Report generation for BMT Job Cost Tracker.
Produces PDF and Excel reports in formats bonding companies and accountants expect.
"""

import io
import pandas as pd
from fpdf import FPDF
from datetime import datetime


# ── PDF Report Generator ────────────────────────────────────────────

class CostReportPDF(FPDF):
    """Custom PDF for construction cost reports."""

    def __init__(self):
        super().__init__(orientation="L", unit="mm", format="letter")
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.cell(0, 8, "Black Mountain Technologies Inc.", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.cell(0, 5, "Job Cost Report", new_x="LMARGIN", new_y="NEXT")
        self.cell(
            0, 5,
            f"Generated: {datetime.now().strftime('%B %d, %Y')}",
            new_x="LMARGIN", new_y="NEXT",
        )
        self.line(10, self.get_y() + 2, self.w - 10, self.get_y() + 2)
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, title: str):
        self.set_font("Helvetica", "B", 11)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def add_table(self, headers: list, rows: list, col_widths: list = None):
        """Add a formatted table."""
        if col_widths is None:
            available = self.w - 20
            col_widths = [available / len(headers)] * len(headers)

        # Header row
        self.set_font("Helvetica", "B", 8)
        self.set_fill_color(40, 40, 50)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, str(h), border=1, fill=True, align="C")
        self.ln()

        # Data rows
        self.set_font("Helvetica", "", 7)
        self.set_text_color(0, 0, 0)
        fill = False
        for row in rows:
            if fill:
                self.set_fill_color(240, 240, 240)
            else:
                self.set_fill_color(255, 255, 255)

            for i, val in enumerate(row):
                align = "R" if isinstance(val, (int, float)) else "L"
                self.cell(
                    col_widths[i], 6,
                    _fmt(val),
                    border=1, fill=True, align=align,
                )
            self.ln()
            fill = not fill


def _fmt(val) -> str:
    """Format a value for display."""
    if isinstance(val, float):
        if abs(val) >= 1000:
            return f"${val:,.0f}"
        if abs(val) < 1:
            return f"{val:.1%}"
        return f"${val:,.2f}"
    return str(val) if val is not None else ""


def generate_project_cost_report_pdf(
    project_name: str,
    summary: dict,
    merged_df: pd.DataFrame,
    change_orders_df: pd.DataFrame,
) -> bytes:
    """Generate a single-project cost report PDF. Returns bytes."""
    pdf = CostReportPDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    # Project header
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, project_name, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # Summary box
    pdf.section_title("Project Summary")
    summary_rows = [
        ["Original Budget", f"${summary.get('total_budget', 0):,.0f}"],
        ["Approved Change Orders", f"${summary.get('approved_cos', 0):,.0f}"],
        ["Adjusted Budget", f"${summary.get('adjusted_budget', 0):,.0f}"],
        ["Actual Cost to Date", f"${summary.get('total_actual', 0):,.0f}"],
        ["Variance (Original)", f"${summary.get('variance', 0):,.0f}"],
        ["Variance %", f"{summary.get('variance_pct', 0):.1%}"],
        ["Status", summary.get("variance_status", "").upper()],
    ]
    for label, value in summary_rows:
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(60, 6, label, border=0)
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(60, 6, value, border=0, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4)

    # Budget vs Actual by line item
    if not merged_df.empty:
        pdf.section_title("Budget vs Actual Detail")
        headers = ["Phase", "Category", "Line Item", "Budget", "Actual", "Variance", "Var %", "Status"]
        col_widths = [35, 30, 55, 30, 30, 30, 20, 20]
        rows = []
        for _, r in merged_df.iterrows():
            rows.append([
                r.get("phase", ""),
                r.get("cost_category", ""),
                r.get("line_item", ""),
                r.get("budgeted_amount", 0),
                r.get("actual_amount", 0),
                r.get("variance", 0),
                r.get("variance_pct", 0),
                r.get("variance_status", "").upper(),
            ])
        pdf.add_table(headers, rows, col_widths)

    # Change Orders
    if not change_orders_df.empty:
        pdf.add_page()
        pdf.section_title("Change Orders")
        headers = ["CO #", "Description", "Amount", "Phase", "Status", "Schedule Impact", "Submitted", "Approved"]
        col_widths = [25, 65, 25, 30, 22, 28, 28, 28]
        rows = []
        for _, r in change_orders_df.iterrows():
            rows.append([
                r.get("co_number", ""),
                str(r.get("description", ""))[:50],
                r.get("cost_impact", 0),
                r.get("phase", ""),
                r.get("status", "").upper(),
                f"{r.get('schedule_impact_days', 0)} days",
                r.get("date_submitted", ""),
                r.get("date_approved", ""),
            ])
        pdf.add_table(headers, rows, col_widths)

    return bytes(pdf.output())


def generate_portfolio_summary_pdf(project_summaries: pd.DataFrame) -> bytes:
    """Generate a portfolio-level summary PDF."""
    pdf = CostReportPDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, "Portfolio Cost Summary", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # Totals
    total_budget = project_summaries["original_budget"].sum()
    total_actual = project_summaries["total_actual"].sum()
    total_variance = total_actual - total_budget

    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Total Budget: ${total_budget:,.0f}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Total Actual: ${total_actual:,.0f}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, f"Total Variance: ${total_variance:,.0f}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Project table
    headers = ["Project", "Budget", "Actual", "Variance", "Var %", "Status"]
    col_widths = [70, 40, 40, 40, 25, 25]
    rows = []
    for _, r in project_summaries.iterrows():
        rows.append([
            r.get("project_name", ""),
            r.get("original_budget", 0),
            r.get("total_actual", 0),
            r.get("variance", 0),
            r.get("variance_pct", 0),
            r.get("variance_status", "").upper(),
        ])
    pdf.add_table(headers, rows, col_widths)

    return bytes(pdf.output())


# ── Excel Report Generator ──────────────────────────────────────────

def generate_project_cost_report_excel(
    project_name: str,
    summary: dict,
    merged_df: pd.DataFrame,
    change_orders_df: pd.DataFrame,
) -> bytes:
    """Generate a project cost report as Excel. Returns bytes."""
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        # Summary sheet
        summary_data = pd.DataFrame([{
            "Metric": k.replace("_", " ").title(),
            "Value": v,
        } for k, v in summary.items()])
        summary_data.to_excel(writer, sheet_name="Summary", index=False)

        # Detail sheet
        if not merged_df.empty:
            detail = merged_df[
                ["phase", "cost_category", "line_item", "budgeted_amount",
                 "actual_amount", "variance", "variance_pct", "variance_status"]
            ].copy()
            detail.columns = [
                "Phase", "Category", "Line Item", "Budget",
                "Actual", "Variance", "Variance %", "Status",
            ]
            detail.to_excel(writer, sheet_name="Budget vs Actual", index=False)

        # Change orders sheet
        if not change_orders_df.empty:
            change_orders_df.to_excel(writer, sheet_name="Change Orders", index=False)

    # Format the workbook
    output.seek(0)
    return output.getvalue()


def generate_portfolio_excel(project_summaries: pd.DataFrame) -> bytes:
    """Generate portfolio summary as Excel."""
    output = io.BytesIO()
    display = project_summaries.copy()
    display.columns = [c.replace("_", " ").title() for c in display.columns]

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        display.to_excel(writer, sheet_name="Portfolio Summary", index=False)

    output.seek(0)
    return output.getvalue()


# ── WIP Schedule ────────────────────────────────────────────────────

_WIP_COLUMNS = [
    ("project_name", "Project"),
    ("contract_value", "Contract"),
    ("approved_cos", "Approved COs"),
    ("revised_contract", "Revised Contract"),
    ("adjusted_budget", "Total Est. Cost"),
    ("costs_to_date", "Costs to Date"),
    ("est_cost_to_complete", "Cost to Complete"),
    ("est_cost_at_completion", "EAC"),
    ("pct_complete", "% Complete"),
    ("earned_revenue", "Earned Revenue"),
    ("billed_to_date", "Billed to Date"),
    ("over_under_billed", "Over/(Under) Billed"),
    ("backlog", "Backlog"),
]


def generate_wip_schedule_pdf(wip_df: pd.DataFrame) -> bytes:
    """Generate a WIP schedule PDF in the format surety/bonding companies expect."""
    pdf = CostReportPDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, "Work-in-Progress Schedule", new_x="LMARGIN", new_y="NEXT")
    as_of = wip_df.attrs.get("as_of_date") if hasattr(wip_df, "attrs") else ""
    if as_of:
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 5, f"As of {as_of}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    if wip_df.empty:
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, "No projects to report.", new_x="LMARGIN", new_y="NEXT")
        return bytes(pdf.output())

    totals = {
        "contract_value": wip_df["contract_value"].sum(),
        "approved_cos": wip_df["approved_cos"].sum(),
        "revised_contract": wip_df["revised_contract"].sum(),
        "adjusted_budget": wip_df["adjusted_budget"].sum(),
        "costs_to_date": wip_df["costs_to_date"].sum(),
        "est_cost_to_complete": wip_df["est_cost_to_complete"].sum(),
        "est_cost_at_completion": wip_df["est_cost_at_completion"].sum(),
        "earned_revenue": wip_df["earned_revenue"].sum(),
        "billed_to_date": wip_df["billed_to_date"].sum(),
        "over_under_billed": wip_df["over_under_billed"].sum(),
        "backlog": wip_df["backlog"].sum(),
    }

    headers = [label for _, label in _WIP_COLUMNS]
    # landscape letter = 279.4mm wide, minus 20 margin = 259.4
    col_widths = [42, 18, 18, 22, 22, 20, 20, 20, 14, 20, 18, 20, 18]

    rows = []
    for _, r in wip_df.iterrows():
        rows.append([
            str(r["project_name"])[:26],
            r["contract_value"], r["approved_cos"], r["revised_contract"],
            r["adjusted_budget"], r["costs_to_date"], r["est_cost_to_complete"],
            r["est_cost_at_completion"],
            r["pct_complete"],
            r["earned_revenue"], r["billed_to_date"], r["over_under_billed"],
            r["backlog"],
        ])
    rows.append([
        "TOTAL",
        totals["contract_value"], totals["approved_cos"], totals["revised_contract"],
        totals["adjusted_budget"], totals["costs_to_date"], totals["est_cost_to_complete"],
        totals["est_cost_at_completion"],
        "",
        totals["earned_revenue"], totals["billed_to_date"], totals["over_under_billed"],
        totals["backlog"],
    ])
    pdf.add_table(headers, rows, col_widths)

    return bytes(pdf.output())


def generate_wip_schedule_excel(wip_df: pd.DataFrame) -> bytes:
    """WIP schedule as Excel with friendly column headers."""
    output = io.BytesIO()
    if wip_df.empty:
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            pd.DataFrame({"Note": ["No projects"]}).to_excel(
                writer, sheet_name="WIP Schedule", index=False
            )
        output.seek(0)
        return output.getvalue()

    display = wip_df[[c for c, _ in _WIP_COLUMNS]].copy()
    display.columns = [label for _, label in _WIP_COLUMNS]
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        display.to_excel(writer, sheet_name="WIP Schedule", index=False)
    output.seek(0)
    return output.getvalue()
