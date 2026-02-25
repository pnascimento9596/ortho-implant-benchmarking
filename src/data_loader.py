"""Load and validate orthopedic implant purchase and catalog data."""

import logging
from pathlib import Path
from typing import Dict, List

import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


HOSPITAL_PURCHASES_SCHEMA = {
    "purchase_date": "datetime64[ns]",
    "facility_name": "object",
    "department": "object",
    "vendor_name": "object",
    "product_category": "object",
    "product_subcategory": "object",
    "product_description": "object",
    "catalog_number": "object",
    "unit_price": "float64",
    "quantity": "int64",
    "total_cost": "float64",
    "surgeon_id": "object",
    "surgeon_name": "object",
    "case_type": "object",
    "clinical_equivalency_group": "object",
}

VENDOR_CATALOG_SCHEMA = {
    "vendor_name": "object",
    "product_category": "object",
    "product_subcategory": "object",
    "product_description": "object",
    "catalog_number": "object",
    "list_price": "float64",
    "contract_price": "float64",
    "clinical_equivalency_group": "object",
    "fda_class": "object",
    "material": "object",
}


def standardize_vendor_names(df: pd.DataFrame, column: str = "vendor_name") -> pd.DataFrame:
    """Standardize inconsistent vendor naming.

    Args:
        df: DataFrame containing vendor names
        column: Name of the column containing vendor names

    Returns:
        DataFrame with standardized vendor names
    """
    vendor_mapping = {
        "depuy": "DePuy Synthes",
        "depuy synthes": "DePuy Synthes",
        "depuysynthes": "DePuy Synthes",
        "j&j": "DePuy Synthes",
        "johnson & johnson": "DePuy Synthes",
        "zimmer biomet": "Zimmer Biomet",
        "zimmer": "Zimmer Biomet",
        "biomet": "Zimmer Biomet",
        "smith & nephew": "Smith+Nephew",
        "smith+nephew": "Smith+Nephew",
        "smith and nephew": "Smith+Nephew",
        "stryker": "Stryker",
        "medtronic": "Medtronic",
    }

    df[column] = df[column].str.strip().str.lower()
    df[column] = df[column].replace(vendor_mapping)
    df[column] = df[column].str.title()

    return df


def validate_schema(
    df: pd.DataFrame,
    expected_schema: Dict[str, str],
    data_type: str
) -> List[str]:
    """Validate DataFrame against expected schema.

    Args:
        df: DataFrame to validate
        expected_schema: Dictionary mapping column names to expected types
        data_type: Type of data being validated (for logging)

    Returns:
        List of validation warnings
    """
    warnings = []

    missing_columns = set(expected_schema.keys()) - set(df.columns)
    if missing_columns:
        warnings.append(
            f"{data_type}: Missing columns: {', '.join(missing_columns)}"
        )

    extra_columns = set(df.columns) - set(expected_schema.keys())
    if extra_columns:
        warnings.append(
            f"{data_type}: Extra columns found: {', '.join(extra_columns)}"
        )

    return warnings


def load_hospital_purchases(file_path: Path) -> pd.DataFrame:
    """Load and validate hospital purchase data.

    Args:
        file_path: Path to hospital purchases CSV

    Returns:
        Cleaned and validated DataFrame

    Raises:
        FileNotFoundError: If file does not exist
        ValueError: If critical validation errors occur
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Hospital purchases file not found: {file_path}")

    logger.info(f"Loading hospital purchases from {file_path}")
    df = pd.read_csv(file_path)

    initial_rows = len(df)
    logger.info(f"Loaded {initial_rows} purchase records")

    warnings = validate_schema(df, HOSPITAL_PURCHASES_SCHEMA, "Hospital Purchases")
    for warning in warnings:
        logger.warning(warning)

    df["purchase_date"] = pd.to_datetime(df["purchase_date"], errors="coerce")
    invalid_dates = df["purchase_date"].isna().sum()
    if invalid_dates > 0:
        logger.warning(f"Found {invalid_dates} invalid purchase dates")
        df = df.dropna(subset=["purchase_date"])

    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["total_cost"] = pd.to_numeric(df["total_cost"], errors="coerce")

    negative_prices = (df["unit_price"] < 0).sum()
    if negative_prices > 0:
        logger.warning(f"Found {negative_prices} negative unit prices, setting to NaN")
        df.loc[df["unit_price"] < 0, "unit_price"] = pd.NA

    zero_prices = (df["unit_price"] == 0).sum()
    if zero_prices > 0:
        logger.warning(f"Found {zero_prices} zero-price items")

    negative_quantities = (df["quantity"] < 0).sum()
    if negative_quantities > 0:
        logger.warning(
            f"Found {negative_quantities} negative quantities, setting to NaN"
        )
        df.loc[df["quantity"] < 0, "quantity"] = pd.NA

    df = standardize_vendor_names(df, "vendor_name")

    duplicates = df.duplicated().sum()
    if duplicates > 0:
        logger.warning(f"Found {duplicates} duplicate rows, keeping first occurrence")
        df = df.drop_duplicates()

    critical_columns = [
        "purchase_date",
        "vendor_name",
        "product_description",
        "unit_price",
        "quantity",
    ]
    missing_critical = df[critical_columns].isna().any(axis=1).sum()
    if missing_critical > 0:
        logger.warning(
            f"Dropping {missing_critical} rows with missing critical data"
        )
        df = df.dropna(subset=critical_columns)

    final_rows = len(df)
    logger.info(
        f"Cleaned data: {final_rows} rows ({initial_rows - final_rows} removed)"
    )

    return df


def load_vendor_catalog(file_path: Path) -> pd.DataFrame:
    """Load and validate vendor catalog data.

    Args:
        file_path: Path to vendor catalog CSV

    Returns:
        Cleaned and validated DataFrame

    Raises:
        FileNotFoundError: If file does not exist
        ValueError: If critical validation errors occur
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Vendor catalog file not found: {file_path}")

    logger.info(f"Loading vendor catalog from {file_path}")
    df = pd.read_csv(file_path)

    initial_rows = len(df)
    logger.info(f"Loaded {initial_rows} catalog items")

    warnings = validate_schema(df, VENDOR_CATALOG_SCHEMA, "Vendor Catalog")
    for warning in warnings:
        logger.warning(warning)

    df["list_price"] = pd.to_numeric(df["list_price"], errors="coerce")
    df["contract_price"] = pd.to_numeric(df["contract_price"], errors="coerce")

    negative_prices = ((df["list_price"] < 0) | (df["contract_price"] < 0)).sum()
    if negative_prices > 0:
        logger.warning(f"Found {negative_prices} negative prices, setting to NaN")
        df.loc[df["list_price"] < 0, "list_price"] = pd.NA
        df.loc[df["contract_price"] < 0, "contract_price"] = pd.NA

    df = standardize_vendor_names(df, "vendor_name")

    duplicates = df.duplicated(
        subset=["vendor_name", "catalog_number"]
    ).sum()
    if duplicates > 0:
        logger.warning(
            f"Found {duplicates} duplicate catalog items, keeping first occurrence"
        )
        df = df.drop_duplicates(subset=["vendor_name", "catalog_number"])

    critical_columns = [
        "vendor_name",
        "product_description",
        "contract_price",
        "clinical_equivalency_group",
    ]
    missing_critical = df[critical_columns].isna().any(axis=1).sum()
    if missing_critical > 0:
        logger.warning(
            f"Dropping {missing_critical} rows with missing critical data"
        )
        df = df.dropna(subset=critical_columns)

    final_rows = len(df)
    logger.info(
        f"Cleaned data: {final_rows} rows ({initial_rows - final_rows} removed)"
    )

    return df


def load_all_vendor_catalogs(catalog_dir: Path) -> pd.DataFrame:
    """Load and combine all vendor catalogs from a directory.

    Args:
        catalog_dir: Path to directory containing vendor catalog CSVs

    Returns:
        Combined DataFrame of all vendor catalogs

    Raises:
        ValueError: If no vendor catalogs found
    """
    catalog_files = list(catalog_dir.glob("vendor_catalog_*.csv"))

    if not catalog_files:
        raise ValueError(f"No vendor catalogs found in {catalog_dir}")

    logger.info(f"Found {len(catalog_files)} vendor catalogs")

    catalogs = []
    for catalog_file in catalog_files:
        df = load_vendor_catalog(catalog_file)
        catalogs.append(df)

    combined = pd.concat(catalogs, ignore_index=True)
    logger.info(f"Combined {len(combined)} total catalog items")

    return combined
