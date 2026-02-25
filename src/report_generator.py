"""Generate professional savings analysis reports."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Dict

import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def format_currency(value: float) -> str:
    """Format value as currency string.

    Args:
        value: Numeric value

    Returns:
        Formatted currency string
    """
    if pd.isna(value):
        return "N/A"
    return f"${value:,.2f}"


def format_percentage(value: float) -> str:
    """Format value as percentage string.

    Args:
        value: Numeric value

    Returns:
        Formatted percentage string
    """
    if pd.isna(value):
        return "N/A"
    return f"{value:.1f}%"


def generate_executive_summary(
    summary: Dict[str, float],
    df: pd.DataFrame
) -> str:
    """Generate executive summary section.

    Args:
        summary: Spend summary dictionary
        df: Cross-referenced purchase DataFrame

    Returns:
        Markdown formatted executive summary
    """
    dates = pd.to_datetime(df["purchase_date"], errors="coerce").dropna()
    date_range = f"{dates.min().strftime('%Y-%m-%d')} to {dates.max().strftime('%Y-%m-%d')}"

    sections = [
        "## Executive Summary\n",
        f"**Analysis Date:** {datetime.now().strftime('%Y-%m-%d')}\n",
        f"**Data Period:** {date_range}\n",
        f"**Total Purchases Analyzed:** {summary.get('num_purchases', 0):,}\n",
        f"**Products Cross-Referenced:** {summary.get('num_matches', 0):,}\n",
        f"\n### Financial Impact\n",
        f"- **Current Annual Spend:** {format_currency(summary.get('annualized_spend', 0))}\n",
        f"- **Total Savings Identified:** {format_currency(summary.get('total_identified_savings', 0))}\n",
        f"- **Annualized Savings Potential:** {format_currency(summary.get('annualized_savings', 0))}\n",
        f"- **Savings Percentage:** {format_percentage(summary.get('savings_percentage', 0))}\n",
        f"- **Addressable Spend:** {format_currency(summary.get('total_addressable_spend', 0))}\n",
        f"- **Savings as % of Addressable:** {format_percentage(summary.get('addressable_savings_percentage', 0))}\n",
    ]

    return "".join(sections)


def generate_methodology_section() -> str:
    """Generate methodology explanation section.

    Returns:
        Markdown formatted methodology section
    """
    sections = [
        "\n## Methodology\n",
        "\nThis analysis cross-references hospital orthopedic implant purchases ",
        "against alternative vendor catalogs to identify cost savings opportunities ",
        "while maintaining clinical equivalency.\n",
        "\n### Matching Approach\n",
        "1. **Exact Match (HIGH Confidence):** Products matched on clinical ",
        "equivalency groups, indicating functionally identical products that ",
        "serve the same surgical purpose.\n",
        "2. **Fuzzy Match (MEDIUM/LOW Confidence):** Products matched on category ",
        "and subcategory when exact equivalency data is unavailable. Match scores ",
        ">0.85 = MEDIUM confidence, 0.70-0.85 = LOW confidence.\n",
        "3. **No Match:** No clinically equivalent alternative identified in vendor catalogs.\n",
        "\n### Savings Calculation\n",
        "- Per-unit savings calculated as current price minus alternative contract price\n",
        "- Annualized projections extrapolate from actual purchase data to 12-month period\n",
        "- Only HIGH and MEDIUM confidence matches included in primary recommendations\n",
    ]

    return "".join(sections)


def generate_top_opportunities_table(opportunities: pd.DataFrame) -> str:
    """Generate top opportunities table section.

    Args:
        opportunities: DataFrame with top savings opportunities

    Returns:
        Markdown formatted table
    """
    if opportunities.empty:
        return "\n## Top Savings Opportunities\n\nNo opportunities identified.\n"

    sections = [
        "\n## Top 20 Savings Opportunities\n",
        "\n| Rank | Product | Category | Current Vendor | Current Price | ",
        "Alternative Vendor | Alternative Price | Savings/Unit | Annual Volume | ",
        "Annualized Savings | Confidence |\n",
        "|------|---------|----------|----------------|---------------|",
        "-------------------|-------------------|--------------|---------------|",
        "--------------------|------------|\n",
    ]

    for idx, row in opportunities.iterrows():
        rank = opportunities.index.get_loc(idx) + 1
        sections.append(
            f"| {rank} | {row['product_description'][:40]} | "
            f"{row['product_category']} | {row['current_vendor']} | "
            f"{format_currency(row['current_price'])} | "
            f"{row['alternative_vendor']} | "
            f"{format_currency(row['alternative_price'])} | "
            f"{format_currency(row['savings_per_unit'])} | "
            f"{row['annual_volume']:.0f} | "
            f"{format_currency(row['annualized_savings'])} | "
            f"{row['match_confidence']} |\n"
        )

    return "".join(sections)


def generate_category_breakdown(category_savings: pd.DataFrame) -> str:
    """Generate category breakdown section.

    Args:
        category_savings: DataFrame with category-level savings

    Returns:
        Markdown formatted category breakdown
    """
    if category_savings.empty:
        return "\n## Category Breakdown\n\nNo savings by category.\n"

    sections = [
        "\n## Savings by Product Category\n",
        "\n| Category | Total Savings | Annualized Savings | ",
        "Opportunities | Avg Savings/Case |\n",
        "|----------|---------------|--------------------|--------------",
        "|------------------|\n",
    ]

    for _, row in category_savings.iterrows():
        sections.append(
            f"| {row['product_category']} | "
            f"{format_currency(row['total_savings'])} | "
            f"{format_currency(row['annualized_savings'])} | "
            f"{row['num_opportunities']:.0f} | "
            f"{format_currency(row['avg_savings_per_case'])} |\n"
        )

    return "".join(sections)


def generate_facility_comparison(facility_savings: pd.DataFrame) -> str:
    """Generate facility comparison section.

    Args:
        facility_savings: DataFrame with facility-level savings

    Returns:
        Markdown formatted facility comparison
    """
    if facility_savings.empty:
        return "\n## Facility Comparison\n\nNo facility data available.\n"

    sections = [
        "\n## Savings by Facility\n",
        "\n| Facility | Total Savings | Annualized Savings | ",
        "Opportunities | Avg Savings/Case |\n",
        "|----------|---------------|--------------------|--------------",
        "|------------------|\n",
    ]

    for _, row in facility_savings.iterrows():
        sections.append(
            f"| {row['facility']} | "
            f"{format_currency(row['total_savings'])} | "
            f"{format_currency(row['annualized_savings'])} | "
            f"{row['num_opportunities']:.0f} | "
            f"{format_currency(row['avg_savings_per_case'])} |\n"
        )

    return "".join(sections)


def generate_surgeon_analysis(surgeon_savings: pd.DataFrame) -> str:
    """Generate surgeon preference analysis section.

    Args:
        surgeon_savings: DataFrame with surgeon-level savings

    Returns:
        Markdown formatted surgeon analysis
    """
    if surgeon_savings.empty:
        return "\n## Surgeon Preference Analysis\n\nNo surgeon data available.\n"

    sections = [
        "\n## Surgeon Preference Analysis\n",
        "\n*Note: Surgeon identifiers used for internal analysis. ",
        "Individual surgeon engagement required for implementation.*\n",
        "\n| Surgeon ID | Total Savings | Annualized Savings | ",
        "Cases | Avg Savings/Case |\n",
        "|------------|---------------|--------------------|---------",
        "|------------------|\n",
    ]

    top_10 = surgeon_savings.head(10)
    for _, row in top_10.iterrows():
        sections.append(
            f"| {row['surgeon_id']} | "
            f"{format_currency(row['total_savings'])} | "
            f"{format_currency(row['annualized_savings'])} | "
            f"{row['num_cases']:.0f} | "
            f"{format_currency(row['avg_savings_per_case'])} |\n"
        )

    return "".join(sections)


def generate_vendor_recommendations(vendor_savings: pd.DataFrame) -> str:
    """Generate vendor consolidation recommendations.

    Args:
        vendor_savings: DataFrame with vendor-level savings

    Returns:
        Markdown formatted vendor recommendations
    """
    if vendor_savings.empty:
        return "\n## Vendor Consolidation Recommendations\n\nNo vendor data available.\n"

    sections = [
        "\n## Vendor Consolidation Recommendations\n",
        "\nThe following current vendors present the highest savings opportunities ",
        "through contract renegotiation or vendor consolidation:\n",
        "\n| Current Vendor | Total Savings | Annualized Savings | ",
        "Opportunities | Avg Savings/Case |\n",
        "|----------------|---------------|--------------------|--------------",
        "|------------------|\n",
    ]

    for _, row in vendor_savings.iterrows():
        sections.append(
            f"| {row['current_vendor']} | "
            f"{format_currency(row['total_savings'])} | "
            f"{format_currency(row['annualized_savings'])} | "
            f"{row['num_opportunities']:.0f} | "
            f"{format_currency(row['avg_savings_per_case'])} |\n"
        )

    return "".join(sections)


def generate_implementation_notes() -> str:
    """Generate implementation notes section.

    Returns:
        Markdown formatted implementation notes
    """
    sections = [
        "\n## Implementation Considerations\n",
        "\n### Surgeon Preference Management\n",
        "- Orthopedic implants are Physician Preference Items (PPI)\n",
        "- Individual surgeon engagement and buy-in critical for success\n",
        "- Clinical evaluation trials typically required before switching\n",
        "- Value Analysis Committee review recommended for standardization initiatives\n",
        "\n### Contract Timeline\n",
        "- Review existing vendor contract terms and termination clauses\n",
        "- Typical implant contracts: 2-3 year terms with 90-day termination notice\n",
        "- Coordinate timing with contract renewal cycles when possible\n",
        "- Consider renegotiation leverage before full vendor switch\n",
        "\n### Clinical Evaluation Requirements\n",
        "- FDA Class II/III devices require clinical equivalency validation\n",
        "- Surgeons should evaluate alternative products hands-on when possible\n",
        "- Review clinical literature supporting alternative products\n",
        "- Consider product training requirements for OR staff\n",
        "\n### Product Trial Logistics\n",
        "- Consignment inventory arrangements during evaluation period\n",
        "- Case coverage support from alternative vendors\n",
        "- Parallel inventory management during transition\n",
        "- Expected transition period: 3-6 months per product category\n",
    ]

    return "".join(sections)


def generate_savings_report(
    output_path: Path,
    summary: Dict[str, float],
    df: pd.DataFrame,
    opportunities: pd.DataFrame,
    category_savings: pd.DataFrame,
    facility_savings: pd.DataFrame,
    surgeon_savings: pd.DataFrame,
    vendor_savings: pd.DataFrame
) -> None:
    """Generate comprehensive savings analysis report.

    Args:
        output_path: Path to save report
        summary: Spend summary dictionary
        df: Cross-referenced purchase DataFrame
        opportunities: Top savings opportunities
        category_savings: Category-level savings
        facility_savings: Facility-level savings
        surgeon_savings: Surgeon-level savings
        vendor_savings: Vendor-level savings
    """
    logger.info(f"Generating savings report: {output_path}")

    report_sections = [
        "# Orthopedic Implant Savings Analysis Report\n",
        generate_executive_summary(summary, df),
        generate_methodology_section(),
        generate_top_opportunities_table(opportunities),
        generate_category_breakdown(category_savings),
        generate_facility_comparison(facility_savings),
        generate_surgeon_analysis(surgeon_savings),
        generate_vendor_recommendations(vendor_savings),
        generate_implementation_notes(),
    ]

    report_content = "\n".join(report_sections)

    with open(output_path, "w") as f:
        f.write(report_content)

    logger.info(f"Report saved to {output_path}")
