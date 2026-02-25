"""Generate synthetic orthopedic implant purchase and catalog data."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

FACILITIES = [
    "Memorial Regional Medical Center",
    "St. Joseph's University Hospital",
    "Valley Health System - Main Campus",
]

VENDORS = ["Stryker", "DePuy Synthes", "Medtronic", "Zimmer Biomet", "Smith+Nephew"]

SURGEONS = [
    ("S001", "Dr. Martinez"),
    ("S002", "Dr. Chen"),
    ("S003", "Dr. Patel"),
    ("S004", "Dr. Johnson"),
    ("S005", "Dr. Williams"),
    ("S006", "Dr. Anderson"),
    ("S007", "Dr. Thompson"),
    ("S008", "Dr. Garcia"),
    ("S009", "Dr. Lee"),
    ("S010", "Dr. Brown"),
]

PRODUCTS = {
    "Hip": {
        "Primary Cemented": [
            {
                "desc": "Cemented Femoral Stem - Standard Offset",
                "equiv": "PRIMARY_HIP_CEMENTED_STEM",
                "price_range": (4500, 6500),
                "vendors": {"Stryker": 0.35, "DePuy Synthes": 0.30, "Zimmer Biomet": 0.25, "Smith+Nephew": 0.10},
            },
            {
                "desc": "Cemented Acetabular Cup - All Poly",
                "equiv": "PRIMARY_HIP_CEMENTED_CUP",
                "price_range": (2800, 4200),
                "vendors": {"Stryker": 0.30, "DePuy Synthes": 0.35, "Zimmer Biomet": 0.25, "Smith+Nephew": 0.10},
            },
        ],
        "Primary Cementless": [
            {
                "desc": "Cementless Femoral Stem - Proximal Porous",
                "equiv": "PRIMARY_HIP_CEMENTLESS_STEM",
                "price_range": (6800, 9500),
                "vendors": {"Stryker": 0.40, "DePuy Synthes": 0.30, "Zimmer Biomet": 0.20, "Smith+Nephew": 0.10},
            },
            {
                "desc": "Cementless Acetabular Shell - Porous Titanium",
                "equiv": "PRIMARY_HIP_CEMENTLESS_SHELL",
                "price_range": (4200, 6800),
                "vendors": {"Stryker": 0.35, "DePuy Synthes": 0.35, "Zimmer Biomet": 0.20, "Smith+Nephew": 0.10},
            },
        ],
        "Revision": [
            {
                "desc": "Revision Femoral Stem - Extensively Porous",
                "equiv": "REVISION_HIP_STEM",
                "price_range": (9500, 12000),
                "vendors": {"Stryker": 0.35, "DePuy Synthes": 0.30, "Zimmer Biomet": 0.25, "Smith+Nephew": 0.10},
            },
        ],
        "Partial": [
            {
                "desc": "Hemiarthroplasty Bipolar Head",
                "equiv": "HIP_HEMIARTHROPLASTY_HEAD",
                "price_range": (2400, 3800),
                "vendors": {"Stryker": 0.25, "DePuy Synthes": 0.30, "Zimmer Biomet": 0.25, "Smith+Nephew": 0.20},
            },
        ],
    },
    "Knee": {
        "Primary CR": [
            {
                "desc": "CR Knee Femoral Component - Cemented",
                "equiv": "CR_KNEE_FEMORAL",
                "price_range": (3800, 5500),
                "vendors": {"Stryker": 0.30, "DePuy Synthes": 0.35, "Zimmer Biomet": 0.25, "Smith+Nephew": 0.10},
            },
            {
                "desc": "CR Knee Tibial Baseplate - Cemented",
                "equiv": "CR_KNEE_TIBIAL",
                "price_range": (3200, 4800),
                "vendors": {"Stryker": 0.30, "DePuy Synthes": 0.35, "Zimmer Biomet": 0.25, "Smith+Nephew": 0.10},
            },
        ],
        "Primary PS": [
            {
                "desc": "PS Knee Femoral Component - Cemented",
                "equiv": "PS_KNEE_FEMORAL",
                "price_range": (4200, 6200),
                "vendors": {"Stryker": 0.35, "DePuy Synthes": 0.35, "Zimmer Biomet": 0.20, "Smith+Nephew": 0.10},
            },
            {
                "desc": "PS Knee Tibial Baseplate - Cemented",
                "equiv": "PS_KNEE_TIBIAL_BASEPLATE",
                "price_range": (3500, 5200),
                "vendors": {"Stryker": 0.35, "DePuy Synthes": 0.35, "Zimmer Biomet": 0.20, "Smith+Nephew": 0.10},
            },
        ],
        "Revision": [
            {
                "desc": "Revision Knee Femoral Component - Rotating Hinge",
                "equiv": "REVISION_KNEE_FEMORAL",
                "price_range": (8500, 10500),
                "vendors": {"Stryker": 0.30, "DePuy Synthes": 0.35, "Zimmer Biomet": 0.25, "Smith+Nephew": 0.10},
            },
        ],
        "Unicompartmental": [
            {
                "desc": "Unicompartmental Knee System - Medial",
                "equiv": "UNICOMPARTMENTAL_KNEE_MEDIAL",
                "price_range": (3800, 5800),
                "vendors": {"Zimmer Biomet": 0.40, "Smith+Nephew": 0.30, "Stryker": 0.20, "DePuy Synthes": 0.10},
            },
        ],
    },
    "Spine": {
        "Cervical Plate": [
            {
                "desc": "Anterior Cervical Plate System - 2 Level",
                "equiv": "CERVICAL_PLATE_ANTERIOR_2LEVEL",
                "price_range": (2200, 3800),
                "vendors": {"Medtronic": 0.45, "DePuy Synthes": 0.25, "Stryker": 0.20, "Zimmer Biomet": 0.10},
            },
        ],
        "Pedicle Screw System": [
            {
                "desc": "Thoracolumbar Pedicle Screw System - Per Level",
                "equiv": "PEDICLE_SCREW_THORACOLUMBAR",
                "price_range": (4500, 6000),
                "vendors": {"Medtronic": 0.50, "DePuy Synthes": 0.25, "Stryker": 0.15, "Zimmer Biomet": 0.10},
            },
        ],
        "Interbody Cage": [
            {
                "desc": "TLIF Interbody Cage - PEEK",
                "equiv": "INTERBODY_CAGE_TLIF_PEEK",
                "price_range": (1800, 2800),
                "vendors": {"Medtronic": 0.45, "DePuy Synthes": 0.25, "Stryker": 0.20, "Zimmer Biomet": 0.10},
            },
            {
                "desc": "ALIF Interbody Cage - PEEK",
                "equiv": "INTERBODY_CAGE_ALIF_PEEK",
                "price_range": (1900, 2900),
                "vendors": {"Medtronic": 0.40, "DePuy Synthes": 0.30, "Stryker": 0.20, "Zimmer Biomet": 0.10},
            },
        ],
        "Cervical Disc": [
            {
                "desc": "Cervical Disc Replacement - Single Level",
                "equiv": "CERVICAL_DISC_REPLACEMENT",
                "price_range": (4800, 6000),
                "vendors": {"Medtronic": 0.50, "DePuy Synthes": 0.25, "Zimmer Biomet": 0.15, "Stryker": 0.10},
            },
        ],
    },
    "Trauma": {
        "Femoral Nail": [
            {
                "desc": "Intramedullary Nail - Femoral Antegrade",
                "equiv": "FEMORAL_NAIL_ANTEGRADE",
                "price_range": (2400, 3500),
                "vendors": {"Stryker": 0.30, "DePuy Synthes": 0.30, "Smith+Nephew": 0.25, "Zimmer Biomet": 0.15},
            },
        ],
        "Tibial Nail": [
            {
                "desc": "Intramedullary Nail - Tibial",
                "equiv": "TIBIAL_NAIL",
                "price_range": (2200, 3200),
                "vendors": {"Stryker": 0.30, "DePuy Synthes": 0.30, "Smith+Nephew": 0.25, "Zimmer Biomet": 0.15},
            },
        ],
        "Humeral Nail": [
            {
                "desc": "Intramedullary Nail - Humeral",
                "equiv": "HUMERAL_NAIL",
                "price_range": (1900, 2800),
                "vendors": {"Stryker": 0.30, "DePuy Synthes": 0.30, "Smith+Nephew": 0.25, "Zimmer Biomet": 0.15},
            },
        ],
        "Locking Plate": [
            {
                "desc": "Locking Plate System - Distal Radius",
                "equiv": "LOCKING_PLATE_DISTAL_RADIUS",
                "price_range": (1200, 1900),
                "vendors": {"DePuy Synthes": 0.35, "Stryker": 0.30, "Smith+Nephew": 0.25, "Zimmer Biomet": 0.10},
            },
        ],
        "Cannulated Screws": [
            {
                "desc": "Cannulated Screw System - 7.0mm Set",
                "equiv": "CANNULATED_SCREW_7MM",
                "price_range": (800, 1400),
                "vendors": {"DePuy Synthes": 0.35, "Stryker": 0.30, "Smith+Nephew": 0.20, "Zimmer Biomet": 0.15},
            },
        ],
        "External Fixator": [
            {
                "desc": "External Fixator System - Large Fragment",
                "equiv": "EXTERNAL_FIXATOR_LARGE",
                "price_range": (1800, 2700),
                "vendors": {"Stryker": 0.35, "DePuy Synthes": 0.35, "Smith+Nephew": 0.20, "Zimmer Biomet": 0.10},
            },
        ],
    },
}

SURGEON_PREFERENCES = {
    "S001": {"Hip": "Stryker", "Knee": "Stryker", "Spine": "Medtronic", "Trauma": "Stryker"},
    "S002": {"Hip": "DePuy Synthes", "Knee": "Zimmer Biomet", "Spine": "Medtronic", "Trauma": "DePuy Synthes"},
    "S003": {"Hip": "Stryker", "Knee": "DePuy Synthes", "Spine": "Medtronic", "Trauma": "Smith+Nephew"},
    "S004": {"Hip": "Zimmer Biomet", "Knee": "Stryker", "Spine": "DePuy Synthes", "Trauma": "Stryker"},
    "S005": {"Hip": "DePuy Synthes", "Knee": "DePuy Synthes", "Spine": "Medtronic", "Trauma": "DePuy Synthes"},
    "S006": {"Hip": "Smith+Nephew", "Knee": "Zimmer Biomet", "Spine": "Stryker", "Trauma": "Zimmer Biomet"},
    "S007": {"Hip": "Stryker", "Knee": "Stryker", "Spine": "Medtronic", "Trauma": "Stryker"},
    "S008": {"Hip": "DePuy Synthes", "Knee": "Smith+Nephew", "Spine": "Medtronic", "Trauma": "Smith+Nephew"},
    "S009": {"Hip": "Zimmer Biomet", "Knee": "Zimmer Biomet", "Spine": "Medtronic", "Trauma": "Zimmer Biomet"},
    "S010": {"Hip": "Stryker", "Knee": "DePuy Synthes", "Spine": "DePuy Synthes", "Trauma": "Stryker"},
}

MONTHLY_VOLUME_MULTIPLIERS = {
    1: 1.15, 2: 1.12, 3: 1.10, 4: 1.05, 5: 1.02, 6: 0.95,
    7: 0.85, 8: 0.88, 9: 1.00, 10: 1.05, 11: 1.08, 12: 0.95,
}


def generate_catalog_number(vendor: str, product_desc: str) -> str:
    """Generate realistic catalog numbers."""
    prefix_map = {
        "Stryker": "STR",
        "DePuy Synthes": "DPS",
        "Medtronic": "MDT",
        "Zimmer Biomet": "ZBH",
        "Smith+Nephew": "SNN",
    }
    prefix = prefix_map.get(vendor, "UNK")
    hash_val = hash(product_desc) % 10000
    return f"{prefix}-{hash_val:04d}-{random.randint(10, 99)}"


def generate_hospital_purchases() -> None:
    """Generate hospital_purchases.csv with 300+ realistic rows."""
    output_path = Path("data/sample_data/hospital_purchases.csv")

    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 12, 31)

    purchases = []

    target_rows = 320
    rows_generated = 0

    while rows_generated < target_rows:
        for category, subcategories in PRODUCTS.items():
            for subcategory, products in subcategories.items():
                for product in products:
                    num_purchases = random.randint(1, 4)

                    for _ in range(num_purchases):
                        if rows_generated >= target_rows:
                            break

                        days_offset = random.randint(0, (end_date - start_date).days)
                        purchase_date = start_date + timedelta(days=days_offset)
                        month = purchase_date.month
                        volume_mult = MONTHLY_VOLUME_MULTIPLIERS[month]

                        if random.random() > volume_mult:
                            continue

                        facility = random.choice(FACILITIES)
                        surgeon_id, surgeon_name = random.choice(SURGEONS)

                        preferred_vendor = SURGEON_PREFERENCES[surgeon_id].get(category)
                        if preferred_vendor and random.random() < 0.75:
                            vendor = preferred_vendor
                        else:
                            vendor = random.choices(
                                list(product["vendors"].keys()),
                                weights=list(product["vendors"].values())
                            )[0]

                        unit_price = random.uniform(*product["price_range"])
                        quantity = random.randint(1, 3)
                        total_cost = unit_price * quantity

                        catalog_number = generate_catalog_number(vendor, product["desc"])

                        case_type_map = {
                            "Hip": ["Primary Total Hip Arthroplasty", "Revision Hip", "Hemiarthroplasty"],
                            "Knee": ["Primary Total Knee Arthroplasty", "Revision Knee", "Partial Knee"],
                            "Spine": ["Cervical Fusion", "Lumbar Fusion", "Disc Replacement"],
                            "Trauma": ["Fracture Fixation", "ORIF", "External Fixation"],
                        }
                        case_type = random.choice(case_type_map.get(category, ["Surgery"]))

                        purchases.append({
                            "purchase_date": purchase_date.strftime("%Y-%m-%d"),
                            "facility_name": facility,
                            "department": "Orthopedic Surgery",
                            "vendor_name": vendor,
                            "product_category": category,
                            "product_subcategory": subcategory,
                            "product_description": product["desc"],
                            "catalog_number": catalog_number,
                            "unit_price": f"{unit_price:.2f}",
                            "quantity": quantity,
                            "total_cost": f"{total_cost:.2f}",
                            "surgeon_id": surgeon_id,
                            "surgeon_name": surgeon_name,
                            "case_type": case_type,
                            "clinical_equivalency_group": product["equiv"],
                        })
                        rows_generated += 1

                        if rows_generated >= target_rows:
                            break

                    if rows_generated >= target_rows:
                        break

                if rows_generated >= target_rows:
                    break

            if rows_generated >= target_rows:
                break

    purchases.sort(key=lambda x: x["purchase_date"])

    with open(output_path, "w", newline="") as f:
        fieldnames = [
            "purchase_date", "facility_name", "department", "vendor_name",
            "product_category", "product_subcategory", "product_description",
            "catalog_number", "unit_price", "quantity", "total_cost",
            "surgeon_id", "surgeon_name", "case_type", "clinical_equivalency_group"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(purchases)

    print(f"Generated {len(purchases)} hospital purchase records")


def generate_vendor_catalog(
    vendor_name: str,
    filename: str,
    price_discount: float
) -> None:
    """Generate vendor catalog CSV with alternative pricing."""
    output_path = Path(f"data/sample_data/{filename}")

    catalog_items = []

    for category, subcategories in PRODUCTS.items():
        for subcategory, products in subcategories.items():
            for product in products:
                should_include = random.random() < 0.85

                if should_include:
                    list_price = (product["price_range"][0] + product["price_range"][1]) / 2
                    contract_price = list_price * (1 - price_discount)

                    materials = {
                        "Hip": ["Titanium Alloy", "Cobalt Chrome", "Ceramic"],
                        "Knee": ["Cobalt Chrome", "Titanium", "UHMWPE"],
                        "Spine": ["Titanium", "PEEK", "Cobalt Chrome"],
                        "Trauma": ["Stainless Steel", "Titanium", "Carbon Fiber"],
                    }
                    material = random.choice(materials.get(category, ["Surgical Grade"]))

                    fda_class_map = {
                        "Hip": "Class III",
                        "Knee": "Class III",
                        "Spine": "Class II",
                        "Trauma": "Class II",
                    }
                    fda_class = fda_class_map.get(category, "Class II")

                    catalog_number = generate_catalog_number(vendor_name, product["desc"])

                    catalog_items.append({
                        "vendor_name": vendor_name,
                        "product_category": category,
                        "product_subcategory": subcategory,
                        "product_description": product["desc"],
                        "catalog_number": catalog_number,
                        "list_price": f"{list_price:.2f}",
                        "contract_price": f"{contract_price:.2f}",
                        "clinical_equivalency_group": product["equiv"],
                        "fda_class": fda_class,
                        "material": material,
                    })

    for _ in range(5):
        catalog_items.append({
            "vendor_name": vendor_name,
            "product_category": "Orthopedic",
            "product_subcategory": "Specialty",
            "product_description": f"Specialty Item {random.randint(1000, 9999)}",
            "catalog_number": f"{vendor_name[:3].upper()}-SPEC-{random.randint(100, 999)}",
            "list_price": f"{random.uniform(1000, 5000):.2f}",
            "contract_price": f"{random.uniform(800, 4000):.2f}",
            "clinical_equivalency_group": f"SPECIALTY_{random.randint(1, 10)}",
            "fda_class": "Class II",
            "material": "Various",
        })

    with open(output_path, "w", newline="") as f:
        fieldnames = [
            "vendor_name", "product_category", "product_subcategory",
            "product_description", "catalog_number", "list_price",
            "contract_price", "clinical_equivalency_group", "fda_class", "material"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(catalog_items)

    print(f"Generated {len(catalog_items)} catalog items for {vendor_name}")


if __name__ == "__main__":
    print("Generating synthetic orthopedic implant data...")

    generate_hospital_purchases()
    generate_vendor_catalog("Alternative Vendor A", "vendor_catalog_a.csv", 0.25)
    generate_vendor_catalog("Alternative Vendor B", "vendor_catalog_b.csv", 0.30)
    generate_vendor_catalog("Alternative Vendor C", "vendor_catalog_c.csv", 0.22)

    print("\nAll synthetic data generated successfully!")
