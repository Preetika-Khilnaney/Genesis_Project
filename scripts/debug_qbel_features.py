"""
Debug QBEL - Check why behavioral states are identical
"""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))

import numpy as np
import pandas as pd
from src.preprocessing.scaler import scale_features

# Load the test customers
customers = [
    {
        "name": "Good Customer",
        "current_dpd": 2,
        "missed_emi_6m": 0,
        "on_time_payment_ratio_12m": 0.95,
        "dpd_trend_slope_30d": -0.1,
        "response_rate": 1.0,
        "broken_ptp_count_90d": 0,
    },
    {
        "name": "Struggling Customer",
        "current_dpd": 22,
        "missed_emi_6m": 2,
        "on_time_payment_ratio_12m": 0.65,
        "dpd_trend_slope_30d": 0.4,
        "response_rate": 0.65,
        "broken_ptp_count_90d": 1,
    },
    {
        "name": "High-Risk Customer",
        "current_dpd": 68,
        "missed_emi_6m": 5,
        "on_time_payment_ratio_12m": 0.25,
        "dpd_trend_slope_30d": 1.8,
        "response_rate": 0.08,
        "broken_ptp_count_90d": 4,
    }
]

print("=" * 80)
print("QBEL FEATURE DEBUG")
print("=" * 80)

df = pd.DataFrame(customers)

features = [
    "current_dpd",
    "missed_emi_6m",
    "on_time_payment_ratio_12m",
    "dpd_trend_slope_30d",
    "response_rate",
    "broken_ptp_count_90d",
]

print("\n📊 RAW FEATURES:")
print(df[features].to_string())

print("\n🔄 After MinMax Scaling:")
X_scaled = scale_features(df, features, method='minmax')
for i, name in enumerate([c['name'] for c in customers]):
    print(f"\n{name}:")
    for j, feat in enumerate(features):
        print(f"  {feat:40s}: {X_scaled[i, j]:.4f}")

# Check if features are too similar
print("\n📈 FEATURE VARIANCE ANALYSIS:")
for j, feat in enumerate(features):
    variance = np.var(X_scaled[:, j])
    mean = np.mean(X_scaled[:, j])
    print(f"{feat:40s}: mean={mean:.4f}, var={variance:.4f}")

print("\n" + "=" * 80)
