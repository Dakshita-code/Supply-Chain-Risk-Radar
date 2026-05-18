"""
features.py
-----------
Engineer features for the risk classifier.

The two strongest predictors I found during model selection:
  - rolling_demand_cv: how volatile demand has been (high CV = unpredictable)
  - lead_time_delta: how much lead time has grown vs. baseline

Everything else is derived from what's available in a typical ERP export.
"""

import pandas as pd
import numpy as np


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Takes the raw validated DataFrame and returns a feature-enriched copy.
    Doesn't modify the input in place.
    """
    df = df.copy()

    # --- Inventory cushion ---
    # How many days of demand can we cover with current stock?
    daily_demand = df["demand_last_30d"] / 30
    daily_demand = daily_demand.replace(0, np.nan)  # avoid divide-by-zero

    df["days_of_supply"] = df["on_hand_qty"] / daily_demand

    # Cushion over safety stock (negative = already below safety stock)
    df["inventory_cushion"] = df["on_hand_qty"] - df["safety_stock_qty"]

    # --- Reorder point (compute if not supplied) ---
    if "reorder_point" not in df.columns:
        # Classic formula: avg daily demand * lead time + safety stock
        df["reorder_point"] = (daily_demand * df["avg_lead_time_days"]) + df["safety_stock_qty"]

    df["below_reorder"] = (df["on_hand_qty"] < df["reorder_point"]).astype(int)

    # --- Demand volatility (coefficient of variation across windows) ---
    demand_cols = [c for c in ["demand_last_30d", "demand_last_60d", "demand_last_90d"] if c in df.columns]

    if len(demand_cols) >= 2:
        demand_matrix = df[demand_cols]
        df["rolling_demand_mean"] = demand_matrix.mean(axis=1)
        df["rolling_demand_std"]  = demand_matrix.std(axis=1)
        df["rolling_demand_cv"]   = (
            df["rolling_demand_std"] / df["rolling_demand_mean"].replace(0, np.nan)
        )
    else:
        # Can only estimate CV from single period — less reliable
        df["rolling_demand_cv"] = np.nan
        print("⚠️  Only one demand period available. Demand CV feature will be null.")

    # --- Lead time trend ---
    if "lead_time_last_month" in df.columns:
        df["lead_time_delta"] = df["avg_lead_time_days"] - df["lead_time_last_month"]
        df["lead_time_trending_up"] = (df["lead_time_delta"] > 0).astype(int)
    else:
        df["lead_time_delta"] = 0
        df["lead_time_trending_up"] = 0

    # --- Simple threshold risk label (used for training if no labels exist) ---
    # A SKU is "at risk" if:
    #   - on hand < reorder point, OR
    #   - days of supply < lead time (will run out before restock arrives)
    df["at_risk"] = (
        (df["below_reorder"] == 1) |
        (df["days_of_supply"] < df["avg_lead_time_days"])
    ).astype(int)

    return df


FEATURE_COLS = [
    "days_of_supply",
    "inventory_cushion",
    "below_reorder",
    "rolling_demand_cv",
    "lead_time_delta",
    "lead_time_trending_up",
    "avg_lead_time_days",
    "demand_last_30d",
]
