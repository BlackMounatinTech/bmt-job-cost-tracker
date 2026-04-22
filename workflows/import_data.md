# Workflow: Import Cost Data

## Objective
Import budget, actuals, or change order data from CSV/Excel files into the system with validation.

## Required Inputs
- CSV or Excel file containing cost data
- Import type: budget, actuals, or change_orders (auto-detected if not specified)

## Steps

1. **Read the file**
   - Tool: `tools/csv_importer.py` → `read_file()`
   - Normalizes column names automatically (handles aliases like "budget" → "budgeted_amount")

2. **Auto-detect import type** (if not specified)
   - Tool: `tools/csv_importer.py` → `detect_import_type()`
   - Looks for signature columns to determine data type

3. **Validate the data**
   - Tool: `tools/data_validation.py`
   - Checks required fields, coerces numeric values, caps outliers
   - Outlier caps: hours ≤ 24, rate ≤ $500, crew ≤ 100
   - Returns errors (blockers) and warnings (informational)

4. **Fuzzy match cost codes** (optional)
   - Tool: `tools/data_validation.py` → `fuzzy_match_cost_codes()`
   - Matches imported line items to CSI MasterFormat templates
   - Threshold: 70% match confidence

5. **Save to data store**
   - Tool: `data/store.py` → `add_budget_items()`, `add_actuals()`, or `add_change_order()`

## Expected Output
- Data saved to CSV files in `data/projects/`
- Validation report with any warnings

## Edge Cases
- Missing required columns → block import, show error
- Non-numeric amounts → coerce to 0, warn user
- Duplicate entries → currently appends (no dedup in MVP)
- Empty phase → defaults to "General"

## Lessons Learned
- Always normalize column names before validation (users send inconsistent headers)
- Cost code fuzzy matching threshold of 70 works well; below that produces false matches
