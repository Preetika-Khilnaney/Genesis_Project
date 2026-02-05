import numpy as np
from src.quantum.qbel_model import QBELModel
from src.preprocessing.data_loader import load_csv
from src.preprocessing.scaler import scale_features
import os

if __name__ == "__main__":

    csv_path = "data/raw/arthaIQ_ai_layer_synth.csv"
    save_path = "data/processed/qbel_params.npy"

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    print("Loading data...")
    df = load_csv(csv_path)

    features = [
        "current_dpd",
        "missed_emi_6m",
        "on_time_payment_ratio_12m",
        "dpd_trend_slope_30d",
        "response_rate",
        "broken_ptp_count_90d",
    ]

    X = scale_features(df, features)

    print("Training Quantum Behavioral Encoding Layer...")
    qbel = QBELModel(n_qubits=2, n_layers=2)
    params = qbel.train(X, steps=40)

    os.makedirs("data/processed", exist_ok=True)
    np.save(save_path, params)

    print(f"Quantum parameters saved to {save_path}")
