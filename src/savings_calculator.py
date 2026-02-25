"""Calculate savings opportunities from cross-referenced purchase data."""

import logging
from datetime import datetime
from typing import Dict, Tuple

import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def calculate_annualized_projection(
    df: pd.DataFrame,
    date_column: str = "purchase_date"
) -> float:
    """Calculate annualization multiplier based on data date range.

    Args:
        df: DataFrame with purchase dates
        date_column: Name of the date column

    Returns:
        Multiplier to annualize data to 12 months
    """
    if date_column not in df.columns:
        logger.warning(f"Date column {date_column} not found, using 1.0 multiplier")
        return 1.0

    dates = pd.to_datetime(df[date_column], errors="coerce")
    dates = dates.dropna()

    if len(dates) == 0:
        logger.warning("No valid dates found, using 1.0 multiplier")
        return 1.0

    date_range_days = (dates.max() - dates.min()).days

    if date_range_days == 0:
        return 1.0

    multiplier = 365.0 / date_range_days
    logger.info(
        f"Date range: {date_range_days} days, annualization multiplier: {multiplier:.2f}"
    )

    return multiplier


def calculate_total_savings(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate per-unit and total savings for each matched purchase.

    Args:
        df: Cross-referenced purchase DataFrame

    Returns:
        DataFrame with savings calculations added
    """
    if "unit_price_current" not in df.columns or "contract_price_alternative" not in df.columns:
        logger.warning("Missing required price columns, cannot calculate savings")
        return df

    has_prices = (
        (df["match_confidence"] != "NO_MATCH") &
        df["unit_price_current"].notna() &
        df["contract_price_alternative"].notna()
    )

    df["per_unit_savings"] = pd.NA
    df.loc[has_prices, "per_unit_savings"] = (
        df.loc[has_prices, "unit_price_current"] -
        df.loc[has_prices, "contract_price_alternative"]
    )

    if "quantity" in df.columns:
        quantity_col = df["quantity"]
    elif "quantity_current" in df.columns:
        quantity_col = df["quantity_current"]
    else:
        logger.warning("No quantity column found, cannot calculate per-case savings")
        return df

    df["per_case_savings"] = pd.NA
    df.loc[has_prices, "per_case_savings"] = (
        df.loc[has_prices, "per_unit_savings"] * quantity_col.loc[has_prices]
    )

    annualization_multiplier = calculate_annualized_projection(df)
    df["annualized_savings"] = pd.NA
    df.loc[has_prices, "annualized_savings"] = (
        df.loc[has_prices, "per_case_savings"] * annualization_multiplier
    )

    total_savings = df.loc[has_prices, "per_case_savings"].sum()
    annualized_total = total_savings * annualization_multiplier

    logger.info(f"Total savings identified: ${total_savings:,.2f}")
    logger.info(f"Annualized savings projection: ${annualized_total:,.2f}")

    return df


def calculate_spend_summary(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate overall spend and savings summary.

    Args:
        df: Cross-referenced purchase DataFrame with savings calculated

    Returns:
        Dictionary with spend and savings metrics
    """
    total_spend_col = df.get("total_cost", df.get("total_cost_current"))
    if total_spend_col is None or total_spend_col.empty:
        logger.warning("No total_cost column found")
        return {}

    total_spend = total_spend_col.sum()

    if "match_confidence" in df.columns:
        matched = df[df["match_confidence"] != "NO_MATCH"]
    else:
        matched = df

    addressable_spend = (
        matched.get("total_cost", matched.get("total_cost_current")).sum()
    )

    if "per_case_savings" in matched.columns:
        has_savings = matched["per_case_savings"].notna()
        total_savings = matched.loc[has_savings, "per_case_savings"].sum()
    else:
        total_savings = 0.0

    annualization_multiplier = calculate_annualized_projection(df)
    annualized_savings = total_savings * annualization_multiplier
    annualized_spend = total_spend * annualization_multiplier

    savings_pct = (
        (total_savings / total_spend * 100) if total_spend > 0 else 0.0
    )
    addressable_savings_pct = (
        (total_savings / addressable_spend * 100) if addressable_spend > 0 else 0.0
    )

    summary = {
        "total_current_spend": total_spend,
        "total_addressable_spend": addressable_spend,
        "total_identified_savings": total_savings,
        "annualized_savings": annualized_savings,
        "annualized_spend": annualized_spend,
        "savings_percentage": savings_pct,
        "addressable_savings_percentage": addressable_savings_pct,
        "num_purchases": len(df),
        "num_matches": len(matched),
    }

    logger.info("Spend Summary:")
    logger.info(f"  Total Spend: ${summary['total_current_spend']:,.2f}")
    logger.info(f"  Addressable Spend: ${summary['total_addressable_spend']:,.2f}")
    logger.info(f"  Total Savings: ${summary['total_identified_savings']:,.2f}")
    logger.info(f"  Savings %: {summary['savings_percentage']:.1f}%")

    return summary


def rank_by_category(df: pd.DataFrame) -> pd.DataFrame:
    """Rank savings opportunities by product category.

    Args:
        df: Cross-referenced purchase DataFrame with savings calculated

    Returns:
        DataFrame with category-level savings ranked by total
    """
    if "per_case_savings" not in df.columns or "match_confidence" not in df.columns:
        return pd.DataFrame()

    matched = df[
        (df["match_confidence"] != "NO_MATCH") & (df["per_case_savings"].notna())
    ].copy()

    if len(matched) == 0:
        return pd.DataFrame()

    category_col = "product_category" if "product_category" in matched.columns else "product_category_current"

    category_savings = matched.groupby(category_col).agg(
        total_savings=("per_case_savings", "sum"),
        num_opportunities=("per_case_savings", "count"),
        avg_savings_per_case=("per_case_savings", "mean"),
    ).reset_index()

    category_savings.columns = ["product_category", "total_savings", "num_opportunities", "avg_savings_per_case"]

    annualization_multiplier = calculate_annualized_projection(matched)
    category_savings["annualized_savings"] = (
        category_savings["total_savings"] * annualization_multiplier
    )

    category_savings = category_savings.sort_values(
        "annualized_savings", ascending=False
    )

    return category_savings


def rank_by_vendor(df: pd.DataFrame) -> pd.DataFrame:
    """Rank savings opportunities by current vendor.

    Args:
        df: Cross-referenced purchase DataFrame with savings calculated

    Returns:
        DataFrame with vendor-level savings ranked by total
    """
    if "per_case_savings" not in df.columns or "match_confidence" not in df.columns:
        return pd.DataFrame()

    matched = df[
        (df["match_confidence"] != "NO_MATCH") & (df["per_case_savings"].notna())
    ].copy()

    if len(matched) == 0:
        return pd.DataFrame()

    vendor_col = "vendor_name" if "vendor_name" in matched.columns else "vendor_name_current"

    vendor_savings = matched.groupby(vendor_col).agg(
        total_savings=("per_case_savings", "sum"),
        num_opportunities=("per_case_savings", "count"),
        avg_savings_per_case=("per_case_savings", "mean"),
    ).reset_index()

    vendor_savings.columns = [
        "current_vendor", "total_savings", "num_opportunities", "avg_savings_per_case"
    ]

    annualization_multiplier = calculate_annualized_projection(matched)
    vendor_savings["annualized_savings"] = (
        vendor_savings["total_savings"] * annualization_multiplier
    )

    vendor_savings = vendor_savings.sort_values(
        "annualized_savings", ascending=False
    )

    return vendor_savings


def rank_by_facility(df: pd.DataFrame) -> pd.DataFrame:
    """Rank savings opportunities by facility.

    Args:
        df: Cross-referenced purchase DataFrame with savings calculated

    Returns:
        DataFrame with facility-level savings ranked by total
    """
    if "per_case_savings" not in df.columns or "match_confidence" not in df.columns:
        return pd.DataFrame()

    matched = df[
        (df["match_confidence"] != "NO_MATCH") & (df["per_case_savings"].notna())
    ].copy()

    if len(matched) == 0:
        return pd.DataFrame()

    facility_col = "facility_name" if "facility_name" in matched.columns else "facility_name_current"

    facility_savings = matched.groupby(facility_col).agg(
        total_savings=("per_case_savings", "sum"),
        num_opportunities=("per_case_savings", "count"),
        avg_savings_per_case=("per_case_savings", "mean"),
    ).reset_index()

    facility_savings.columns = [
        "facility", "total_savings", "num_opportunities", "avg_savings_per_case"
    ]

    annualization_multiplier = calculate_annualized_projection(matched)
    facility_savings["annualized_savings"] = (
        facility_savings["total_savings"] * annualization_multiplier
    )

    facility_savings = facility_savings.sort_values(
        "annualized_savings", ascending=False
    )

    return facility_savings


def rank_by_surgeon(df: pd.DataFrame) -> pd.DataFrame:
    """Rank savings opportunities by surgeon preference patterns.

    Args:
        df: Cross-referenced purchase DataFrame with savings calculated

    Returns:
        DataFrame with surgeon-level savings ranked by total
    """
    if "per_case_savings" not in df.columns or "match_confidence" not in df.columns:
        return pd.DataFrame()

    matched = df[
        (df["match_confidence"] != "NO_MATCH") & (df["per_case_savings"].notna())
    ].copy()

    if len(matched) == 0:
        return pd.DataFrame()

    surgeon_id_col = "surgeon_id" if "surgeon_id" in matched.columns else "surgeon_id_current"

    surgeon_savings = matched.groupby(surgeon_id_col).agg(
        total_savings=("per_case_savings", "sum"),
        num_cases=("per_case_savings", "count"),
        avg_savings_per_case=("per_case_savings", "mean"),
    ).reset_index()

    surgeon_savings.columns = [
        "surgeon_id", "total_savings", "num_cases", "avg_savings_per_case"
    ]

    annualization_multiplier = calculate_annualized_projection(matched)
    surgeon_savings["annualized_savings"] = (
        surgeon_savings["total_savings"] * annualization_multiplier
    )

    surgeon_savings = surgeon_savings.sort_values(
        "annualized_savings", ascending=False
    )

    return surgeon_savings


def identify_top_opportunities(
    df: pd.DataFrame,
    top_n: int = 20
) -> pd.DataFrame:
    """Identify top N savings opportunities ranked by annualized impact.

    Args:
        df: Cross-referenced purchase DataFrame with savings calculated
        top_n: Number of top opportunities to return

    Returns:
        DataFrame with top N opportunities
    """
    if "per_case_savings" not in df.columns or "match_confidence" not in df.columns:
        return pd.DataFrame()

    matched = df[
        (df["match_confidence"] != "NO_MATCH") & (df["per_case_savings"].notna())
    ].copy()

    if len(matched) == 0:
        return pd.DataFrame()

    annualization_multiplier = calculate_annualized_projection(matched)

    if "quantity" in matched.columns:
        quantity_col = matched["quantity"]
    elif "quantity_current" in matched.columns:
        quantity_col = matched["quantity_current"]
    else:
        quantity_col = pd.Series([1] * len(matched), index=matched.index)

    annual_volume = quantity_col * annualization_multiplier

    product_desc_col = "product_description" if "product_description" in matched.columns else "product_description_current"
    product_cat_col = "product_category" if "product_category" in matched.columns else "product_category_current"
    vendor_col = "vendor_name" if "vendor_name" in matched.columns else "vendor_name_current"
    price_col = "unit_price" if "unit_price" in matched.columns else "unit_price_current"

    opportunities = pd.DataFrame({
        "product_description": matched[product_desc_col],
        "product_category": matched[product_cat_col],
        "current_vendor": matched[vendor_col],
        "current_price": matched[price_col],
        "alternative_vendor": matched["vendor_name_alternative"],
        "alternative_price": matched["contract_price_alternative"],
        "savings_per_unit": matched["per_unit_savings"],
        "annual_volume": annual_volume,
        "annualized_savings": matched["annualized_savings"],
        "match_confidence": matched["match_confidence"],
    })

    opportunities = opportunities.sort_values(
        "annualized_savings", ascending=False
    ).head(top_n)

    logger.info(f"Identified top {len(opportunities)} savings opportunities")

    return opportunities
