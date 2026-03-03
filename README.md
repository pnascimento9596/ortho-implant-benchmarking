# Orthopedic Implant Price Benchmarking Tool

![Python Version](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen)

A Python CLI tool that cross-references hospital orthopedic implant purchases against alternative vendor catalogs to identify cost savings opportunities while maintaining clinical equivalency.

## Why This Matters

Orthopedic implants represent one of the most expensive categories in hospital supply chains, with annual spending often exceeding tens of millions per health system. Unlike commodity medical supplies, orthopedic devices fall under "Physician Preference Items" (PPI) — products specifically chosen by individual surgeons based on their training, experience, and clinical judgment. This creates a unique procurement challenge: while hospitals negotiate contracts and manage budgets, surgeons ultimately drive product selection.

This dynamic leads to fragmented purchasing patterns, vendor lock-in, and price opacity. A surgeon trained on Stryker hip systems will typically continue using Stryker throughout their career, even if a clinically equivalent DePuy or Zimmer system costs 25-30% less. Multiply this across dozens of surgeons, hundreds of procedures, and multiple product categories, and the savings opportunity becomes substantial.

Traditional procurement approaches struggle here because they lack the clinical data to identify equivalent alternatives and the financial transparency to quantify the opportunity. This tool bridges that gap. By systematically cross-referencing actual purchase history against alternative vendor pricing and mapping products to clinical equivalency groups, it surfaces concrete savings opportunities with the financial and clinical context needed for surgeon engagement. The result: data-driven Value Analysis Committee discussions, targeted vendor negotiations, and ultimately, sustainable cost reduction without compromising patient care.

I built this tool after identifying over $10M in orthopedic implant savings across hospital systems through manual analysis. This automates that process.

## Features

- **Automated Data Loading & Validation**: Load hospital purchase data and vendor catalogs with built-in schema validation, data cleaning, and quality checks
- **Intelligent Cross-Referencing**: Match purchases to alternatives using exact clinical equivalency groups (HIGH confidence) and fuzzy category matching (MEDIUM/LOW confidence)
- **Comprehensive Savings Analysis**: Calculate per-unit, per-case, and annualized savings projections with rankings by category, facility, surgeon, and vendor
- **Professional Reporting**: Generate markdown reports with executive summaries, methodology explanations, top opportunities tables, and implementation guidance
- **Publication-Quality Visualizations**: Create charts showing savings by category, current vs alternative pricing, facility comparison, surgeon opportunities, match confidence distribution, and monthly spend trends
- **Robust Testing**: Comprehensive pytest test suite covering edge cases, data validation, and calculation accuracy

## Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/paulonascimento/ortho-implant-benchmarking.git
cd ortho-implant-benchmarking
pip install -r requirements.txt
```

## Usage

### Quick Start

Run the complete analysis pipeline on sample data:

```bash
python examples/basic_analysis.py
```

This will:
1. Load hospital purchase data and vendor catalogs
2. Cross-reference purchases against alternatives
3. Calculate savings opportunities
4. Generate a detailed markdown report
5. Create publication-quality visualizations

All outputs are saved to `output/`:
- `savings_report.md` - Comprehensive analysis report
- `*.png` and `*.pdf` - Charts and visualizations

### Programmatic Usage

Use the modules directly in your own scripts:

```python
from pathlib import Path
from src.data_loader import load_hospital_purchases, load_all_vendor_catalogs
from src.cross_reference import cross_reference_purchases
from src.savings_calculator import calculate_total_savings, identify_top_opportunities

# Load data
purchases = load_hospital_purchases(Path("data/sample_data/hospital_purchases.csv"))
catalogs = load_all_vendor_catalogs(Path("data/sample_data"))

# Cross-reference and calculate savings
matched = cross_reference_purchases(purchases, catalogs)
matched = calculate_total_savings(matched)

# Get top opportunities
top_20 = identify_top_opportunities(matched, top_n=20)
print(top_20)
```

## Architecture

### Module Overview

- **`data_loader.py`**: Load and validate CSV data with schema enforcement, vendor name standardization, duplicate removal, and data quality logging
- **`cross_reference.py`**: Match purchases to catalog alternatives using exact equivalency group matching and fuzzy category-based fallback with confidence scoring
- **`savings_calculator.py`**: Calculate savings metrics including per-unit, per-case, and annualized projections with rankings by multiple dimensions
- **`report_generator.py`**: Generate professional markdown reports with executive summaries, methodology, top opportunities, and implementation recommendations
- **`visualization.py`**: Create publication-quality charts using matplotlib and seaborn with consistent styling and dual-format output (PNG/PDF)

### Data Flow

```
Hospital Purchases CSV  ──┐
                          ├──> Data Loader ──> Cross Reference ──> Savings Calculator ──┬──> Report Generator
Vendor Catalog CSVs    ──┘                                                               └──> Visualization
```

## Data Dictionary

### Hospital Purchases CSV

| Column | Type | Description |
|--------|------|-------------|
| `purchase_date` | date | Date of purchase transaction |
| `facility_name` | string | Hospital facility name |
| `department` | string | Department (typically "Orthopedic Surgery") |
| `vendor_name` | string | Current vendor (e.g., Stryker, DePuy Synthes) |
| `product_category` | string | Product category (Hip, Knee, Spine, Trauma) |
| `product_subcategory` | string | Subcategory (e.g., Primary Cementless, Primary PS) |
| `product_description` | string | Detailed product description |
| `catalog_number` | string | Vendor catalog/SKU number |
| `unit_price` | float | Price per unit |
| `quantity` | integer | Quantity purchased |
| `total_cost` | float | Total cost (unit_price × quantity) |
| `surgeon_id` | string | Surgeon identifier |
| `surgeon_name` | string | Surgeon name |
| `case_type` | string | Surgical case type |
| `clinical_equivalency_group` | string | Clinical equivalency group identifier |

### Vendor Catalog CSV

| Column | Type | Description |
|--------|------|-------------|
| `vendor_name` | string | Alternative vendor name |
| `product_category` | string | Product category |
| `product_subcategory` | string | Product subcategory |
| `product_description` | string | Product description |
| `catalog_number` | string | Vendor catalog number |
| `list_price` | float | List price |
| `contract_price` | float | Negotiated contract price |
| `clinical_equivalency_group` | string | Clinical equivalency group identifier |
| `fda_class` | string | FDA device classification (Class II, Class III) |
| `material` | string | Device material (e.g., Titanium, Cobalt Chrome) |

## Sample Output

```
======================================================================
ORTHOPEDIC IMPLANT SAVINGS ANALYSIS
======================================================================

Step 1: Loading hospital purchase data...
  ✓ Loaded 320 purchase records

Step 2: Loading vendor catalogs...
  ✓ Loaded 74 catalog items

Step 3: Cross-referencing purchases against catalogs...
  ✓ Cross-referenced 320 records

Step 4: Calculating savings opportunities...
  ✓ Identified $142,850.00 in savings

Step 5: Ranking savings by various dimensions...
  ✓ Identified top 20 opportunities

Step 6: Generating savings report...
  ✓ Report saved to output/savings_report.md

Step 7: Generating visualizations...
  ✓ Visualizations saved to output/

======================================================================
ANALYSIS COMPLETE - SUMMARY
======================================================================

Total Purchases Analyzed:      320
Products Cross-Referenced:     265
Current Annual Spend:          $1,245,890.00
Addressable Spend:             $1,089,450.00
Total Savings Identified:      $142,850.00
Annualized Savings Potential:  $285,700.00
Savings Percentage:            11.5%
Addressable Savings %:         13.1%
```

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

Run specific test modules:

```bash
pytest tests/test_cross_reference.py -v
```

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Author

**Paulo Nascimento**

Healthcare procurement analyst with $10M+ in documented orthopedic implant savings.

[LinkedIn](https://www.linkedin.com/in/paulo-nascimento)

---

> For the unified clinical engineering intelligence platform that incorporates and extends this analysis, see [CEIntel](https://github.com/pnascimento9596/ceintel) · [Live Demo](https://ceintel-rfp.streamlit.app)
