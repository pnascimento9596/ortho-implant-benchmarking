"""Generate publication-quality visualizations for savings analysis."""

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sns.set_style("whitegrid")
sns.set_palette("Set2")

CHART_DPI = 300
FIGSIZE_STANDARD = (12, 6)
FIGSIZE_TALL = (10, 8)


def save_figure(fig: plt.Figure, output_dir: Path, filename: str) -> None:
    """Save figure as both PNG and PDF.

    Args:
        fig: Matplotlib figure
        output_dir: Directory to save files
        filename: Base filename without extension
    """
    png_path = output_dir / f"{filename}.png"
    pdf_path = output_dir / f"{filename}.pdf"

    fig.savefig(png_path, dpi=CHART_DPI, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")

    logger.info(f"Saved {filename} to {output_dir}")


def plot_savings_by_category(
    category_savings: pd.DataFrame,
    output_dir: Path
) -> None:
    """Generate horizontal bar chart of savings by product category.

    Args:
        category_savings: DataFrame with category-level savings
        output_dir: Directory to save chart
    """
    if category_savings.empty:
        logger.warning("No category savings data to plot")
        return

    fig, ax = plt.subplots(figsize=FIGSIZE_STANDARD)

    category_savings = category_savings.sort_values("annualized_savings")

    bars = ax.barh(
        category_savings["product_category"],
        category_savings["annualized_savings"],
        color=sns.color_palette("Set2", len(category_savings))
    )

    for bar in bars:
        width = bar.get_width()
        ax.text(
            width,
            bar.get_y() + bar.get_height() / 2,
            f"${width:,.0f}",
            ha="left",
            va="center",
            fontsize=10,
            fontweight="bold"
        )

    ax.set_xlabel("Annualized Savings ($)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Product Category", fontsize=12, fontweight="bold")
    ax.set_title(
        "Annualized Savings by Product Category",
        fontsize=14,
        fontweight="bold",
        pad=20
    )

    plt.tight_layout()
    save_figure(fig, output_dir, "savings_by_category")
    plt.close(fig)


def plot_current_vs_alternative_pricing(
    opportunities: pd.DataFrame,
    output_dir: Path,
    top_n: int = 15
) -> None:
    """Generate grouped bar chart comparing current vs alternative pricing.

    Args:
        opportunities: DataFrame with top opportunities
        output_dir: Directory to save chart
        top_n: Number of top products to show
    """
    if opportunities.empty:
        logger.warning("No opportunities data to plot")
        return

    top_opportunities = opportunities.head(top_n)

    product_labels = [
        desc[:30] + "..." if len(desc) > 30 else desc
        for desc in top_opportunities["product_description"]
    ]

    x = range(len(product_labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=FIGSIZE_TALL)

    bars1 = ax.bar(
        [i - width/2 for i in x],
        top_opportunities["current_price"],
        width,
        label="Current Price",
        color="#3498db"
    )
    bars2 = ax.bar(
        [i + width/2 for i in x],
        top_opportunities["alternative_price"],
        width,
        label="Alternative Price",
        color="#2ecc71"
    )

    ax.set_ylabel("Price ($)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Product", fontsize=12, fontweight="bold")
    ax.set_title(
        f"Current vs Alternative Pricing - Top {len(product_labels)} Products",
        fontsize=14,
        fontweight="bold",
        pad=20
    )
    ax.set_xticks(x)
    ax.set_xticklabels(product_labels, rotation=45, ha="right", fontsize=9)
    ax.legend(loc="upper right", fontsize=10)

    plt.tight_layout()
    save_figure(fig, output_dir, "current_vs_alternative_pricing")
    plt.close(fig)


def plot_savings_by_facility(
    facility_savings: pd.DataFrame,
    output_dir: Path
) -> None:
    """Generate bar chart of savings distribution by facility.

    Args:
        facility_savings: DataFrame with facility-level savings
        output_dir: Directory to save chart
    """
    if facility_savings.empty:
        logger.warning("No facility savings data to plot")
        return

    fig, ax = plt.subplots(figsize=FIGSIZE_STANDARD)

    facility_savings = facility_savings.sort_values("annualized_savings")

    bars = ax.barh(
        facility_savings["facility"],
        facility_savings["annualized_savings"],
        color=sns.color_palette("Set2", len(facility_savings))
    )

    total_savings = facility_savings["annualized_savings"].sum()

    for bar in bars:
        width = bar.get_width()
        percentage = (width / total_savings * 100) if total_savings > 0 else 0
        ax.text(
            width,
            bar.get_y() + bar.get_height() / 2,
            f"${width:,.0f} ({percentage:.1f}%)",
            ha="left",
            va="center",
            fontsize=10,
            fontweight="bold"
        )

    ax.set_xlabel("Annualized Savings ($)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Facility", fontsize=12, fontweight="bold")
    ax.set_title(
        "Annualized Savings by Facility",
        fontsize=14,
        fontweight="bold",
        pad=20
    )

    plt.tight_layout()
    save_figure(fig, output_dir, "savings_by_facility")
    plt.close(fig)


def plot_surgeon_opportunities(
    surgeon_savings: pd.DataFrame,
    output_dir: Path,
    top_n: int = 10
) -> None:
    """Generate bar chart of top surgeons by savings opportunity.

    Args:
        surgeon_savings: DataFrame with surgeon-level savings
        output_dir: Directory to save chart
        top_n: Number of top surgeons to show
    """
    if surgeon_savings.empty:
        logger.warning("No surgeon savings data to plot")
        return

    top_surgeons = surgeon_savings.head(top_n).sort_values("annualized_savings")

    fig, ax = plt.subplots(figsize=FIGSIZE_STANDARD)

    bars = ax.barh(
        top_surgeons["surgeon_id"],
        top_surgeons["annualized_savings"],
        color=sns.color_palette("Set2", len(top_surgeons))
    )

    for bar in bars:
        width = bar.get_width()
        ax.text(
            width,
            bar.get_y() + bar.get_height() / 2,
            f"${width:,.0f}",
            ha="left",
            va="center",
            fontsize=10,
            fontweight="bold"
        )

    ax.set_xlabel("Annualized Savings Potential ($)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Surgeon ID", fontsize=12, fontweight="bold")
    ax.set_title(
        f"Top {len(top_surgeons)} Surgeons by Savings Opportunity",
        fontsize=14,
        fontweight="bold",
        pad=20
    )

    plt.tight_layout()
    save_figure(fig, output_dir, "surgeon_savings_opportunities")
    plt.close(fig)


def plot_match_confidence_distribution(
    df: pd.DataFrame,
    output_dir: Path
) -> None:
    """Generate pie chart showing match confidence distribution.

    Args:
        df: Cross-referenced purchase DataFrame
        output_dir: Directory to save chart
    """
    confidence_counts = df["match_confidence"].value_counts()

    if confidence_counts.empty:
        logger.warning("No match confidence data to plot")
        return

    fig, ax = plt.subplots(figsize=(10, 8))

    colors = {
        "HIGH": "#2ecc71",
        "MEDIUM": "#f39c12",
        "LOW": "#e74c3c",
        "NO_MATCH": "#95a5a6"
    }

    plot_colors = [colors.get(conf, "#95a5a6") for conf in confidence_counts.index]

    wedges, texts, autotexts = ax.pie(
        confidence_counts.values,
        labels=confidence_counts.index,
        autopct="%1.1f%%",
        startangle=90,
        colors=plot_colors,
        textprops={"fontsize": 12, "fontweight": "bold"}
    )

    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontsize(11)

    ax.set_title(
        "Match Confidence Distribution",
        fontsize=14,
        fontweight="bold",
        pad=20
    )

    plt.tight_layout()
    save_figure(fig, output_dir, "match_confidence_distribution")
    plt.close(fig)


def plot_monthly_spend_trend(
    df: pd.DataFrame,
    output_dir: Path
) -> None:
    """Generate dual-axis line chart of monthly spend with cumulative savings.

    Args:
        df: Cross-referenced purchase DataFrame
        output_dir: Directory to save chart
    """
    df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")
    df = df.dropna(subset=["purchase_date"])

    if df.empty:
        logger.warning("No date data to plot monthly trends")
        return

    df["year_month"] = df["purchase_date"].dt.to_period("M")

    monthly_spend = df.groupby("year_month").agg(
        total_spend=("total_cost_current", "sum") if "total_cost_current" in df.columns
        else ("total_cost", "sum")
    ).reset_index()

    matched_df = df[df["match_confidence"] != "NO_MATCH"].copy()
    if not matched_df.empty and "per_case_savings" in matched_df.columns:
        monthly_savings = matched_df.groupby("year_month").agg(
            savings=("per_case_savings", "sum")
        ).reset_index()
        monthly_savings["cumulative_savings"] = monthly_savings["savings"].cumsum()

        monthly_data = monthly_spend.merge(monthly_savings, on="year_month", how="left")
        monthly_data["cumulative_savings"].fillna(0, inplace=True)
    else:
        monthly_data = monthly_spend
        monthly_data["cumulative_savings"] = 0

    monthly_data["year_month_str"] = monthly_data["year_month"].astype(str)

    fig, ax1 = plt.subplots(figsize=FIGSIZE_STANDARD)

    color1 = "#3498db"
    ax1.set_xlabel("Month", fontsize=12, fontweight="bold")
    ax1.set_ylabel("Monthly Spend ($)", fontsize=12, fontweight="bold", color=color1)
    ax1.plot(
        monthly_data["year_month_str"],
        monthly_data["total_spend"],
        color=color1,
        marker="o",
        linewidth=2,
        label="Monthly Spend"
    )
    ax1.tick_params(axis="y", labelcolor=color1)
    ax1.tick_params(axis="x", rotation=45)

    ax2 = ax1.twinx()
    color2 = "#2ecc71"
    ax2.set_ylabel(
        "Cumulative Savings ($)",
        fontsize=12,
        fontweight="bold",
        color=color2
    )
    ax2.plot(
        monthly_data["year_month_str"],
        monthly_data["cumulative_savings"],
        color=color2,
        marker="s",
        linewidth=2,
        linestyle="--",
        label="Cumulative Savings"
    )
    ax2.tick_params(axis="y", labelcolor=color2)

    ax1.set_title(
        "Monthly Spend Trend with Cumulative Savings",
        fontsize=14,
        fontweight="bold",
        pad=20
    )

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper left")

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    save_figure(fig, output_dir, "monthly_spend_trend")
    plt.close(fig)


def generate_all_visualizations(
    output_dir: Path,
    df: pd.DataFrame,
    opportunities: pd.DataFrame,
    category_savings: pd.DataFrame,
    facility_savings: pd.DataFrame,
    surgeon_savings: pd.DataFrame
) -> None:
    """Generate all visualizations for the savings analysis.

    Args:
        output_dir: Directory to save charts
        df: Cross-referenced purchase DataFrame
        opportunities: Top savings opportunities
        category_savings: Category-level savings
        facility_savings: Facility-level savings
        surgeon_savings: Surgeon-level savings
    """
    logger.info(f"Generating visualizations in {output_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    plot_savings_by_category(category_savings, output_dir)
    plot_current_vs_alternative_pricing(opportunities, output_dir)
    plot_savings_by_facility(facility_savings, output_dir)
    plot_surgeon_opportunities(surgeon_savings, output_dir)
    plot_match_confidence_distribution(df, output_dir)
    plot_monthly_spend_trend(df, output_dir)

    logger.info("All visualizations generated successfully")
