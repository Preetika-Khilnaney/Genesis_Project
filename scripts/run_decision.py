def main():
    from src.ai.artha_ai_layer import ArthaIAILayer
    from src.orchestration.decision_pipeline import ArthaIQDecisionPipeline
    import numpy as np
    print(">>> run_decision.py MODULE LOADED")

    # --------------------------------------------------
    # Load AI Layer
    # --------------------------------------------------
    ai_layer = ArthaIAILayer()
    ai_layer.load_model("artha_ai_artifacts.pkl")

    # --------------------------------------------------
    # Load QBEL params
    # --------------------------------------------------
    qbel_params = np.load("data/processed/qbel_params.npy")

    # --------------------------------------------------
    # Sample customer
    # --------------------------------------------------
    new_customer = {
        "current_dpd": 5,
        "missed_emi_6m": 1,
        "on_time_payment_ratio_12m": 0.9,
        "dpd_trend_slope_30d": 0.0,
        "response_rate": 1.0,
        "broken_ptp_count_90d": 0,
        # plus all other AI-layer fields...
    }

    # --------------------------------------------------
    # Run pipeline
    # --------------------------------------------------
    pipeline = ArthaIQDecisionPipeline(
        ai_layer=ai_layer,
        qbel_params=qbel_params
    )

    decision = pipeline.run(new_customer)

    ai = decision["ai_layer"]
    q = decision["quantum_layer"]

    # ==================================================
    # PRINT OUTPUT (YOUR DESIRED FORMAT)
    # ==================================================

    print("\n--- AI Layer Outputs ---")
    print(f"Risk Score:              {ai['risk_score']:.4f}")
    print(f"Risk Category:           {ai['risk_category']}")
    print(f"Payment Probability:     {ai['payment_probability']:.4f}")
    print(f"Expected Payment Delay:  {ai['expected_delay_days']:.2f} days")
    print("------------------------\n")

    # ---------------- Quantum Basis ----------------
    print("Quantum basis probabilities:")
    for basis, prob in q["basis_probs"].items():
        print(f"P(|{basis}>) = {prob:.4f}")

    # ---------------- Psi Vector ----------------
    print("\nBehavioral ψ vector:")
    print(f"WILLING      : {q['psi'][0]:.4f}")
    print(f"CONSTRAINED  : {q['psi'][1]:.4f}")
    print(f"AVOIDANT     : {q['psi'][2]:.4f}")

    # ---------------- Action ----------------
    print("\nRecommended action:")
    print(decision["recommended_action"])

    # ---------------- Action Scores ----------------
    if "action_scores" in decision:
        print("\nAction scores:")
        for action, score in decision["action_scores"].items():
            print(f"{action:<20} : {score:.4f}")

if __name__ == "__main__":
    main()