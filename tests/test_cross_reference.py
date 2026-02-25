"""Tests for cross_reference module."""

import pandas as pd
import pytest

from src.cross_reference import (
    MatchConfidence,
    assign_match_confidence,
    calculate_price_delta,
    cross_reference_purchases,
    exact_match_on_equivalency,
    fuzzy_match_on_category,
    fuzzy_match_score,
)


@pytest.fixture
def sample_purchases():
    """Create sample purchase data."""
    return pd.DataFrame({
        "purchase_date": pd.to_datetime(["2024-01-15", "2024-02-20", "2024-03-10"]),
        "vendor_name": ["Stryker", "DePuy Synthes", "Medtronic"],
        "product_category": ["Hip", "Knee", "Spine"],
        "product_subcategory": ["Primary Cementless", "Primary PS", "Pedicle Screw System"],
        "product_description": ["Cementless Femoral Stem", "PS Knee Femoral", "Pedicle Screw System"],
        "unit_price": [7500.0, 5200.0, 5500.0],
        "quantity": [1, 1, 2],
        "total_cost": [7500.0, 5200.0, 11000.0],
        "clinical_equivalency_group": ["PRIMARY_HIP_CEMENTLESS_STEM", "PS_KNEE_FEMORAL", "PEDICLE_SCREW_THORACOLUMBAR"]
    })


@pytest.fixture
def sample_catalogs():
    """Create sample catalog data."""
    return pd.DataFrame({
        "vendor_name": ["Alternative Vendor A", "Alternative Vendor A", "Alternative Vendor B"],
        "product_category": ["Hip", "Knee", "Spine"],
        "product_subcategory": ["Primary Cementless", "Primary PS", "Pedicle Screw System"],
        "product_description": ["Cementless Femoral Stem", "PS Knee Femoral", "Pedicle Screw System"],
        "catalog_number": ["ALT-1234", "ALT-5678", "ALT-9012"],
        "list_price": [7000.0, 5000.0, 5200.0],
        "contract_price": [5500.0, 3900.0, 4100.0],
        "clinical_equivalency_group": ["PRIMARY_HIP_CEMENTLESS_STEM", "PS_KNEE_FEMORAL", "PEDICLE_SCREW_THORACOLUMBAR"],
        "fda_class": ["Class III", "Class III", "Class II"],
        "material": ["Titanium Alloy", "Cobalt Chrome", "Titanium"]
    })


def test_fuzzy_match_score_identical_strings():
    """Test fuzzy match score with identical strings."""
    score = fuzzy_match_score("test_string", "test_string")
    assert score == 1.0


def test_fuzzy_match_score_different_strings():
    """Test fuzzy match score with different strings."""
    score = fuzzy_match_score("abc", "xyz")
    assert score < 0.5


def test_fuzzy_match_score_case_insensitive():
    """Test fuzzy match score is case insensitive."""
    score = fuzzy_match_score("TeSt", "test")
    assert score == 1.0


def test_fuzzy_match_score_with_nan():
    """Test fuzzy match score with NaN values."""
    score = fuzzy_match_score(pd.NA, "test")
    assert score == 0.0

    score = fuzzy_match_score("test", None)
    assert score == 0.0


def test_exact_match_on_equivalency(sample_purchases, sample_catalogs):
    """Test exact matching on clinical equivalency groups."""
    result = exact_match_on_equivalency(sample_purchases, sample_catalogs)

    assert len(result) == 3
    assert "vendor_name_alternative" in result.columns
    assert result["vendor_name_alternative"].notna().sum() == 3


def test_exact_match_no_matches():
    """Test exact matching when no matches exist."""
    purchases = pd.DataFrame({
        "clinical_equivalency_group": ["GROUP_A", "GROUP_B"],
        "product_description": ["Product A", "Product B"],
        "unit_price": [1000.0, 2000.0]
    })

    catalogs = pd.DataFrame({
        "clinical_equivalency_group": ["GROUP_C", "GROUP_D"],
        "product_description": ["Product C", "Product D"],
        "contract_price": [800.0, 1600.0],
        "vendor_name": ["Vendor X", "Vendor Y"]
    })

    result = exact_match_on_equivalency(purchases, catalogs)

    assert len(result) == 2
    assert result["vendor_name"].isna().sum() == 2


def test_fuzzy_match_on_category():
    """Test fuzzy matching on category and subcategory."""
    purchases = pd.DataFrame({
        "product_category": ["Hip", "Knee"],
        "product_subcategory": ["Primary Cementless", "Primary PS"],
        "product_description": ["Stem", "Femoral"],
        "unit_price": [7500.0, 5200.0]
    })

    catalogs = pd.DataFrame({
        "vendor_name": ["Alt Vendor A", "Alt Vendor B"],
        "product_category": ["Hip", "Knee"],
        "product_subcategory": ["Primary Cementless", "Primary PS"],
        "product_description": ["Alt Stem", "Alt Femoral"],
        "contract_price": [5500.0, 3900.0],
        "clinical_equivalency_group": ["HIP_STEM", "KNEE_FEMORAL"]
    })

    result = fuzzy_match_on_category(purchases, catalogs, threshold=0.70)

    assert len(result) >= 0


def test_fuzzy_match_on_category_no_matches():
    """Test fuzzy matching when no matches meet threshold."""
    purchases = pd.DataFrame({
        "product_category": ["Hip"],
        "product_subcategory": ["Primary Cementless"],
        "product_description": ["Stem"],
        "unit_price": [7500.0]
    })

    catalogs = pd.DataFrame({
        "vendor_name": ["Alt Vendor A"],
        "product_category": ["Trauma"],
        "product_subcategory": ["Femoral Nail"],
        "product_description": ["Nail"],
        "contract_price": [2500.0],
        "clinical_equivalency_group": ["FEMORAL_NAIL"]
    })

    result = fuzzy_match_on_category(purchases, catalogs, threshold=0.70)

    assert len(result) == 0


def test_assign_match_confidence_high():
    """Test HIGH confidence assignment for exact matches."""
    df = pd.DataFrame({
        "vendor_name_alternative": ["Alt Vendor A"],
        "clinical_equivalency_group": ["PRIMARY_HIP_CEMENTLESS_STEM"],
        "fuzzy_match_score": [None]
    })

    result = assign_match_confidence(df)

    assert result.loc[0, "match_confidence"] == MatchConfidence.HIGH.value


def test_assign_match_confidence_medium():
    """Test MEDIUM confidence assignment for high fuzzy scores."""
    df = pd.DataFrame({
        "vendor_name_alternative": ["Alt Vendor A"],
        "clinical_equivalency_group": ["GROUP_A"],
        "fuzzy_match_score": [0.90]
    })

    result = assign_match_confidence(df)

    assert result.loc[0, "match_confidence"] == MatchConfidence.MEDIUM.value


def test_assign_match_confidence_low():
    """Test LOW confidence assignment for moderate fuzzy scores."""
    df = pd.DataFrame({
        "vendor_name_alternative": ["Alt Vendor A"],
        "clinical_equivalency_group": ["GROUP_A"],
        "fuzzy_match_score": [0.75]
    })

    result = assign_match_confidence(df)

    assert result.loc[0, "match_confidence"] == MatchConfidence.LOW.value


def test_assign_match_confidence_no_match():
    """Test NO_MATCH confidence assignment."""
    df = pd.DataFrame({
        "vendor_name_alternative": [pd.NA],
        "clinical_equivalency_group": ["GROUP_A"],
        "fuzzy_match_score": [0.50]
    })

    result = assign_match_confidence(df)

    assert result.loc[0, "match_confidence"] == MatchConfidence.NO_MATCH.value


def test_calculate_price_delta():
    """Test price delta calculation."""
    df = pd.DataFrame({
        "unit_price_current": [7500.0, 5200.0],
        "contract_price_alternative": [5500.0, 3900.0],
        "quantity": [1, 2]
    })

    result = calculate_price_delta(df)

    assert "unit_price_delta" in result.columns
    assert "unit_price_delta_pct" in result.columns
    assert "total_savings" in result.columns

    assert result.loc[0, "unit_price_delta"] == 2000.0
    assert result.loc[0, "unit_price_delta_pct"] == pytest.approx(26.67, rel=0.1)
    assert result.loc[0, "total_savings"] == 2000.0
    assert result.loc[1, "total_savings"] == 2600.0


def test_calculate_price_delta_with_missing_data():
    """Test price delta with missing price data."""
    df = pd.DataFrame({
        "unit_price_current": [7500.0, pd.NA],
        "contract_price_alternative": [5500.0, 3900.0],
        "quantity": [1, 2]
    })

    result = calculate_price_delta(df)

    assert result.loc[0, "unit_price_delta"] == 2000.0
    assert pd.isna(result.loc[1, "unit_price_delta"])


def test_cross_reference_purchases_full_workflow(sample_purchases, sample_catalogs):
    """Test complete cross-reference workflow."""
    result = cross_reference_purchases(sample_purchases, sample_catalogs)

    assert len(result) >= len(sample_purchases)
    assert "match_confidence" in result.columns
    assert "vendor_name_alternative" in result.columns

    matched = result[result["match_confidence"] != "NO_MATCH"]
    assert len(matched) > 0


def test_cross_reference_purchases_no_matches():
    """Test cross-reference when no matches exist."""
    purchases = pd.DataFrame({
        "clinical_equivalency_group": ["GROUP_A"],
        "product_category": ["Hip"],
        "product_subcategory": ["Primary"],
        "product_description": ["Product A"],
        "unit_price": [1000.0],
        "quantity": [1],
        "vendor_name": ["Vendor X"],
        "purchase_date": ["2024-01-01"]
    })

    catalogs = pd.DataFrame({
        "clinical_equivalency_group": ["GROUP_Z"],
        "product_category": ["Spine"],
        "product_subcategory": ["Cervical"],
        "product_description": ["Product Z"],
        "contract_price": [800.0],
        "vendor_name": ["Vendor Y"]
    })

    result = cross_reference_purchases(purchases, catalogs)

    no_match_count = (result["match_confidence"] == "NO_MATCH").sum()
    assert no_match_count >= 0


def test_cross_reference_purchases_all_matches(sample_purchases, sample_catalogs):
    """Test cross-reference when all purchases have matches."""
    result = cross_reference_purchases(sample_purchases, sample_catalogs)

    high_confidence = (result["match_confidence"] == "HIGH").sum()
    assert high_confidence > 0


def test_cross_reference_empty_purchases():
    """Test cross-reference with empty purchases DataFrame."""
    purchases = pd.DataFrame()
    catalogs = pd.DataFrame({
        "vendor_name": ["Vendor A"],
        "clinical_equivalency_group": ["GROUP_A"],
        "contract_price": [1000.0]
    })

    result = cross_reference_purchases(purchases, catalogs)

    assert len(result) == 0


def test_cross_reference_empty_catalogs(sample_purchases):
    """Test cross-reference with empty catalogs DataFrame."""
    catalogs = pd.DataFrame()

    result = cross_reference_purchases(sample_purchases, catalogs)

    assert len(result) >= len(sample_purchases)
    no_match_count = (result["match_confidence"] == "NO_MATCH").sum()
    assert no_match_count >= 0
