# Workflow: Generate Reports

## Objective
Produce PDF and Excel reports for project cost status, portfolio summary, variance analysis, and change order logs. Formatted for bonding companies, accountants, and ownership.

## Required Inputs
- Project name (for project-level reports) or "all" for portfolio
- Report type: project_cost, portfolio_summary, variance_analysis, change_order_log

## Steps

1. **Load project data**
   - Tool: `data/store.py` → `get_project_summary()`, `get_budget_vs_actual()`, `get_change_orders()`

2. **Generate report**
   - Tool: `tools/report_generator.py`
   - PDF: `generate_project_cost_report_pdf()` or `generate_portfolio_summary_pdf()`
   - Excel: `generate_project_cost_report_excel()` or `generate_portfolio_excel()`

3. **Deliver to user**
   - Streamlit: download button
   - API: binary response with correct MIME type

## Expected Output
- PDF: Landscape letter format, BMT header, dark table headers, RAG color coding
- Excel: Multiple sheets (Summary, Budget vs Actual, Change Orders)

## Report Contents

### Portfolio Summary
- Total budget, actual, variance across all projects
- Per-project row: budget, actual, variance, variance %, RAG status

### Project Cost Report
- Project summary metrics (budget, COs, adjusted budget, actual, variance)
- Line-item detail table (phase, category, item, budget, actual, variance, status)
- Change order table

### Variance Analysis
- Items over budget sorted by dollar impact
- Items under budget (savings)

### Change Order Log
- All COs with status, amount, schedule impact, dates

## Edge Cases
- No data for project → return error, do not generate empty report
- Very long descriptions → truncate to 50 chars in PDF tables
