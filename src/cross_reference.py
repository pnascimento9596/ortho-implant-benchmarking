"""Cross-reference hospital purchases against vendor catalogs."""

import logging
from difflib import SequenceMatcher
from enum import Enum
from typing import Optional

import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MatchConfidence(Enum):
    """Confidence levels for product matching."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    NO_MATCH = "NO_MATCH"


def exact_match_on_equivalency(
    purchases: pd.DataFrame,
    catalogs: pd.DataFrame
) -> pd.DataFrame:
    """Match purchases to catalog items using clinical equivalency groups.

    Args:
        purchases: Hospital purchase DataFrame
        catalogs: Vendor catalog DataFrame

    Returns:
        DataFrame with matched purchases and alternative products
    """
    logger.info("Performing exact match on clinical_equivalency_group")

    if len(purchases) == 0 or len(catalogs) == 0:
        logger.info(f"Exact matches found: 0 of {len(purchases)}")
        return purchases.copy()

    if "clinical_equivalency_group" not in purchases.columns:
        logger.info(f"Exact matches found: 0 of {len(purchases)}")
        return purchases.copy()

    matched = purchases.merge(
        catalogs,
        on="clinical_equivalency_group",
        how="left",
        suffixes=("_current", "_alternative")
    )

    if "vendor_name_alternative" in matched.columns:
        has_match = matched["vendor_name_alternative"].notna()
        logger.info(f"Exact matches found: {has_match.sum()} of {len(purchases)}")
    else:
        logger.info(f"Exact matches found: 0 of {len(purchases)}")

    return matched


def fuzzy_match_score(str1: str, str2: str) -> float:
    """Calculate fuzzy match score between two strings.

    Args:
        str1: First string
        str2: Second string

    Returns:
        Match score between 0 and 1
    """
    if pd.isna(str1) or pd.isna(str2):
        return 0.0

    return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()


def fuzzy_match_on_category(
    unmatched_purchases: pd.DataFrame,
    catalogs: pd.DataFrame,
    threshold: float = 0.70
) -> pd.DataFrame:
    """Fuzzy match unmatched purchases using product category and subcategory.

    Args:
        unmatched_purchases: Purchases without exact matches
        catalogs: Vendor catalog DataFrame
        threshold: Minimum match score (default 0.70)

    Returns:
        DataFrame with fuzzy matched purchases
    """
    logger.info("Performing fuzzy match on category/subcategory")

    fuzzy_matches = []

    for idx, purchase_row in unmatched_purchases.iterrows():
        category_key = (
            f"{purchase_row['product_category']}_"
            f"{purchase_row['product_subcategory']}"
        )

        best_match = None
        best_score = 0.0

        for _, catalog_row in catalogs.iterrows():
            catalog_key = (
                f"{catalog_row['product_category']}_"
                f"{catalog_row['product_subcategory']}"
            )

            score = fuzzy_match_score(category_key, catalog_key)

            if score > best_score and score >= threshold:
                best_score = score
                best_match = catalog_row

        if best_match is not None:
            matched_row = purchase_row.copy()

            for col in catalogs.columns:
                if col not in ["product_category", "product_subcategory"]:
                    matched_row[f"{col}_alternative"] = best_match[col]
                else:
                    matched_row[f"{col}_alternative"] = best_match[col]

            matched_row["fuzzy_match_score"] = best_score
            fuzzy_matches.append(matched_row)

    if fuzzy_matches:
        fuzzy_df = pd.DataFrame(fuzzy_matches)
        logger.info(f"Fuzzy matches found: {len(fuzzy_df)}")
        return fuzzy_df
    else:
        logger.info("No fuzzy matches found")
        return pd.DataFrame()


def assign_match_confidence(df: pd.DataFrame) -> pd.DataFrame:
    """Assign confidence levels to matches.

    Args:
        df: DataFrame with matched purchases

    Returns:
        DataFrame with match_confidence column added
    """
    if len(df) == 0:
        df["match_confidence"] = pd.Series(dtype=str)
        return df

    def calculate_confidence(row: pd.Series) -> str:
        if pd.isna(row.get("vendor_name_alternative")):
            return MatchConfidence.NO_MATCH.value

        fuzzy_score = row.get("fuzzy_match_score", 0.0)
        if pd.isna(fuzzy_score):
            fuzzy_score = 0.0

        if fuzzy_score > 0:
            if fuzzy_score > 0.85:
                return MatchConfidence.MEDIUM.value
            elif fuzzy_score >= 0.70:
                return MatchConfidence.LOW.value
            else:
                return MatchConfidence.NO_MATCH.value
        else:
            return MatchConfidence.HIGH.value

    df["match_confidence"] = df.apply(calculate_confidence, axis=1)

    confidence_counts = df["match_confidence"].value_counts()
    logger.info("Match confidence distribution:")
    for conf, count in confidence_counts.items():
        logger.info(f"  {conf}: {count}")

    return df


def calculate_price_delta(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate per-unit and total price differences.

    Args:
        df: DataFrame with matched purchases

    Returns:
        DataFrame with price delta columns added
    """
    if "unit_price" in df.columns:
        df["unit_price_current"] = df["unit_price"]
    elif "unit_price_current" not in df.columns:
        return df

    if "contract_price" in df.columns and "contract_price_alternative" not in df.columns:
        df["contract_price_alternative"] = df["contract_price"]

    if "contract_price_alternative" not in df.columns:
        return df

    has_both_prices = (
        df["unit_price_current"].notna() &
        df["contract_price_alternative"].notna()
    )

    df.loc[has_both_prices, "unit_price_delta"] = (
        df.loc[has_both_prices, "unit_price_current"] -
        df.loc[has_both_prices, "contract_price_alternative"]
    )

    df.loc[has_both_prices, "unit_price_delta_pct"] = (
        df.loc[has_both_prices, "unit_price_delta"] /
        df.loc[has_both_prices, "unit_price_current"] * 100
    )

    if "quantity" in df.columns:
        quantity_col = df["quantity"]
    elif "quantity_current" in df.columns:
        quantity_col = df["quantity_current"]
    else:
        return df

    df.loc[has_both_prices, "total_savings"] = (
        df.loc[has_both_prices, "unit_price_delta"] *
        quantity_col.loc[has_both_prices]
    )

    return df


def cross_reference_purchases(
    purchases: pd.DataFrame,
    catalogs: pd.DataFrame
) -> pd.DataFrame:
    """Cross-reference hospital purchases against vendor catalogs.

    Args:
        purchases: Hospital purchase DataFrame
        catalogs: Vendor catalog DataFrame

    Returns:
        DataFrame with matched alternatives and savings opportunities
    """
    logger.info(
        f"Cross-referencing {len(purchases)} purchases against "
        f"{len(catalogs)} catalog items"
    )

    matched = exact_match_on_equivalency(purchases, catalogs)

    if "vendor_name_alternative" in matched.columns:
        unmatched = matched[matched["vendor_name_alternative"].isna()].copy()
    else:
        unmatched = matched.copy()

    if len(unmatched) > 0 and len(catalogs) > 0:
        logger.info(f"Attempting fuzzy match on {len(unmatched)} unmatched items")

        required_cols = ["product_category", "product_subcategory"]
        if all(col in unmatched.columns for col in required_cols):
            unmatched_purchases = unmatched.copy()
        else:
            unmatched_purchases = purchases.iloc[unmatched.index].copy()

        fuzzy_matched = fuzzy_match_on_category(unmatched_purchases, catalogs)

        if not fuzzy_matched.empty:
            if "vendor_name_alternative" in matched.columns:
                exact_matched = matched[matched["vendor_name_alternative"].notna()]
            else:
                exact_matched = pd.DataFrame()

            matched = pd.concat([exact_matched, fuzzy_matched], ignore_index=True)

            remaining_unmatched = unmatched[
                ~unmatched.index.isin(fuzzy_matched.index)
            ]
            matched = pd.concat([matched, remaining_unmatched], ignore_index=True)

    matched = assign_match_confidence(matched)

    matched = calculate_price_delta(matched)

    logger.info(f"Cross-reference complete: {len(matched)} total records")

    return matched
