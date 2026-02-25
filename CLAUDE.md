# Orthopedic Implant Price Benchmarking Tool

## Purpose
A Python CLI tool that cross-references hospital orthopedic implant purchases against alternative vendor catalogs to identify cost savings opportunities. Built by a healthcare procurement analyst who has identified $10M+ in real orthopedic implant savings across hospital systems.

## Tech Stack
- Python 3.11+
- pandas for all data manipulation
- matplotlib + seaborn for static visualizations
- pytest for testing

## Project Structure
```
ortho-implant-benchmarking/
├── CLAUDE.md
├── README.md
├── LICENSE
├── requirements.txt
├── setup.py
├── .gitignore
├── data/
│   └── sample_data/
│       ├── hospital_purchases.csv
│       ├── vendor_catalog_a.csv
│       ├── vendor_catalog_b.csv
│       └── vendor_catalog_c.csv
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── cross_reference.py
│   ├── savings_calculator.py
│   ├── report_generator.py
│   └── visualization.py
├── tests/
│   ├── __init__.py
│   ├── test_cross_reference.py
│   ├── test_savings_calculator.py
│   └── test_data_loader.py
├── output/
│   └── .gitkeep
└── examples/
    └── basic_analysis.py
```

## Commands
- Install: `pip install -r requirements.txt`
- Run full analysis: `python examples/basic_analysis.py`
- Run tests: `pytest tests/ -v`
- Run single test: `pytest tests/test_cross_reference.py -v`

## Code Standards
- Use type hints on ALL function signatures and return types
- Use pathlib for all file paths, never os.path
- Use pandas DataFrames, never raw lists/dicts for tabular data
- Docstrings: Google style, on every public function
- No inline comments unless explaining non-obvious domain logic
- No "TODO" or "FIXME" comments
- Imports: stdlib first, third-party second, local third, separated by blank lines
- Max line length: 88 characters (Black formatter standard)
- Use f-strings, never .format() or % formatting
- Error handling: catch specific exceptions, never bare except

## Git Rules
- NEVER add "Co-Authored-By", "Generated with Claude", or any AI attribution to commit messages
- NEVER add emoji prefixes to commit messages
- Commit messages: imperative mood, concise, under 72 characters
- Examples: "Add cross-reference matching engine", "Fix edge case in savings calculation for zero-price items"

## Domain Context
- Orthopedic implants are Physician Preference Items (PPI) — surgeons choose specific vendors/products
- Major vendors: Medtronic, DePuy Synthes (J&J), Stryker, Smith+Nephew, Zimmer Biomet
- Product categories: Hip (primary, revision), Knee (primary, revision, partial), Spine (cervical, thoracolumbar), Trauma (nails, plates, screws)
- "Clinical equivalency" means products serve the same surgical purpose and can substitute for each other
- Price variation of 25-40% between vendors for equivalent products is common
- A "construct" is the full set of implants used in a single surgical case