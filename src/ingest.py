"""
ingest.py
---------
Load and validate supply chain input data.
Strict about column names up front so errors are caught early,
not halfway through a model run.
"""

import pandas as pd
import sys
from pathlib import Path

REQUIRED_COLS = {
    "sku_id",
    "on_hand_qty",
    "safety_stock_qty",
    "avg_lead_time_days",
    "demand_last_30d",
}

OPTIONAL_COLS = {
    "category",
    "region",
    "supplier_id",
    "reorder_point",
    "demand_last_60d",
    "demand_last_90d",
    "lead_time_last_month",
}


def load(path: str) -> pd.DataFrame:
    """
    Load a CSV or Excel file and return a validated DataFrame.
    Raises ValueError with a clear message if required columns are missing.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {path}")

    if path.suffix.lower() in (".xls", ".xlsx"):
        df = pd.read_excel(path)
    elif path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        raise ValueError(f"Unsupported file type: {path.suffix}. Use .csv or .xlsx")

    # Normalise column names — strip whitespace, lowercase
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    missing = REQUIRED_COLS - set(df.columns)
    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}\n"
            f"Found: {sorted(df.columns.tolist())}"
        )

    # Basic type coercion
    numeric_cols = [
        "on_hand_qty", "safety_stock_qty",
        "avg_lead_time_days", "demand_last_30d",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    n_bad = df[numeric_cols].isna().any(axis=1).sum()
    if n_bad > 0:
        print(f"⚠️  {n_bad} rows had non-numeric values in key columns — dropping them.")
        df = df.dropna(subset=numeric_cols).reset_index(drop=True)

    print(f"✅ Loaded {len(df)} SKUs from {path.name}")
    return df


def describe(df: pd.DataFrame) -> None:
    """Quick sanity check printout."""
    print(f"\nDataset shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"\nNumerics summary:")
    print(df[list(REQUIRED_COLS - {'sku_id'})].describe().round(2))


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/sample_inventory.csv"
    df = load(path)
    describe(df)
