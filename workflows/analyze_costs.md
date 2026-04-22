# Workflow: Analyze Project Costs

## Objective
Identify cost overruns, calculate forecasts, and flag projects or line items needing attention.

## Required Inputs
- Project name (or "all" for portfolio-wide analysis)

## Steps

1. **Load merged budget vs actual data**
   - Tool: `data/store.py` → `get_budget_vs_actual()`
   - Merges on composite key: [project_name, phase, cost_category, line_item]
   - Left join: budget is authority, actuals are optional

2. **Calculate variance**
   - Tool: `tools/cost_calculations.py` → `calculate_line_item_variance()`
   - variance = actual - budget
   - variance_pct = variance / budget
   - RAG status: green ≤ 5%, yellow 5-10%, red > 10%

3. **Run outlier detection**
   - Tool: `tools/cost_calculations.py` → `detect_all_outliers()`
   - Three methods: IQR, Z-Score (threshold 2.0), Peer Comparison (1.5 std above peer median)
   - Deduplicates and sorts by dollar impact descending
   - Severity: Critical ≥ 25%, High 15-25%, Medium 8-15%, Low < 8%

4. **Calculate forecast at completion**
   - Tool: `tools/cost_calculations.py` → `forecast_project()`
   - EAC = actual_to_date / pct_complete
   - Confidence: high (≥ 75% complete), medium (40-75%), low (< 40%)

5. **Generate breakdowns**
   - By phase: `phase_breakdown()`
   - By category: `category_breakdown()`

## Expected Output
- Variance table with RAG status per line item
- Outlier list sorted by dollar impact
- Forecast at completion with confidence score
- Phase and category breakdowns

## Edge Cases
- Project with no actuals → all variance = 0, all green
- Division by zero on budget = 0 → variance_pct defaults to 0
- Too few data points for peer comparison → skip that method
