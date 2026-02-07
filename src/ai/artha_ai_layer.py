import pandas as pd
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder
import joblib
import os


class ArthaIAILayer:
    """
    ArthaIQ Classical AI Layer

    Outputs:
    - risk_score                (float)
    - risk_category             (Low / Medium / High Risk)
    - payment_probability       (float, 0–1)
    - expected_delay_days       (float)

    This layer is intentionally deterministic and explainable.
    """

    def __init__(self):
        # Core models
        self.risk_model = GradientBoostingRegressor(
            n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42
        )
        self.prob_model = GradientBoostingRegressor(
            n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42
        )
        self.time_model = GradientBoostingRegressor(
            n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42
        )

        # Artifacts
        self.encoders = {}
        self.feature_columns = []
        self.drop_cols = []

    # ---------------------------------------------------------
    # Preprocessing
    # ---------------------------------------------------------
    def preprocess_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardize dates and compute months_on_book."""
        for col in ["snapshot_date", "origination_date"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)

        if {"snapshot_date", "origination_date"}.issubset(df.columns):
            df["months_on_book"] = (
                (df["snapshot_date"].dt.year - df["origination_date"].dt.year) * 12
                + (df["snapshot_date"].dt.month - df["origination_date"].dt.month)
            )
            df["months_on_book"] = df["months_on_book"].fillna(0).astype(int)

        return df

    # ---------------------------------------------------------
    # Training
    # ---------------------------------------------------------
    def train(self, data_path: str, save_path: str = "artha_ai_artifacts.pkl"):
        if not os.path.exists(data_path):
            raise FileNotFoundError(f"Training data not found: {data_path}")

        print(f"Loading training data from {data_path}")
        df = pd.read_csv(data_path)
        df = self.preprocess_dates(df)

        phone_col = "Phone Number" if "Phone Number" in df.columns else "Mobile Number"

        target_risk = "risk_score"
        target_prob = "prob_payment_30d_proxy"
        target_time = "avg_payment_delay_days_6m"

        self.drop_cols = [
            "customer_id",
            "account_id",
            phone_col,
            "snapshot_date",
            "origination_date",
            "risk_bucket",
            target_risk,
            target_prob,
            target_time,
        ]

        # Encode categoricals
        categorical_cols = df.select_dtypes(include=["object"]).columns
        categorical_cols = [c for c in categorical_cols if c not in self.drop_cols]

        for col in categorical_cols:
            le = LabelEncoder()
            df[col] = df[col].astype(str)
            df[col] = le.fit_transform(df[col])
            self.encoders[col] = le

        X = df.drop(columns=self.drop_cols, errors="ignore")
        self.feature_columns = X.columns.tolist()

        print(f"Training on {X.shape[0]} rows, {X.shape[1]} features")

        if target_risk in df:
            self.risk_model.fit(X, df[target_risk])

        if target_prob in df:
            self.prob_model.fit(X, df[target_prob])

        if target_time in df:
            self.time_model.fit(X, df[target_time])

        joblib.dump(
            {
                "risk_model": self.risk_model,
                "prob_model": self.prob_model,
                "time_model": self.time_model,
                "encoders": self.encoders,
                "feature_columns": self.feature_columns,
                "drop_cols": self.drop_cols,
            },
            save_path,
        )

        print(f"AI layer trained and saved to {save_path}")

    # ---------------------------------------------------------
    # Load
    # ---------------------------------------------------------
    def load_model(self, model_path: str = "artha_ai_artifacts.pkl"):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")

        artifacts = joblib.load(model_path)
        self.risk_model = artifacts["risk_model"]
        self.prob_model = artifacts["prob_model"]
        self.time_model = artifacts["time_model"]
        self.encoders = artifacts["encoders"]
        self.feature_columns = artifacts["feature_columns"]
        self.drop_cols = artifacts["drop_cols"]

        print("Models loaded successfully.")

    # ---------------------------------------------------------
    # Prediction
    # ---------------------------------------------------------
    def predict(self, new_data):
        """
        Predicts AI signals for a single customer.

        Returns (dict):
        {
            risk_score: float,
            risk_category: str,
            payment_probability: float,
            expected_delay_days: float
        }
        """
        if isinstance(new_data, dict):
            df = pd.DataFrame([new_data])
        else:
            df = new_data.copy()

        df = self.preprocess_dates(df)

        # Encode categoricals safely
        for col, le in self.encoders.items():
            if col in df.columns:
                df[col] = df[col].astype(str)
                df[col] = df[col].apply(
                    lambda x: le.transform([x])[0] if x in le.classes_ else 0
                )

        # Ensure feature alignment
        for col in self.feature_columns:
            if col not in df.columns:
                df[col] = 0

        X = df[self.feature_columns]

        risk_score = float(self.risk_model.predict(X)[0])

        try:
            payment_prob = float(self.prob_model.predict(X)[0])
        except Exception:
            payment_prob = 0.0

        try:
            expected_delay = float(self.time_model.predict(X)[0])
        except Exception:
            expected_delay = 0.0

        # Risk categorization
        if risk_score < 0.3:
            risk_category = "Low Risk"
        elif risk_score < 0.6:
            risk_category = "Medium Risk"
        else:
            risk_category = "High Risk"

        # ✅ FINAL, STABLE OUTPUT CONTRACT
        return {
            "risk_score": risk_score,
            "risk_category": risk_category,
            "payment_probability": payment_prob,
            "expected_delay_days": expected_delay,
        }
