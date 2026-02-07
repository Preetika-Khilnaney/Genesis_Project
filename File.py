import numpy as np
import pandas as pd

from src.preprocessing.feature_scaler import FeatureScaler
from src.preprocessing.data_loader import load_csv
from src.quantum.qbel_model import QBELModel

# Load data
df = load_csv("data/raw/arthaIQ_ai_layer_synth.csv")

FEATURES = [
    "current_dpd","missed_emi_6m","on_time_payment_ratio_12m",
    "dpd_trend_slope_30d","response_rate","broken_ptp_count_90d",
    "credit_score","outstanding_balance"
]

scaler = FeatureScaler()
X = scaler.fit_transform(df[FEATURES])

# Load model
model = QBELModel(n_qubits=2, n_layers=2)

# TEMP: load trained params manually (we’ll persist them properly next)
params = np.random.uniform(0, 2*np.pi, 4)

# Inspect a few customers
for i in range(5):
    psi = model.forward(X[i], params)
    print(i, psi, ["W","C","A"][psi.argmax()])
