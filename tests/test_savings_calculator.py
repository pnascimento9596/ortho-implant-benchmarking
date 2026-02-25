"""Tests for savings_calculator module."""

import pandas as pd
import pytest

from src.savings_calculator import (
    calculate_annualized_projection,
    calculate_spend_summary,
    calculate_total_savings,
    identify_top_opportunities,
    rank_by_category,
    rank_by_facility,
    rank_by_surgeon,
    rank_by_vendor,
)


@pytest.fixture
def sample_matched_data():
    """Create sample matched purchase data with savings."""
    return pd.DataFrame({
        "purchase_date": pd.to_datetime([
            "2024-01-15", "2024-02-20", "2024-03-10",
            "2024-04-15", "2024-05-20", "2024-06-10"
        ]),
        "vendor_name": ["Stryker", "DePuy Synthes", "Medtronic", "Stryker", "DePuy Synthes", "Zimmer Biomet"],
        "vendor_name_current": ["Stryker", "DePuy Synthes", "Medtronic", "Stryker", "DePuy Synthes", "Zimmer Biomet"],
        "vendor_name_alternative": ["Alt Vendor A", "Alt Vendor A", "Alt Vendor B", "Alt Vendor A", "Alt Vendor B", "Alt Vendor C"],
        "product_category": ["Hip", "Knee", "Spine", "Hip", "Knee", "Trauma"],
        "product_description": ["Cementless Stem", "PS Knee Femoral", "Pedicle Screw", "Cementless Stem", "PS Knee Femoral", "Femoral Nail"],
        "unit_price": [7500.0, 5200.0, 5500.0, 7500.0, 5200.0, 2800.0],
        "unit_price_current": [7500.0, 5200.0, 5500.0, 7500.0, 5200.0, 2800.0],
        "contract_price_alternative": [5500.0, 3900.0, 4100.0, 5500.0, 3900.0, 2200.0],
        "quantity": [1, 1, 2, 1, 1, 1],
        "quantity_current": [1, 1, 2, 1, 1, 1],
        "total_cost": [7500.0, 5200.0, 11000.0, 7500.0, 5200.0, 2800.0],
        "total_cost_current": [7500.0, 5200.0, 11000.0, 7500.0, 5200.0, 2800.0],
        "match_confidence": ["HIGH", "HIGH", "HIGH", "HIGH", "MEDIUM", "LOW"],
        "facility_name": ["Memorial Regional", "St. Joseph's", "Valley Health", "Memorial Regional", "St. Joseph's", "Valley Health"],
        "surgeon_id": ["S001", "S002", "S003", "S001", "S002", "S004"]
    })


@pytest.fixture
def sample_data_with_no_matches():
    """Create sample data with no matches."""
    return pd.DataFrame({
        "purchase_date": pd.to_datetime(["2024-01-15", "2024-02-20"]),
        "vendor_name": ["Stryker", "DePuy Synthes"],
        "product_category": ["Hip", "Knee"],
        "unit_price": [7500.0, 5200.0],
        "quantity": [1, 1],
        "total_cost": [7500.0, 5200.0],
        "match_confidence": ["NO_MATCH", "NO_MATCH"]
    })


def test_calculate_annualized_projection_365_days():
    """Test annualization multiplier for full year of data."""
    df = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2024-01-01", "2024-12-31"])
    })

    multiplier = calculate_annualized_projection(df)

    assert multiplier == pytest.approx(1.0, rel=0.1)


def test_calculate_annualized_projection_180_days():
    """Test annualization multiplier for half year of data."""
    df = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2024-01-01", "2024-06-30"])
    })

    multiplier = calculate_annualized_projection(df)

    assert multiplier == pytest.approx(2.0, rel=0.1)


def test_calculate_annualized_projection_no_dates():
    """Test annualization with no valid dates."""
    df = pd.DataFrame({
        "purchase_date": [pd.NA, pd.NA]
    })

    multiplier = calculate_annualized_projection(df)

    assert multiplier == 1.0


def test_calculate_annualized_projection_missing_column():
    """Test annualization with missing date column."""
    df = pd.DataFrame({
        "other_column": [1, 2, 3]
    })

    multiplier = calculate_annualized_projection(df, "purchase_date")

    assert multiplier == 1.0


def test_calculate_total_savings(sample_matched_data):
    """Test total savings calculation."""
    result = calculate_total_savings(sample_matched_data)

    assert "per_unit_savings" in result.columns
    assert "per_case_savings" in result.columns
    assert "annualized_savings" in result.columns

    matched = result[result["match_confidence"] != "NO_MATCH"]
    assert matched["per_unit_savings"].notna().sum() > 0


def test_calculate_total_savings_no_matches(sample_data_with_no_matches):
    """Test savings calculation with no matches."""
    result = calculate_total_savings(sample_data_with_no_matches)

    assert len(result) == len(sample_data_with_no_matches)


def test_calculate_total_savings_zero_prices():
    """Test savings calculation with zero prices."""
    df = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2024-01-15"]),
        "unit_price_current": [0.0],
        "contract_price_alternative": [1000.0],
        "quantity": [1],
        "match_confidence": ["HIGH"]
    })

    result = calculate_total_savings(df)

    assert result.loc[0, "per_unit_savings"] == -1000.0


def test_calculate_spend_summary(sample_matched_data):
    """Test spend summary calculation."""
    summary = calculate_spend_summary(sample_matched_data)

    assert "total_current_spend" in summary
    assert "total_addressable_spend" in summary
    assert "total_identified_savings" in summary
    assert "annualized_savings" in summary
    assert "savings_percentage" in summary
    assert "num_purchases" in summary
    assert "num_matches" in summary

    assert summary["total_current_spend"] > 0
    assert summary["num_purchases"] == 6


def test_calculate_spend_summary_no_matches(sample_data_with_no_matches):
    """Test spend summary with no matches."""
    summary = calculate_spend_summary(sample_data_with_no_matches)

    assert summary["num_matches"] == 0
    assert summary["total_identified_savings"] == 0


def test_rank_by_category(sample_matched_data):
    """Test ranking savings by category."""
    sample_matched_data["per_case_savings"] = [2000.0, 1300.0, 2800.0, 2000.0, 1300.0, 600.0]

    result = rank_by_category(sample_matched_data)

    assert len(result) > 0
    assert "product_category" in result.columns
    assert "total_savings" in result.columns
    assert "annualized_savings" in result.columns
    assert "num_opportunities" in result.columns

    assert result["annualized_savings"].is_monotonic_decreasing


def test_rank_by_category_no_savings():
    """Test ranking by category with no savings."""
    df = pd.DataFrame({
        "product_category": ["Hip"],
        "match_confidence": ["NO_MATCH"],
        "purchase_date": pd.to_datetime(["2024-01-01"])
    })

    result = rank_by_category(df)

    assert len(result) == 0


def test_rank_by_vendor(sample_matched_data):
    """Test ranking savings by current vendor."""
    sample_matched_data["per_case_savings"] = [2000.0, 1300.0, 2800.0, 2000.0, 1300.0, 600.0]

    result = rank_by_vendor(sample_matched_data)

    assert len(result) > 0
    assert "current_vendor" in result.columns
    assert "total_savings" in result.columns
    assert "annualized_savings" in result.columns

    assert result["annualized_savings"].is_monotonic_decreasing


def test_rank_by_facility(sample_matched_data):
    """Test ranking savings by facility."""
    sample_matched_data["per_case_savings"] = [2000.0, 1300.0, 2800.0, 2000.0, 1300.0, 600.0]

    result = rank_by_facility(sample_matched_data)

    assert len(result) > 0
    assert "facility" in result.columns
    assert "total_savings" in result.columns
    assert "annualized_savings" in result.columns

    assert result["annualized_savings"].is_monotonic_decreasing


def test_rank_by_surgeon(sample_matched_data):
    """Test ranking savings by surgeon."""
    sample_matched_data["per_case_savings"] = [2000.0, 1300.0, 2800.0, 2000.0, 1300.0, 600.0]

    result = rank_by_surgeon(sample_matched_data)

    assert len(result) > 0
    assert "surgeon_id" in result.columns
    assert "total_savings" in result.columns
    assert "annualized_savings" in result.columns

    assert result["annualized_savings"].is_monotonic_decreasing


def test_identify_top_opportunities(sample_matched_data):
    """Test identifying top savings opportunities."""
    sample_matched_data["per_case_savings"] = [2000.0, 1300.0, 2800.0, 2000.0, 1300.0, 600.0]
    sample_matched_data["per_unit_savings"] = [2000.0, 1300.0, 1400.0, 2000.0, 1300.0, 600.0]
    sample_matched_data["annualized_savings"] = [
        sample_matched_data.loc[i, "per_case_savings"] * 2.0
        for i in sample_matched_data.index
    ]

    result = identify_top_opportunities(sample_matched_data, top_n=3)

    assert len(result) <= 3
    assert "product_description" in result.columns
    assert "current_vendor" in result.columns
    assert "alternative_vendor" in result.columns
    assert "annualized_savings" in result.columns

    assert result["annualized_savings"].is_monotonic_decreasing


def test_identify_top_opportunities_fewer_than_requested():
    """Test identifying opportunities when fewer than top_n exist."""
    df = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2024-01-15"]),
        "product_description": ["Product A"],
        "product_category": ["Hip"],
        "vendor_name": ["Vendor X"],
        "unit_price": [7500.0],
        "vendor_name_alternative": ["Alt Vendor"],
        "contract_price_alternative": [5500.0],
        "per_unit_savings": [2000.0],
        "per_case_savings": [2000.0],
        "annualized_savings": [4000.0],
        "quantity": [1],
        "match_confidence": ["HIGH"]
    })

    result = identify_top_opportunities(df, top_n=10)

    assert len(result) == 1


def test_identify_top_opportunities_no_savings():
    """Test identifying opportunities with no savings."""
    df = pd.DataFrame({
        "product_description": ["Product A"],
        "match_confidence": ["NO_MATCH"],
        "purchase_date": pd.to_datetime(["2024-01-01"])
    })

    result = identify_top_opportunities(df)

    assert len(result) == 0


def test_calculate_total_savings_handles_negative_quantities():
    """Test savings calculation with negative quantities."""
    df = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2024-01-15"]),
        "unit_price_current": [7500.0],
        "contract_price_alternative": [5500.0],
        "quantity": [-1],
        "match_confidence": ["HIGH"]
    })

    result = calculate_total_savings(df)

    assert result.loc[0, "per_case_savings"] == -2000.0


def test_rank_by_category_multiple_subcategories():
    """Test category ranking with multiple subcategories."""
    df = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2024-01-15", "2024-02-20", "2024-03-10"]),
        "product_category": ["Hip", "Hip", "Knee"],
        "product_subcategory": ["Primary Cementless", "Revision", "Primary PS"],
        "per_case_savings": [2000.0, 3000.0, 1500.0],
        "match_confidence": ["HIGH", "HIGH", "MEDIUM"]
    })

    result = rank_by_category(df)

    hip_savings = result[result["product_category"] == "Hip"]["total_savings"].iloc[0]
    assert hip_savings == 5000.0
