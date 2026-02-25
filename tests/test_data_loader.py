"""Tests for data_loader module."""

import tempfile
from pathlib import Path

import pandas as pd
import pytest

from src.data_loader import (
    load_all_vendor_catalogs,
    load_hospital_purchases,
    load_vendor_catalog,
    standardize_vendor_names,
    validate_schema,
)


@pytest.fixture
def temp_dir():
    """Create temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def sample_hospital_purchases_csv(temp_dir):
    """Create sample hospital purchases CSV."""
    csv_path = temp_dir / "hospital_purchases.csv"
    data = """purchase_date,facility_name,department,vendor_name,product_category,product_subcategory,product_description,catalog_number,unit_price,quantity,total_cost,surgeon_id,surgeon_name,case_type,clinical_equivalency_group
2024-01-15,Memorial Regional,Orthopedic Surgery,Stryker,Hip,Primary Cementless,Cementless Femoral Stem,STR-1234,7500.00,1,7500.00,S001,Dr. Martinez,Primary THA,PRIMARY_HIP_CEMENTLESS_STEM
2024-02-20,St. Joseph's,Orthopedic Surgery,DePuy Synthes,Knee,Primary PS,PS Knee Femoral Component,DPS-5678,5200.00,1,5200.00,S002,Dr. Chen,Primary TKA,PS_KNEE_FEMORAL
2024-03-10,Valley Health,Orthopedic Surgery,Medtronic,Spine,Pedicle Screw System,Pedicle Screw System,MDT-9012,5500.00,2,11000.00,S003,Dr. Patel,Lumbar Fusion,PEDICLE_SCREW_THORACOLUMBAR
"""
    csv_path.write_text(data)
    return csv_path


@pytest.fixture
def sample_vendor_catalog_csv(temp_dir):
    """Create sample vendor catalog CSV."""
    csv_path = temp_dir / "vendor_catalog_a.csv"
    data = """vendor_name,product_category,product_subcategory,product_description,catalog_number,list_price,contract_price,clinical_equivalency_group,fda_class,material
Alternative Vendor A,Hip,Primary Cementless,Cementless Femoral Stem,ALT-1234,7000.00,5500.00,PRIMARY_HIP_CEMENTLESS_STEM,Class III,Titanium Alloy
Alternative Vendor A,Knee,Primary PS,PS Knee Femoral Component,ALT-5678,5000.00,3900.00,PS_KNEE_FEMORAL,Class III,Cobalt Chrome
Alternative Vendor A,Spine,Pedicle Screw System,Pedicle Screw System,ALT-9012,5200.00,4100.00,PEDICLE_SCREW_THORACOLUMBAR,Class II,Titanium
"""
    csv_path.write_text(data)
    return csv_path


@pytest.fixture
def malformed_csv(temp_dir):
    """Create malformed CSV with missing columns and bad data."""
    csv_path = temp_dir / "malformed.csv"
    data = """purchase_date,vendor_name,product_description,unit_price,quantity
2024-01-15,Stryker,Product A,-100.00,5
invalid_date,DePuy,Product B,5000.00,-2
2024-03-10,Zimmer,Product C,0.00,1
"""
    csv_path.write_text(data)
    return csv_path


def test_standardize_vendor_names():
    """Test vendor name standardization."""
    df = pd.DataFrame({
        "vendor_name": ["depuy", "DEPUY SYNTHES", "j&j", "zimmer", "STRYKER"]
    })

    result = standardize_vendor_names(df, "vendor_name")

    assert "Depuy Synthes" in result["vendor_name"].values
    assert "Zimmer Biomet" in result["vendor_name"].values
    assert "Stryker" in result["vendor_name"].values


def test_validate_schema():
    """Test schema validation."""
    df = pd.DataFrame({
        "col1": [1, 2, 3],
        "col2": ["a", "b", "c"],
        "extra_col": [10, 20, 30]
    })

    expected_schema = {
        "col1": "int64",
        "col2": "object",
        "col3": "float64"
    }

    warnings = validate_schema(df, expected_schema, "Test Data")

    assert len(warnings) == 2
    assert any("Missing columns" in w for w in warnings)
    assert any("Extra columns" in w for w in warnings)


def test_load_hospital_purchases_success(sample_hospital_purchases_csv):
    """Test successful loading of hospital purchases."""
    df = load_hospital_purchases(sample_hospital_purchases_csv)

    assert len(df) == 3
    assert "purchase_date" in df.columns
    assert "vendor_name" in df.columns
    assert df["purchase_date"].dtype == "datetime64[ns]"
    assert df["unit_price"].dtype == "float64"
    assert df["quantity"].dtype in ["int64", "float64"]


def test_load_hospital_purchases_file_not_found():
    """Test loading with non-existent file."""
    with pytest.raises(FileNotFoundError):
        load_hospital_purchases(Path("/nonexistent/file.csv"))


def test_load_hospital_purchases_handles_negative_prices(temp_dir):
    """Test handling of negative prices."""
    csv_path = temp_dir / "negative_prices.csv"
    data = """purchase_date,facility_name,department,vendor_name,product_category,product_subcategory,product_description,catalog_number,unit_price,quantity,total_cost,surgeon_id,surgeon_name,case_type,clinical_equivalency_group
2024-01-15,Memorial Regional,Orthopedic Surgery,Stryker,Hip,Primary Cementless,Stem,STR-1234,-7500.00,1,-7500.00,S001,Dr. Martinez,Primary THA,PRIMARY_HIP_CEMENTLESS_STEM
2024-02-20,St. Joseph's,Orthopedic Surgery,DePuy,Knee,Primary PS,Femoral,DPS-5678,5200.00,1,5200.00,S002,Dr. Chen,Primary TKA,PS_KNEE_FEMORAL
"""
    csv_path.write_text(data)

    df = load_hospital_purchases(csv_path)

    assert len(df) > 0
    negative_prices = df["unit_price"] < 0
    assert negative_prices.sum() == 0


def test_load_hospital_purchases_handles_zero_prices(temp_dir):
    """Test handling of zero prices."""
    csv_path = temp_dir / "zero_prices.csv"
    data = """purchase_date,facility_name,department,vendor_name,product_category,product_subcategory,product_description,catalog_number,unit_price,quantity,total_cost,surgeon_id,surgeon_name,case_type,clinical_equivalency_group
2024-01-15,Memorial Regional,Orthopedic Surgery,Stryker,Hip,Primary Cementless,Stem,STR-1234,0.00,1,0.00,S001,Dr. Martinez,Primary THA,PRIMARY_HIP_CEMENTLESS_STEM
2024-02-20,St. Joseph's,Orthopedic Surgery,DePuy,Knee,Primary PS,Femoral,DPS-5678,5200.00,1,5200.00,S002,Dr. Chen,Primary TKA,PS_KNEE_FEMORAL
"""
    csv_path.write_text(data)

    df = load_hospital_purchases(csv_path)

    assert len(df) == 2
    assert (df["unit_price"] == 0).sum() == 1


def test_load_hospital_purchases_removes_duplicates(temp_dir):
    """Test duplicate row removal."""
    csv_path = temp_dir / "duplicates.csv"
    data = """purchase_date,facility_name,department,vendor_name,product_category,product_subcategory,product_description,catalog_number,unit_price,quantity,total_cost,surgeon_id,surgeon_name,case_type,clinical_equivalency_group
2024-01-15,Memorial Regional,Orthopedic Surgery,Stryker,Hip,Primary Cementless,Stem,STR-1234,7500.00,1,7500.00,S001,Dr. Martinez,Primary THA,PRIMARY_HIP_CEMENTLESS_STEM
2024-01-15,Memorial Regional,Orthopedic Surgery,Stryker,Hip,Primary Cementless,Stem,STR-1234,7500.00,1,7500.00,S001,Dr. Martinez,Primary THA,PRIMARY_HIP_CEMENTLESS_STEM
2024-02-20,St. Joseph's,Orthopedic Surgery,DePuy,Knee,Primary PS,Femoral,DPS-5678,5200.00,1,5200.00,S002,Dr. Chen,Primary TKA,PS_KNEE_FEMORAL
"""
    csv_path.write_text(data)

    df = load_hospital_purchases(csv_path)

    assert len(df) == 2


def test_load_vendor_catalog_success(sample_vendor_catalog_csv):
    """Test successful loading of vendor catalog."""
    df = load_vendor_catalog(sample_vendor_catalog_csv)

    assert len(df) == 3
    assert "vendor_name" in df.columns
    assert "contract_price" in df.columns
    assert df["list_price"].dtype == "float64"
    assert df["contract_price"].dtype == "float64"


def test_load_vendor_catalog_file_not_found():
    """Test loading catalog with non-existent file."""
    with pytest.raises(FileNotFoundError):
        load_vendor_catalog(Path("/nonexistent/catalog.csv"))


def test_load_vendor_catalog_handles_negative_prices(temp_dir):
    """Test handling of negative prices in catalogs."""
    csv_path = temp_dir / "negative_catalog.csv"
    data = """vendor_name,product_category,product_subcategory,product_description,catalog_number,list_price,contract_price,clinical_equivalency_group,fda_class,material
Alternative Vendor A,Hip,Primary Cementless,Stem,ALT-1234,-7000.00,5500.00,PRIMARY_HIP_CEMENTLESS_STEM,Class III,Titanium
Alternative Vendor A,Knee,Primary PS,Femoral,ALT-5678,5000.00,3900.00,PS_KNEE_FEMORAL,Class III,Cobalt Chrome
"""
    csv_path.write_text(data)

    df = load_vendor_catalog(csv_path)

    negative_prices = (df["list_price"] < 0) | (df["contract_price"] < 0)
    assert negative_prices.sum() == 0


def test_load_vendor_catalog_removes_duplicates(temp_dir):
    """Test duplicate catalog item removal."""
    csv_path = temp_dir / "duplicate_catalog.csv"
    data = """vendor_name,product_category,product_subcategory,product_description,catalog_number,list_price,contract_price,clinical_equivalency_group,fda_class,material
Alternative Vendor A,Hip,Primary Cementless,Stem,ALT-1234,7000.00,5500.00,PRIMARY_HIP_CEMENTLESS_STEM,Class III,Titanium
Alternative Vendor A,Hip,Primary Cementless,Stem,ALT-1234,7000.00,5500.00,PRIMARY_HIP_CEMENTLESS_STEM,Class III,Titanium
Alternative Vendor A,Knee,Primary PS,Femoral,ALT-5678,5000.00,3900.00,PS_KNEE_FEMORAL,Class III,Cobalt Chrome
"""
    csv_path.write_text(data)

    df = load_vendor_catalog(csv_path)

    assert len(df) == 2


def test_load_all_vendor_catalogs(temp_dir):
    """Test loading multiple vendor catalogs."""
    catalog1 = temp_dir / "vendor_catalog_a.csv"
    catalog2 = temp_dir / "vendor_catalog_b.csv"

    data1 = """vendor_name,product_category,product_subcategory,product_description,catalog_number,list_price,contract_price,clinical_equivalency_group,fda_class,material
Vendor A,Hip,Primary Cementless,Stem,A-1234,7000.00,5500.00,PRIMARY_HIP_CEMENTLESS_STEM,Class III,Titanium
"""
    data2 = """vendor_name,product_category,product_subcategory,product_description,catalog_number,list_price,contract_price,clinical_equivalency_group,fda_class,material
Vendor B,Knee,Primary PS,Femoral,B-5678,5000.00,3900.00,PS_KNEE_FEMORAL,Class III,Cobalt Chrome
"""

    catalog1.write_text(data1)
    catalog2.write_text(data2)

    df = load_all_vendor_catalogs(temp_dir)

    assert len(df) == 2
    assert "Vendor A" in df["vendor_name"].values or "vendor a" in df["vendor_name"].str.lower().values
    assert "Vendor B" in df["vendor_name"].values or "vendor b" in df["vendor_name"].str.lower().values


def test_load_all_vendor_catalogs_no_files_found(temp_dir):
    """Test error when no vendor catalogs found."""
    with pytest.raises(ValueError, match="No vendor catalogs found"):
        load_all_vendor_catalogs(temp_dir)


def test_load_hospital_purchases_drops_missing_critical_data(temp_dir):
    """Test that rows with missing critical data are dropped."""
    csv_path = temp_dir / "missing_data.csv"
    data = """purchase_date,facility_name,department,vendor_name,product_category,product_subcategory,product_description,catalog_number,unit_price,quantity,total_cost,surgeon_id,surgeon_name,case_type,clinical_equivalency_group
2024-01-15,Memorial Regional,Orthopedic Surgery,Stryker,Hip,Primary Cementless,Stem,STR-1234,,1,7500.00,S001,Dr. Martinez,Primary THA,PRIMARY_HIP_CEMENTLESS_STEM
2024-02-20,St. Joseph's,Orthopedic Surgery,DePuy,Knee,Primary PS,Femoral,DPS-5678,5200.00,1,5200.00,S002,Dr. Chen,Primary TKA,PS_KNEE_FEMORAL
"""
    csv_path.write_text(data)

    df = load_hospital_purchases(csv_path)

    assert len(df) == 1


def test_load_vendor_catalog_drops_missing_critical_data(temp_dir):
    """Test that catalog items with missing critical data are dropped."""
    csv_path = temp_dir / "missing_catalog.csv"
    data = """vendor_name,product_category,product_subcategory,product_description,catalog_number,list_price,contract_price,clinical_equivalency_group,fda_class,material
Alternative Vendor A,Hip,Primary Cementless,Stem,ALT-1234,7000.00,,PRIMARY_HIP_CEMENTLESS_STEM,Class III,Titanium
Alternative Vendor A,Knee,Primary PS,Femoral,ALT-5678,5000.00,3900.00,PS_KNEE_FEMORAL,Class III,Cobalt Chrome
"""
    csv_path.write_text(data)

    df = load_vendor_catalog(csv_path)

    assert len(df) == 1
