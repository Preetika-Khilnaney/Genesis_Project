import numpy as np

RISK_TO_PSI = {
    "Low":    np.array([0.70, 0.25, 0.05]),
    "Medium": np.array([0.45, 0.40, 0.15]),
    "High":   np.array([0.20, 0.35, 0.45]),
}

def map_risk_bucket(series):
    return np.vstack(series.map(RISK_TO_PSI))
