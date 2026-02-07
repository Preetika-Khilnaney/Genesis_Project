import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath('.'))

from src.ai.artha_ai_layer import ArthaIAILayer

if __name__ == "__main__":
    ai_layer = ArthaIAILayer()

    csv_path = "data/raw/arthaIQ_ai_layer_synth.csv"
    model_path = "artha_ai_artifacts.pkl"

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found at {csv_path}")

    print("=" * 80)
    print("TRAINING AI LAYER")
    print("=" * 80)
    ai_layer.train(csv_path, save_path=model_path)
    print("\n✅ AI Layer training complete!")
    print(f"✅ Model saved to: {model_path}")
