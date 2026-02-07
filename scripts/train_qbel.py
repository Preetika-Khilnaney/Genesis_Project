import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath('.'))

import numpy as np
from src.quantum.qbel_model import QBELModel, create_behavioral_labels
from src.preprocessing.data_loader import load_csv
from src.preprocessing.scaler import scale_features
import json

if __name__ == "__main__":

    csv_path = "data/raw/arthaIQ_ai_layer_synth.csv"
    save_path = "data/processed/qbel_params.npy"

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    print("=" * 80)
    print("TRAINING QUANTUM BEHAVIORAL ENCODING LAYER (QBEL)")
    print("=" * 80)
    print("\n🔄 Loading data...")
    df = load_csv(csv_path)

    # Behavioral features (interaction and payment patterns)
    features = [
        "current_dpd",
        "missed_emi_6m",
        "on_time_payment_ratio_12m",
        "dpd_trend_slope_30d",
        "response_rate",
        "broken_ptp_count_90d",
    ]

    # Save feature scaling params for inference
    feature_mins = df[features].min().tolist()
    feature_maxs = df[features].max().tolist()

    print(f"\n📊 Creating supervised behavioral labels...")
    y_labels = create_behavioral_labels(df)

    # Optional subsampling for faster training
    rng = np.random.default_rng(42)
    sample_size = int(os.getenv("QBEL_SAMPLE_SIZE", "500"))
    if sample_size < len(df):
        sample_idx = rng.choice(len(df), size=sample_size, replace=False)
        df = df.iloc[sample_idx].reset_index(drop=True)
        y_labels = y_labels[sample_idx]
        print(f"\n⚡ Using subsample of {sample_size} rows for faster training")

    X = scale_features(df, features)

    print(f"\n📈 Feature statistics:")
    print(f"  Shape: {X.shape}")
    print(f"  Min: {X.min():.4f}, Max: {X.max():.4f}, Mean: {X.mean():.4f}")

    print(f"\n🔬 Initializing QBEL model (2 qubits, 3 layers for better capacity)...")
    qbel = QBELModel(n_qubits=2, n_layers=3, seed=42)

    steps = int(os.getenv("QBEL_STEPS", "80"))
    print(f"\n🎯 Training with SUPERVISED learning ({steps} steps)...")
    print("This will learn to map customer behavior to WILLING/CONSTRAINED/AVOIDANT states\n")
    params = qbel.train(X, steps=steps, y_labels=y_labels, method='COBYLA')

    os.makedirs("data/processed", exist_ok=True)
    np.save(save_path, params)

    meta_path = "data/processed/qbel_meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump({
            "n_qubits": 2,
            "n_layers": 3,
            "feature_cols": features,
            "feature_mins": feature_mins,
            "feature_maxs": feature_maxs
        }, f, indent=2)

    print(f"\n✅ Quantum parameters saved to {save_path}")
    print(f"✅ QBEL metadata saved to {meta_path}")
    print("✅ QBEL training complete!")
    print("\n" + "=" * 80)
