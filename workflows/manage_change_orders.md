# Workflow: Manage Change Orders

## Objective
Track change orders, approve/reject them, and update adjusted budgets accordingly.

## Key Principle
**Approved change orders adjust the budget.** The system maintains both "original budget" and "budget with approved changes" views. This separation is critical for understanding true performance vs scope changes.

## Steps

### Submit a New CO
1. Collect: project_name, co_number, description, cost_impact, phase, schedule_impact_days
2. Tool: `data/store.py` → `add_change_order()` with status="pending"
3. CO appears in pending approvals list

### Approve/Reject a CO
1. Tool: `data/store.py` → `update_change_order_status(co_number, "approved"|"rejected")`
2. If approved:
   - Sets date_approved to today
   - Recalculates adjusted_budget = original_budget + sum(approved CO cost_impacts)
3. If rejected:
   - Status updated, no budget impact

### View Budget Impact
- Original budget: sum of budget line items
- Adjusted budget: original + approved COs
- Adjusted variance: actual - adjusted budget (shows true overrun after scope changes)

## Expected Output
- Updated change order status
- Recalculated adjusted budget on project
- Clear view of original vs adjusted budget

## Edge Cases
- CO approved then reversed → reject it, budget recalculates
- Multiple COs for same phase → each tracked independently, all approved ones sum
- CO with $0 cost impact but schedule impact → valid, track schedule days
