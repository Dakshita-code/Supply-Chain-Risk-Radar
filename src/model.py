"""
model.py
--------
Train and evaluate the stockout risk classifier.

Run directly:
    python src/model.py --data data/sample_inventory.csv

Or import train() / predict() from other modules.
"""

import argparse
import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib

from ingest import load
from features import add_features, FEATURE_COLS


MODEL_PATH = Path("output/risk_model.pkl")


def train(df: pd.DataFrame, save: bool = True) -> RandomForestClassifier:
    """
    Train a Random Forest on the engineered features.
    Returns the fitted model (and saves it to disk by default).
    """
    df = add_features(df)

    available_features = [c for c in FEATURE_COLS if c in df.columns]
    X = df[available_features].fillna(0)
    y = df["at_risk"]

    if y.nunique() < 2:
        raise ValueError(
            "All SKUs have the same risk label — check your data. "
            "There's nothing for the model to learn from."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Random Forest — n_estimators=200, max_depth=8 worked best in my testing
    # Logistic Regression is faster but misses nonlinear patterns in lead time spikes
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=3,
        class_weight="balanced",  # important: at-risk SKUs are the minority class
        random_state=42,
        n_jobs=-1,
    )

    model.fit(X_train, y_train)

    # Evaluation
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    print("\n── Model Evaluation ──────────────────────────")
    print(classification_report(y_test, y_pred, target_names=["Safe", "At Risk"]))
    print(f"ROC-AUC: {roc_auc_score(y_test, y_prob):.3f}")

    # Feature importance
    importance = pd.Series(model.feature_importances_, index=available_features)
    print("\n── Feature Importance ────────────────────────")
    print(importance.sort_values(ascending=False).round(3).to_string())

    if save:
        MODEL_PATH.parent.mkdir(exist_ok=True)
        joblib.dump({"model": model, "features": available_features}, MODEL_PATH)
        print(f"\n✅ Model saved to {MODEL_PATH}")

    return model


def predict(df: pd.DataFrame) -> pd.DataFrame:
    """
    Load saved model and return risk scores for each SKU.
    Returns original df with two new columns: risk_score and risk_label.
    """
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"No saved model at {MODEL_PATH}. Run model.py --data <file> first."
        )

    saved = joblib.load(MODEL_PATH)
    model = saved["model"]
    features = saved["features"]

    df = add_features(df)
    X = df[[f for f in features if f in df.columns]].fillna(0)

    df["risk_score"] = model.predict_proba(X)[:, 1]
    df["risk_label"] = model.predict(X).astype(bool)
    df = df.sort_values("risk_score", ascending=False)

    return df


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train supply chain risk classifier")
    parser.add_argument("--data", required=True, help="Path to inventory CSV or Excel file")
    args = parser.parse_args()

    df = load(args.data)
    train(df)
