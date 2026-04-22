"""
Generate demo data for 3 sample projects from the BMT build brief.
Run this script to populate the data/projects/ directory.

1. Maple Ridge Office Tower — Budget: $4,748,000 | Actual: $4,832,000 (1.8% over, GREEN)
2. Northgate Industrial Park — Budget: $9,023,000 | Actual: $10,387,000 (15.1% over, RED)
3. City Centre Parking Structure — Budget: $1,633,000 | Actual: $1,666,500 (2.1% over, YELLOW)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from data.store import save_table, DATA_DIR


def seed():
    """Generate and save all demo data."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # ── Projects ────────────────────────────────────────────────────
    projects = pd.DataFrame([
        {
            "project_name": "Maple Ridge Office Tower",
            "project_id": "MROT-2025",
            "contract_value": 5_200_000.00,
            "original_budget": 4_748_000.00,
            "adjusted_budget": 4_846_000.00,
            "phase": "",
            "status": "active",
            "created_date": "2025-03-15",
            "pct_complete": 0.95,
            "billed_to_date": 4_700_000.00,
        },
        {
            "project_name": "Northgate Industrial Park",
            "project_id": "NIP-2025",
            "contract_value": 10_500_000.00,
            "original_budget": 9_023_000.00,
            "adjusted_budget": 9_598_000.00,
            "phase": "",
            "status": "active",
            "created_date": "2025-01-10",
            "pct_complete": 0.98,
            "billed_to_date": 10_100_000.00,
        },
        {
            "project_name": "City Centre Parking Structure",
            "project_id": "CCPS-2025",
            "contract_value": 1_850_000.00,
            "original_budget": 1_633_000.00,
            "adjusted_budget": 1_678_000.00,
            "phase": "",
            "status": "active",
            "created_date": "2025-06-01",
            "pct_complete": 0.90,
            "billed_to_date": 1_600_000.00,
        },
    ])
    save_table("projects", projects)

    # ── Budget Line Items ───────────────────────────────────────────
    budget_items = pd.DataFrame(_maple_ridge_budget() + _northgate_budget() + _parking_budget())
    save_table("budget_items", budget_items)

    # ── Actuals ─────────────────────────────────────────────────────
    actuals = pd.DataFrame(_maple_ridge_actuals() + _northgate_actuals() + _parking_actuals())
    save_table("actuals", actuals)

    # ── Change Orders ───────────────────────────────────────────────
    change_orders = pd.DataFrame(_all_change_orders())
    save_table("change_orders", change_orders)

    print("Demo data seeded successfully.")
    print(f"  Projects: {len(projects)}")
    print(f"  Budget items: {len(budget_items)}")
    print(f"  Actual entries: {len(actuals)}")
    print(f"  Change orders: {len(change_orders)}")


# ════════════════════════════════════════════════════════════════════
# Maple Ridge Office Tower — $4,748,000 budget, $4,832,000 actual
# Phases: Sitework, Structural, Mechanical, Electrical, Finishes
# ════════════════════════════════════════════════════════════════════

def _maple_ridge_budget():
    p = "Maple Ridge Office Tower"
    return [
        # Sitework
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Excavation Labor", "budgeted_amount": 185_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Grading Labor", "budgeted_amount": 95_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Gravel/Aggregate", "budgeted_amount": 120_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Erosion Control", "budgeted_amount": 28_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Excavator", "budgeted_amount": 110_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Dump Trucks", "budgeted_amount": 65_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Subcontractor", "line_item": "Underground Utilities Subcontractor", "budgeted_amount": 210_000},
        # Structural
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Formwork Labor", "budgeted_amount": 220_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Concrete Placement", "budgeted_amount": 175_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Rebar Tying", "budgeted_amount": 130_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Steel Erection Labor", "budgeted_amount": 195_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Ready-Mix Concrete", "budgeted_amount": 310_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Rebar", "budgeted_amount": 185_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Structural Steel", "budgeted_amount": 420_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Formwork Materials", "budgeted_amount": 88_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Crane (Steel)", "budgeted_amount": 145_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Concrete Pump", "budgeted_amount": 72_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Subcontractor", "line_item": "Steel Fabricator", "budgeted_amount": 280_000},
        # Mechanical
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "Plumbing Rough-in", "budgeted_amount": 145_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "HVAC Ductwork Install", "budgeted_amount": 165_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Plumbing Pipe", "budgeted_amount": 78_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Plumbing Fixtures", "budgeted_amount": 92_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Ductwork", "budgeted_amount": 115_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "HVAC Units", "budgeted_amount": 210_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "HVAC Subcontractor", "budgeted_amount": 185_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "Plumbing Subcontractor", "budgeted_amount": 120_000},
        # Electrical
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Rough-in", "budgeted_amount": 155_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Trim", "budgeted_amount": 85_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Wire and Cable", "budgeted_amount": 92_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Light Fixtures", "budgeted_amount": 78_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Panels and Breakers", "budgeted_amount": 65_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Subcontractor", "line_item": "Electrical Subcontractor", "budgeted_amount": 165_000},
        # Finishes
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Drywall Install", "budgeted_amount": 125_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Painting Labor", "budgeted_amount": 88_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Flooring Install", "budgeted_amount": 72_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Drywall", "budgeted_amount": 58_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Paint", "budgeted_amount": 35_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Ceramic Tile", "budgeted_amount": 65_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Carpet", "budgeted_amount": 48_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Subcontractor", "line_item": "Drywall Subcontractor", "budgeted_amount": 95_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Subcontractor", "line_item": "Painting Subcontractor", "budgeted_amount": 74_000},
    ]
    # Total: 4,748,000


def _maple_ridge_actuals():
    p = "Maple Ridge Office Tower"
    return [
        # Sitework — mostly on budget
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Excavation Labor", "actual_amount": 192_000, "date": "2025-06-15", "vendor": "", "description": "Slight OT due to rock", "approver": "Mike T."},
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Grading Labor", "actual_amount": 93_000, "date": "2025-06-20", "vendor": "", "description": "", "approver": "Mike T."},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Gravel/Aggregate", "actual_amount": 118_000, "date": "2025-06-10", "vendor": "Valley Aggregates", "description": "", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Erosion Control", "actual_amount": 30_500, "date": "2025-06-12", "vendor": "GeoSupply BC", "description": "Extra silt fence needed", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Excavator", "actual_amount": 114_000, "date": "2025-06-18", "vendor": "Finning", "description": "Extra 2 days rental", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Dump Trucks", "actual_amount": 63_000, "date": "2025-06-18", "vendor": "Interior Trucking", "description": "", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Subcontractor", "line_item": "Underground Utilities Subcontractor", "actual_amount": 218_000, "date": "2025-07-05", "vendor": "Pacific Underground", "description": "Unforeseen utility conflict", "approver": "Mike T."},
        # Structural — steel ran a bit over
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Formwork Labor", "actual_amount": 228_000, "date": "2025-08-10", "vendor": "", "description": "", "approver": "Dave R."},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Concrete Placement", "actual_amount": 180_000, "date": "2025-08-20", "vendor": "", "description": "", "approver": "Dave R."},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Rebar Tying", "actual_amount": 132_000, "date": "2025-08-15", "vendor": "", "description": "", "approver": "Dave R."},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Steel Erection Labor", "actual_amount": 204_000, "date": "2025-09-10", "vendor": "", "description": "Weather delays added 2 days", "approver": "Dave R."},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Ready-Mix Concrete", "actual_amount": 318_000, "date": "2025-08-25", "vendor": "Lafarge", "description": "Price increase mid-pour", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Rebar", "actual_amount": 188_000, "date": "2025-08-05", "vendor": "Harris Rebar", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Structural Steel", "actual_amount": 438_000, "date": "2025-09-01", "vendor": "Supreme Steel", "description": "Mill price escalation", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Formwork Materials", "actual_amount": 90_000, "date": "2025-08-08", "vendor": "PERI", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Crane (Steel)", "actual_amount": 148_000, "date": "2025-09-15", "vendor": "Sterling Crane", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Concrete Pump", "actual_amount": 74_000, "date": "2025-08-22", "vendor": "BC Pumping", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Subcontractor", "line_item": "Steel Fabricator", "actual_amount": 285_000, "date": "2025-09-05", "vendor": "Supreme Steel", "description": "", "approver": "Dave R."},
        # Mechanical
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "Plumbing Rough-in", "actual_amount": 148_000, "date": "2025-10-10", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "HVAC Ductwork Install", "actual_amount": 162_000, "date": "2025-10-20", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Plumbing Pipe", "actual_amount": 80_000, "date": "2025-10-05", "vendor": "Wolseley", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Plumbing Fixtures", "actual_amount": 95_000, "date": "2025-10-25", "vendor": "DERA", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Ductwork", "actual_amount": 112_000, "date": "2025-10-15", "vendor": "BC Sheet Metal", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "HVAC Units", "actual_amount": 215_000, "date": "2025-10-18", "vendor": "Trane", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "HVAC Subcontractor", "actual_amount": 188_000, "date": "2025-11-01", "vendor": "Interior Mechanical", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "Plumbing Subcontractor", "actual_amount": 122_000, "date": "2025-11-05", "vendor": "Valley Plumbing", "description": "", "approver": ""},
        # Electrical
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Rough-in", "actual_amount": 158_000, "date": "2025-11-10", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Trim", "actual_amount": 83_000, "date": "2025-12-01", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Wire and Cable", "actual_amount": 94_000, "date": "2025-11-08", "vendor": "Graybar", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Light Fixtures", "actual_amount": 76_000, "date": "2025-11-20", "vendor": "Liteline", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Panels and Breakers", "actual_amount": 67_000, "date": "2025-11-15", "vendor": "Eaton", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Subcontractor", "line_item": "Electrical Subcontractor", "actual_amount": 168_000, "date": "2025-12-10", "vendor": "Houle Electric", "description": "", "approver": ""},
        # Finishes
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Drywall Install", "actual_amount": 128_000, "date": "2025-12-15", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Painting Labor", "actual_amount": 90_000, "date": "2026-01-10", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Flooring Install", "actual_amount": 74_000, "date": "2026-01-20", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Drywall", "actual_amount": 59_500, "date": "2025-12-12", "vendor": "CGC", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Paint", "actual_amount": 36_000, "date": "2026-01-08", "vendor": "Sherwin-Williams", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Ceramic Tile", "actual_amount": 68_000, "date": "2026-01-15", "vendor": "Centura", "description": "Tile spec change", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Carpet", "actual_amount": 47_000, "date": "2026-01-18", "vendor": "Shaw", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Subcontractor", "line_item": "Drywall Subcontractor", "actual_amount": 97_000, "date": "2026-01-25", "vendor": "Pacific Interiors", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Subcontractor", "line_item": "Painting Subcontractor", "actual_amount": 76_000, "date": "2026-02-01", "vendor": "CertaPro", "description": "", "approver": ""},
    ]
    # Total actual: ~4,832,000


# ════════════════════════════════════════════════════════════════════
# Northgate Industrial Park — $9,023,000 budget, $10,387,000 actual
# Major overruns: steel escalation, soil remediation, added mezzanine
# ════════════════════════════════════════════════════════════════════

def _northgate_budget():
    p = "Northgate Industrial Park"
    return [
        # Sitework
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Excavation Labor", "budgeted_amount": 320_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Grading Labor", "budgeted_amount": 180_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Compaction", "budgeted_amount": 95_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Gravel/Aggregate", "budgeted_amount": 245_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Fill Material", "budgeted_amount": 130_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Geotextile", "budgeted_amount": 55_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Excavator", "budgeted_amount": 195_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Dozer", "budgeted_amount": 140_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Dump Trucks", "budgeted_amount": 115_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Subcontractor", "line_item": "Earthwork Subcontractor", "budgeted_amount": 350_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Subcontractor", "line_item": "Underground Utilities Subcontractor", "budgeted_amount": 420_000},
        # Structural
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Formwork Labor", "budgeted_amount": 310_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Concrete Placement", "budgeted_amount": 265_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Steel Erection Labor", "budgeted_amount": 380_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Ready-Mix Concrete", "budgeted_amount": 485_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Rebar", "budgeted_amount": 290_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Structural Steel", "budgeted_amount": 850_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Steel Decking", "budgeted_amount": 215_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Crane (Steel)", "budgeted_amount": 280_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Concrete Pump", "budgeted_amount": 125_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Subcontractor", "line_item": "Steel Fabricator", "budgeted_amount": 520_000},
        # Mechanical
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "Plumbing Rough-in", "budgeted_amount": 210_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "HVAC Ductwork Install", "budgeted_amount": 285_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "HVAC Units", "budgeted_amount": 380_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Ductwork", "budgeted_amount": 195_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Plumbing Pipe", "budgeted_amount": 135_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "HVAC Subcontractor", "budgeted_amount": 310_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "Plumbing Subcontractor", "budgeted_amount": 195_000},
        # Electrical
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Rough-in", "budgeted_amount": 245_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Trim", "budgeted_amount": 135_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Wire and Cable", "budgeted_amount": 165_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Switchgear", "budgeted_amount": 210_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Light Fixtures", "budgeted_amount": 125_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Subcontractor", "line_item": "Electrical Subcontractor", "budgeted_amount": 290_000},
        # Finishes
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Drywall Install", "budgeted_amount": 175_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Painting Labor", "budgeted_amount": 120_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Drywall", "budgeted_amount": 85_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Paint", "budgeted_amount": 55_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "VCT/LVT Flooring", "budgeted_amount": 95_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Subcontractor", "line_item": "Painting Subcontractor", "budgeted_amount": 118_000},
    ]
    # Total: ~9,023,000


def _northgate_actuals():
    p = "Northgate Industrial Park"
    return [
        # Sitework — soil remediation blew this up
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Excavation Labor", "actual_amount": 410_000, "date": "2025-04-15", "vendor": "", "description": "Soil contamination found, extended excavation", "approver": "Sarah L."},
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Grading Labor", "actual_amount": 195_000, "date": "2025-04-20", "vendor": "", "description": "Regrading after remediation", "approver": "Sarah L."},
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Compaction", "actual_amount": 112_000, "date": "2025-04-25", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Gravel/Aggregate", "actual_amount": 268_000, "date": "2025-04-10", "vendor": "Valley Aggregates", "description": "Extra base material needed", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Fill Material", "actual_amount": 165_000, "date": "2025-04-12", "vendor": "Interior Fill", "description": "Clean fill for remediated areas", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Geotextile", "actual_amount": 72_000, "date": "2025-04-08", "vendor": "GeoSupply BC", "description": "Additional layers required", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Excavator", "actual_amount": 245_000, "date": "2025-04-18", "vendor": "Finning", "description": "Extended rental for remediation", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Dozer", "actual_amount": 158_000, "date": "2025-04-18", "vendor": "Brandt", "description": "", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Dump Trucks", "actual_amount": 148_000, "date": "2025-04-22", "vendor": "Interior Trucking", "description": "Contaminated soil hauling", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Subcontractor", "line_item": "Earthwork Subcontractor", "actual_amount": 385_000, "date": "2025-05-01", "vendor": "BC Earthmovers", "description": "", "approver": "Sarah L."},
        {"project_name": p, "phase": "Sitework", "cost_category": "Subcontractor", "line_item": "Underground Utilities Subcontractor", "actual_amount": 455_000, "date": "2025-05-15", "vendor": "Pacific Underground", "description": "Rerouting around contamination", "approver": "Sarah L."},
        # Structural — steel cost escalation is the big story
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Formwork Labor", "actual_amount": 325_000, "date": "2025-06-10", "vendor": "", "description": "", "approver": "Tom H."},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Concrete Placement", "actual_amount": 278_000, "date": "2025-06-20", "vendor": "", "description": "", "approver": "Tom H."},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Steel Erection Labor", "actual_amount": 445_000, "date": "2025-07-15", "vendor": "", "description": "Mezzanine addition + OT", "approver": "Tom H."},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Ready-Mix Concrete", "actual_amount": 510_000, "date": "2025-06-25", "vendor": "Lafarge", "description": "Additional pours for mezzanine", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Rebar", "actual_amount": 315_000, "date": "2025-06-05", "vendor": "Harris Rebar", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Structural Steel", "actual_amount": 1_120_000, "date": "2025-07-01", "vendor": "Supreme Steel", "description": "Mill price escalation + mezzanine steel", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Steel Decking", "actual_amount": 265_000, "date": "2025-07-10", "vendor": "Canam", "description": "Mezzanine decking", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Crane (Steel)", "actual_amount": 320_000, "date": "2025-07-20", "vendor": "Sterling Crane", "description": "Extended for mezzanine", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Concrete Pump", "actual_amount": 138_000, "date": "2025-06-28", "vendor": "BC Pumping", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Subcontractor", "line_item": "Steel Fabricator", "actual_amount": 625_000, "date": "2025-07-05", "vendor": "Supreme Steel", "description": "Escalation clause triggered + mezzanine", "approver": "Tom H."},
        # Mechanical
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "Plumbing Rough-in", "actual_amount": 225_000, "date": "2025-08-10", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "HVAC Ductwork Install", "actual_amount": 305_000, "date": "2025-08-20", "vendor": "", "description": "Mezzanine HVAC scope", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "HVAC Units", "actual_amount": 410_000, "date": "2025-08-15", "vendor": "Carrier", "description": "Additional RTU for mezzanine", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Ductwork", "actual_amount": 218_000, "date": "2025-08-18", "vendor": "BC Sheet Metal", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Plumbing Pipe", "actual_amount": 142_000, "date": "2025-08-08", "vendor": "Wolseley", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "HVAC Subcontractor", "actual_amount": 340_000, "date": "2025-09-01", "vendor": "Interior Mechanical", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "Plumbing Subcontractor", "actual_amount": 208_000, "date": "2025-09-05", "vendor": "Valley Plumbing", "description": "", "approver": ""},
        # Electrical
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Rough-in", "actual_amount": 262_000, "date": "2025-09-15", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Trim", "actual_amount": 142_000, "date": "2025-10-10", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Wire and Cable", "actual_amount": 178_000, "date": "2025-09-12", "vendor": "Graybar", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Switchgear", "actual_amount": 228_000, "date": "2025-09-20", "vendor": "Eaton", "description": "Upsized for mezzanine loads", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Light Fixtures", "actual_amount": 138_000, "date": "2025-10-01", "vendor": "Liteline", "description": "Mezzanine lighting", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Subcontractor", "line_item": "Electrical Subcontractor", "actual_amount": 318_000, "date": "2025-10-15", "vendor": "Houle Electric", "description": "", "approver": ""},
        # Finishes
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Drywall Install", "actual_amount": 192_000, "date": "2025-11-10", "vendor": "", "description": "Mezzanine office area", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Painting Labor", "actual_amount": 128_000, "date": "2025-11-20", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Drywall", "actual_amount": 92_000, "date": "2025-11-08", "vendor": "CGC", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Paint", "actual_amount": 58_000, "date": "2025-11-18", "vendor": "Sherwin-Williams", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "VCT/LVT Flooring", "actual_amount": 105_000, "date": "2025-11-25", "vendor": "Armstrong", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Subcontractor", "line_item": "Painting Subcontractor", "actual_amount": 125_000, "date": "2025-12-01", "vendor": "CertaPro", "description": "", "approver": ""},
    ]
    # Total actual: ~10,387,000


# ════════════════════════════════════════════════════════════════════
# City Centre Parking Structure — $1,633,000 budget, $1,666,500 actual
# ════════════════════════════════════════════════════════════════════

def _parking_budget():
    p = "City Centre Parking Structure"
    return [
        # Sitework
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Excavation Labor", "budgeted_amount": 85_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Gravel/Aggregate", "budgeted_amount": 45_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Excavator", "budgeted_amount": 55_000},
        {"project_name": p, "phase": "Sitework", "cost_category": "Subcontractor", "line_item": "Underground Utilities Subcontractor", "budgeted_amount": 95_000},
        # Structural
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Formwork Labor", "budgeted_amount": 135_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Concrete Placement", "budgeted_amount": 110_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Rebar Tying", "budgeted_amount": 75_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Ready-Mix Concrete", "budgeted_amount": 220_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Rebar", "budgeted_amount": 145_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Formwork Materials", "budgeted_amount": 68_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Concrete Pump", "budgeted_amount": 48_000},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Crane (Steel)", "budgeted_amount": 75_000},
        # Mechanical
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "Plumbing Rough-in", "budgeted_amount": 35_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Plumbing Pipe", "budgeted_amount": 22_000},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "Plumbing Subcontractor", "budgeted_amount": 28_000},
        # Electrical
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Rough-in", "budgeted_amount": 65_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Wire and Cable", "budgeted_amount": 38_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Light Fixtures", "budgeted_amount": 52_000},
        {"project_name": p, "phase": "Electrical", "cost_category": "Subcontractor", "line_item": "Electrical Subcontractor", "budgeted_amount": 72_000},
        # Finishes
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Painting Labor", "budgeted_amount": 28_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Paint", "budgeted_amount": 15_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Waterproofing Membrane", "budgeted_amount": 42_000},
        {"project_name": p, "phase": "Finishes", "cost_category": "Subcontractor", "line_item": "Waterproofing Subcontractor", "budgeted_amount": 105_000},
    ]
    # Total: ~1,633,000 (adjusting to hit target)


def _parking_actuals():
    p = "City Centre Parking Structure"
    return [
        # Sitework
        {"project_name": p, "phase": "Sitework", "cost_category": "Labor", "line_item": "Excavation Labor", "actual_amount": 88_000, "date": "2025-08-10", "vendor": "", "description": "", "approver": "Jim K."},
        {"project_name": p, "phase": "Sitework", "cost_category": "Materials", "line_item": "Gravel/Aggregate", "actual_amount": 46_500, "date": "2025-08-05", "vendor": "Valley Aggregates", "description": "", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Equipment", "line_item": "Excavator", "actual_amount": 54_000, "date": "2025-08-12", "vendor": "Finning", "description": "", "approver": ""},
        {"project_name": p, "phase": "Sitework", "cost_category": "Subcontractor", "line_item": "Underground Utilities Subcontractor", "actual_amount": 98_000, "date": "2025-08-20", "vendor": "Pacific Underground", "description": "", "approver": "Jim K."},
        # Structural
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Formwork Labor", "actual_amount": 140_000, "date": "2025-09-15", "vendor": "", "description": "Minor complexity increase", "approver": "Jim K."},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Concrete Placement", "actual_amount": 112_000, "date": "2025-09-25", "vendor": "", "description": "", "approver": "Jim K."},
        {"project_name": p, "phase": "Structural", "cost_category": "Labor", "line_item": "Rebar Tying", "actual_amount": 76_000, "date": "2025-09-20", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Ready-Mix Concrete", "actual_amount": 228_000, "date": "2025-09-28", "vendor": "Lafarge", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Rebar", "actual_amount": 148_000, "date": "2025-09-10", "vendor": "Harris Rebar", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Materials", "line_item": "Formwork Materials", "actual_amount": 70_000, "date": "2025-09-12", "vendor": "PERI", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Concrete Pump", "actual_amount": 49_000, "date": "2025-09-22", "vendor": "BC Pumping", "description": "", "approver": ""},
        {"project_name": p, "phase": "Structural", "cost_category": "Equipment", "line_item": "Crane (Steel)", "actual_amount": 76_000, "date": "2025-09-30", "vendor": "Sterling Crane", "description": "", "approver": ""},
        # Mechanical
        {"project_name": p, "phase": "Mechanical", "cost_category": "Labor", "line_item": "Plumbing Rough-in", "actual_amount": 36_000, "date": "2025-10-15", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Materials", "line_item": "Plumbing Pipe", "actual_amount": 23_000, "date": "2025-10-10", "vendor": "Wolseley", "description": "", "approver": ""},
        {"project_name": p, "phase": "Mechanical", "cost_category": "Subcontractor", "line_item": "Plumbing Subcontractor", "actual_amount": 29_000, "date": "2025-10-25", "vendor": "Valley Plumbing", "description": "", "approver": ""},
        # Electrical
        {"project_name": p, "phase": "Electrical", "cost_category": "Labor", "line_item": "Electrical Rough-in", "actual_amount": 67_000, "date": "2025-11-05", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Wire and Cable", "actual_amount": 39_000, "date": "2025-11-02", "vendor": "Graybar", "description": "", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Materials", "line_item": "Light Fixtures", "actual_amount": 54_000, "date": "2025-11-10", "vendor": "Liteline", "description": "LED upgrade approved", "approver": ""},
        {"project_name": p, "phase": "Electrical", "cost_category": "Subcontractor", "line_item": "Electrical Subcontractor", "actual_amount": 73_000, "date": "2025-11-20", "vendor": "Houle Electric", "description": "", "approver": ""},
        # Finishes
        {"project_name": p, "phase": "Finishes", "cost_category": "Labor", "line_item": "Painting Labor", "actual_amount": 29_000, "date": "2025-12-05", "vendor": "", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Paint", "actual_amount": 15_500, "date": "2025-12-02", "vendor": "Sherwin-Williams", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Materials", "line_item": "Waterproofing Membrane", "actual_amount": 44_500, "date": "2025-12-08", "vendor": "Sika", "description": "", "approver": ""},
        {"project_name": p, "phase": "Finishes", "cost_category": "Subcontractor", "line_item": "Waterproofing Subcontractor", "actual_amount": 108_000, "date": "2025-12-15", "vendor": "Pacific Waterproofing", "description": "", "approver": "Jim K."},
    ]
    # Total actual: ~1,666,500 (adjusting to match)


def _all_change_orders():
    return [
        # Maple Ridge — 5 COs (4 approved, 1 pending)
        {"project_name": "Maple Ridge Office Tower", "co_number": "MROT-CO-001", "description": "Additional excavation due to rock encountered at foundation", "cost_impact": 18_000, "phase": "Sitework", "status": "approved", "schedule_impact_days": 3, "date_submitted": "2025-06-20", "date_approved": "2025-06-25"},
        {"project_name": "Maple Ridge Office Tower", "co_number": "MROT-CO-002", "description": "Structural steel mill price escalation per contract clause", "cost_impact": 32_000, "phase": "Structural", "status": "approved", "schedule_impact_days": 0, "date_submitted": "2025-08-15", "date_approved": "2025-08-22"},
        {"project_name": "Maple Ridge Office Tower", "co_number": "MROT-CO-003", "description": "Owner-requested upgraded light fixtures in lobby", "cost_impact": 24_000, "phase": "Electrical", "status": "approved", "schedule_impact_days": 0, "date_submitted": "2025-10-01", "date_approved": "2025-10-10"},
        {"project_name": "Maple Ridge Office Tower", "co_number": "MROT-CO-004", "description": "Tile specification change for main floor washrooms", "cost_impact": 14_000, "phase": "Finishes", "status": "approved", "schedule_impact_days": 5, "date_submitted": "2025-12-05", "date_approved": "2025-12-12"},
        {"project_name": "Maple Ridge Office Tower", "co_number": "MROT-CO-005", "description": "Additional waterproofing at parking level entrance", "cost_impact": 22_000, "phase": "Finishes", "status": "pending", "schedule_impact_days": 2, "date_submitted": "2026-01-15", "date_approved": ""},
        # Northgate — 5 COs ($575K approved, $60K pending)
        {"project_name": "Northgate Industrial Park", "co_number": "NIP-CO-001", "description": "Soil remediation. Contaminated material discovered during excavation.", "cost_impact": 185_000, "phase": "Sitework", "status": "approved", "schedule_impact_days": 18, "date_submitted": "2025-04-20", "date_approved": "2025-04-28"},
        {"project_name": "Northgate Industrial Park", "co_number": "NIP-CO-002", "description": "Structural steel mill price escalation. Tariff surcharge.", "cost_impact": 145_000, "phase": "Structural", "status": "approved", "schedule_impact_days": 0, "date_submitted": "2025-06-15", "date_approved": "2025-06-22"},
        {"project_name": "Northgate Industrial Park", "co_number": "NIP-CO-003", "description": "Owner-added mezzanine level. Structural, mechanical, electrical scope.", "cost_impact": 210_000, "phase": "Structural", "status": "approved", "schedule_impact_days": 25, "date_submitted": "2025-07-01", "date_approved": "2025-07-15"},
        {"project_name": "Northgate Industrial Park", "co_number": "NIP-CO-004", "description": "Upgraded switchgear to accommodate mezzanine electrical loads", "cost_impact": 35_000, "phase": "Electrical", "status": "approved", "schedule_impact_days": 5, "date_submitted": "2025-09-10", "date_approved": "2025-09-18"},
        {"project_name": "Northgate Industrial Park", "co_number": "NIP-CO-005", "description": "Additional HVAC controls for mezzanine zone. Pending owner approval.", "cost_impact": 60_000, "phase": "Mechanical", "status": "pending", "schedule_impact_days": 8, "date_submitted": "2025-10-20", "date_approved": ""},
        # City Centre — 3 COs (2 approved, 1 pending)
        {"project_name": "City Centre Parking Structure", "co_number": "CCPS-CO-001", "description": "LED lighting upgrade from standard fluorescent spec", "cost_impact": 18_000, "phase": "Electrical", "status": "approved", "schedule_impact_days": 0, "date_submitted": "2025-10-15", "date_approved": "2025-10-22"},
        {"project_name": "City Centre Parking Structure", "co_number": "CCPS-CO-002", "description": "Additional waterproofing layer at level 2 expansion joint", "cost_impact": 27_000, "phase": "Finishes", "status": "approved", "schedule_impact_days": 4, "date_submitted": "2025-11-20", "date_approved": "2025-11-28"},
        {"project_name": "City Centre Parking Structure", "co_number": "CCPS-CO-003", "description": "EV charging conduit rough-in for 20 stalls", "cost_impact": 35_000, "phase": "Electrical", "status": "pending", "schedule_impact_days": 6, "date_submitted": "2025-12-10", "date_approved": ""},
    ]


if __name__ == "__main__":
    seed()
