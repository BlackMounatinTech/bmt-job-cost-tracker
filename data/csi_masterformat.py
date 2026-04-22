"""
CSI MasterFormat cost code definitions for construction job costing.
Standard divisions with common line items per cost category.
"""

# Primary cost categories (always present)
COST_CATEGORIES = ["Labor", "Materials", "Equipment", "Subcontractor"]

# CSI MasterFormat Divisions
CSI_DIVISIONS = {
    "01": "General Requirements",
    "02": "Existing Conditions",
    "03": "Concrete",
    "04": "Masonry",
    "05": "Metals",
    "06": "Wood, Plastics, and Composites",
    "07": "Thermal and Moisture Protection",
    "08": "Openings",
    "09": "Finishes",
    "10": "Specialties",
    "11": "Equipment",
    "12": "Furnishings",
    "13": "Special Construction",
    "14": "Conveying Equipment",
    "21": "Fire Suppression",
    "22": "Plumbing",
    "23": "HVAC",
    "25": "Integrated Automation",
    "26": "Electrical",
    "27": "Communications",
    "28": "Electronic Safety and Security",
    "31": "Earthwork",
    "32": "Exterior Improvements",
    "33": "Utilities",
    "34": "Transportation",
    "35": "Waterway and Marine Construction",
    "40": "Process Integration",
    "41": "Material Processing and Handling Equipment",
    "42": "Process Heating, Cooling, and Drying Equipment",
    "43": "Process Gas and Liquid Handling",
    "44": "Pollution and Waste Control Equipment",
    "46": "Water and Wastewater Equipment",
    "48": "Electrical Power Generation",
}

# Common line items per division, grouped by cost category
# These serve as templates for quick project setup
CSI_LINE_ITEMS = {
    "01": {
        "Labor": [
            "Project Management",
            "Site Supervision",
            "Safety Officer",
            "Quality Control",
            "Temporary Labor",
            "Clean-up Crew",
        ],
        "Materials": [
            "Temporary Facilities",
            "Safety Equipment",
            "Signage",
            "Office Supplies",
            "First Aid Supplies",
        ],
        "Equipment": [
            "Site Office Trailer",
            "Temporary Fencing",
            "Temporary Power",
            "Temporary Water",
            "Waste Disposal",
        ],
        "Subcontractor": [
            "Security Services",
            "Testing and Inspection",
            "Surveying",
        ],
    },
    "02": {
        "Labor": [
            "Demolition Labor",
            "Hazmat Abatement",
            "Remediation Labor",
        ],
        "Materials": [
            "Abatement Materials",
            "Disposal Fees",
        ],
        "Equipment": [
            "Demolition Equipment",
            "Hauling",
        ],
        "Subcontractor": [
            "Environmental Consulting",
            "Hazmat Abatement Contractor",
            "Demolition Contractor",
        ],
    },
    "03": {
        "Labor": [
            "Formwork Labor",
            "Rebar Tying",
            "Concrete Placement",
            "Concrete Finishing",
            "Curing",
        ],
        "Materials": [
            "Ready-Mix Concrete",
            "Rebar",
            "Formwork Materials",
            "Concrete Admixtures",
            "Curing Compounds",
            "Anchor Bolts",
        ],
        "Equipment": [
            "Concrete Pump",
            "Vibrators",
            "Form Rental",
            "Crane (Concrete)",
        ],
        "Subcontractor": [
            "Concrete Subcontractor",
            "Post-Tension Contractor",
        ],
    },
    "04": {
        "Labor": [
            "Masonry Labor",
            "Scaffolding Labor",
        ],
        "Materials": [
            "Brick",
            "Block (CMU)",
            "Mortar",
            "Reinforcing",
            "Stone Veneer",
        ],
        "Equipment": [
            "Scaffolding Rental",
            "Masonry Saw",
        ],
        "Subcontractor": [
            "Masonry Subcontractor",
        ],
    },
    "05": {
        "Labor": [
            "Steel Erection Labor",
            "Welding",
            "Bolting",
            "Misc Metals Install",
        ],
        "Materials": [
            "Structural Steel",
            "Steel Decking",
            "Miscellaneous Metals",
            "Handrails and Guardrails",
            "Welding Consumables",
            "High-Strength Bolts",
        ],
        "Equipment": [
            "Crane (Steel)",
            "Welding Equipment",
            "Man Lift (Steel)",
        ],
        "Subcontractor": [
            "Steel Fabricator",
            "Steel Erector",
            "Misc Metals Contractor",
        ],
    },
    "06": {
        "Labor": [
            "Framing Labor",
            "Millwork Install",
            "Blocking and Backing",
        ],
        "Materials": [
            "Dimensional Lumber",
            "Engineered Wood",
            "Plywood/OSB",
            "Millwork",
            "Fasteners",
            "FRP Panels",
        ],
        "Equipment": [
            "Framing Equipment",
        ],
        "Subcontractor": [
            "Framing Subcontractor",
            "Millwork Subcontractor",
        ],
    },
    "07": {
        "Labor": [
            "Roofing Labor",
            "Waterproofing Labor",
            "Insulation Install",
            "Sealant Application",
        ],
        "Materials": [
            "Roofing Membrane",
            "Insulation",
            "Waterproofing Membrane",
            "Sealants and Caulking",
            "Flashing",
            "Vapor Barrier",
        ],
        "Equipment": [
            "Roofing Equipment",
        ],
        "Subcontractor": [
            "Roofing Subcontractor",
            "Waterproofing Subcontractor",
            "Insulation Subcontractor",
        ],
    },
    "08": {
        "Labor": [
            "Door Installation",
            "Window Installation",
            "Hardware Install",
            "Glazing Labor",
        ],
        "Materials": [
            "Doors (Hollow Metal)",
            "Doors (Wood)",
            "Windows",
            "Curtain Wall",
            "Door Hardware",
            "Glass and Glazing",
        ],
        "Equipment": [],
        "Subcontractor": [
            "Glazing Subcontractor",
            "Door Subcontractor",
        ],
    },
    "09": {
        "Labor": [
            "Drywall Install",
            "Taping and Finishing",
            "Painting Labor",
            "Flooring Install",
            "Tile Install",
            "Ceiling Install",
        ],
        "Materials": [
            "Drywall",
            "Joint Compound",
            "Paint",
            "Ceramic Tile",
            "Carpet",
            "VCT/LVT Flooring",
            "Acoustic Ceiling Tile",
            "Metal Studs",
        ],
        "Equipment": [
            "Scaffolding (Finishes)",
            "Floor Prep Equipment",
        ],
        "Subcontractor": [
            "Drywall Subcontractor",
            "Painting Subcontractor",
            "Flooring Subcontractor",
            "Tile Subcontractor",
            "Ceiling Subcontractor",
        ],
    },
    "21": {
        "Labor": [
            "Sprinkler Pipe Install",
        ],
        "Materials": [
            "Sprinkler Pipe",
            "Sprinkler Heads",
            "Fire Pump",
        ],
        "Equipment": [],
        "Subcontractor": [
            "Fire Suppression Subcontractor",
        ],
    },
    "22": {
        "Labor": [
            "Plumbing Rough-in",
            "Plumbing Trim",
        ],
        "Materials": [
            "Plumbing Pipe",
            "Plumbing Fixtures",
            "Water Heater",
            "Valves and Fittings",
        ],
        "Equipment": [],
        "Subcontractor": [
            "Plumbing Subcontractor",
        ],
    },
    "23": {
        "Labor": [
            "HVAC Ductwork Install",
            "HVAC Equipment Install",
            "Controls Install",
        ],
        "Materials": [
            "Ductwork",
            "HVAC Units",
            "Controls and Thermostats",
            "Refrigerant Piping",
            "Diffusers and Grilles",
        ],
        "Equipment": [
            "Crane (HVAC)",
        ],
        "Subcontractor": [
            "HVAC Subcontractor",
        ],
    },
    "26": {
        "Labor": [
            "Electrical Rough-in",
            "Electrical Trim",
            "Fire Alarm Install",
        ],
        "Materials": [
            "Wire and Cable",
            "Conduit",
            "Panels and Breakers",
            "Light Fixtures",
            "Switchgear",
            "Fire Alarm Devices",
            "Receptacles and Switches",
        ],
        "Equipment": [
            "Generator",
            "Transformer",
        ],
        "Subcontractor": [
            "Electrical Subcontractor",
        ],
    },
    "31": {
        "Labor": [
            "Excavation Labor",
            "Grading Labor",
            "Compaction",
            "Backfill",
        ],
        "Materials": [
            "Gravel/Aggregate",
            "Fill Material",
            "Geotextile",
            "Erosion Control",
        ],
        "Equipment": [
            "Excavator",
            "Dozer",
            "Compactor",
            "Dump Trucks",
            "Loader",
        ],
        "Subcontractor": [
            "Earthwork Subcontractor",
            "Shoring Subcontractor",
        ],
    },
    "32": {
        "Labor": [
            "Paving Labor",
            "Landscape Labor",
            "Concrete Flatwork",
        ],
        "Materials": [
            "Asphalt",
            "Curb and Gutter",
            "Landscape Materials",
            "Concrete (Flatwork)",
            "Pavers",
        ],
        "Equipment": [
            "Paving Equipment",
        ],
        "Subcontractor": [
            "Paving Subcontractor",
            "Landscape Subcontractor",
        ],
    },
    "33": {
        "Labor": [
            "Underground Pipe Install",
        ],
        "Materials": [
            "Storm Sewer Pipe",
            "Sanitary Sewer Pipe",
            "Water Main Pipe",
            "Manholes and Catch Basins",
        ],
        "Equipment": [
            "Trencher",
            "Dewatering Equipment",
        ],
        "Subcontractor": [
            "Underground Utilities Subcontractor",
        ],
    },
}


def get_division_name(code: str) -> str:
    """Get the name for a CSI division code."""
    return CSI_DIVISIONS.get(code, "Unknown Division")


def get_all_divisions() -> dict:
    """Return all CSI divisions."""
    return CSI_DIVISIONS.copy()


def get_template_line_items(division_code: str) -> dict:
    """Get template line items for a given division."""
    return CSI_LINE_ITEMS.get(division_code, {})


def get_flat_line_items() -> list:
    """Return a flat list of all template line items for fuzzy matching."""
    items = []
    for div_code, categories in CSI_LINE_ITEMS.items():
        div_name = CSI_DIVISIONS.get(div_code, "Unknown")
        for category, line_items in categories.items():
            for item in line_items:
                items.append({
                    "division_code": div_code,
                    "division_name": div_name,
                    "cost_category": category,
                    "line_item": item,
                })
    return items
