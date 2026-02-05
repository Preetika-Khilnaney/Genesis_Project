from src.ai.artha_ai_layer import ArthaIAILayer
import os

if __name__ == "__main__":
    ai_layer = ArthaIAILayer()

    csv_path = "data/raw/arthaIQ_ai_layer_synth.csv"
    model_path = "artha_ai_artifacts.pkl"

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found at {csv_path}")

    ai_layer.train(csv_path, save_path=model_path)
