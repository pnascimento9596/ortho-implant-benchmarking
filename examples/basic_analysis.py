"""Complete pipeline example for orthopedic implant savings analysis."""

from pathlib import Path

from src.cross_reference import cross_reference_purchases
from src.data_loader import load_all_vendor_catalogs, load_hospital_purchases
from src.report_generator import generate_savings_report
from src.savings_calculator import (
    calculate_spend_summary,
    calculate_total_savings,
    identify_top_opportunities,
    rank_by_category,
    rank_by_facility,
    rank_by_surgeon,
    rank_by_vendor,
)
from src.visualization import generate_all_visualizations


def main() -> None:
    """Run complete orthopedic implant savings analysis pipeline."""
    print("\n" + "=" * 70)
    print("ORTHOPEDIC IMPLANT SAVINGS ANALYSIS")
    print("=" * 70 + "\n")

    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / "data" / "sample_data"
    output_dir = base_dir / "output"

    output_dir.mkdir(parents=True, exist_ok=True)

    print("Step 1: Loading hospital purchase data...")
    purchases_file = data_dir / "hospital_purchases.csv"
    purchases = load_hospital_purchases(purchases_file)
    print(f"  ✓ Loaded {len(purchases)} purchase records\n")

    print("Step 2: Loading vendor catalogs...")
    catalogs = load_all_vendor_catalogs(data_dir)
    print(f"  ✓ Loaded {len(catalogs)} catalog items\n")

    print("Step 3: Cross-referencing purchases against catalogs...")
    matched = cross_reference_purchases(purchases, catalogs)
    print(f"  ✓ Cross-referenced {len(matched)} records\n")

    print("Step 4: Calculating savings opportunities...")
    matched = calculate_total_savings(matched)
    summary = calculate_spend_summary(matched)
    print(f"  ✓ Identified ${summary['total_identified_savings']:,.2f} in savings\n")

    print("Step 5: Ranking savings by various dimensions...")
    opportunities = identify_top_opportunities(matched, top_n=20)
    category_savings = rank_by_category(matched)
    facility_savings = rank_by_facility(matched)
    surgeon_savings = rank_by_surgeon(matched)
    vendor_savings = rank_by_vendor(matched)
    print(f"  ✓ Identified top {len(opportunities)} opportunities\n")

    print("Step 6: Generating savings report...")
    report_path = output_dir / "savings_report.md"
    generate_savings_report(
        report_path,
        summary,
        matched,
        opportunities,
        category_savings,
        facility_savings,
        surgeon_savings,
        vendor_savings
    )
    print(f"  ✓ Report saved to {report_path}\n")

    print("Step 7: Generating visualizations...")
    generate_all_visualizations(
        output_dir,
        matched,
        opportunities,
        category_savings,
        facility_savings,
        surgeon_savings
    )
    print(f"  ✓ Visualizations saved to {output_dir}\n")

    print("=" * 70)
    print("ANALYSIS COMPLETE - SUMMARY")
    print("=" * 70 + "\n")

    print(f"Total Purchases Analyzed:      {summary['num_purchases']:,}")
    print(f"Products Cross-Referenced:     {summary['num_matches']:,}")
    print(f"Current Annual Spend:          ${summary['annualized_spend']:,.2f}")
    print(f"Addressable Spend:             ${summary['total_addressable_spend']:,.2f}")
    print(f"Total Savings Identified:      ${summary['total_identified_savings']:,.2f}")
    print(f"Annualized Savings Potential:  ${summary['annualized_savings']:,.2f}")
    print(f"Savings Percentage:            {summary['savings_percentage']:.1f}%")
    print(f"Addressable Savings %:         {summary['addressable_savings_percentage']:.1f}%")

    if len(opportunities) > 0:
        print("\n" + "-" * 70)
        print("TOP 5 SAVINGS OPPORTUNITIES")
        print("-" * 70 + "\n")

        for idx, row in opportunities.head(5).iterrows():
            rank = opportunities.index.get_loc(idx) + 1
            print(f"{rank}. {row['product_description'][:50]}")
            print(f"   Category: {row['product_category']}")
            print(f"   Current: {row['current_vendor']} @ ${row['current_price']:,.2f}")
            print(f"   Alternative: {row['alternative_vendor']} @ ${row['alternative_price']:,.2f}")
            print(f"   Savings: ${row['savings_per_unit']:,.2f}/unit | Annual: ${row['annualized_savings']:,.2f}")
            print(f"   Confidence: {row['match_confidence']}\n")

    print("=" * 70)
    print(f"\nAll outputs saved to: {output_dir}")
    print("Review savings_report.md for detailed analysis and recommendations.\n")


if __name__ == "__main__":
    main()
