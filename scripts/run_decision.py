def main():
    import os
    import sys
    sys.path.insert(0, os.path.abspath('.'))
    from src.ai.artha_ai_layer import ArthaIAILayer
    from src.orchestration.decision_pipeline import ArthaIQDecisionPipeline
    import numpy as np
    import pandas as pd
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
    csv_path = "data/raw/arthaIQ_ai_layer_synth.csv"
    df = pd.read_csv(csv_path)
    new_customer = df.iloc[0].to_dict()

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

    print("\n" + "=" * 80)
    print("ARTHAIQ DECISION INTELLIGENCE REPORT")
    print("=" * 80)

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

    print(f"\nDominant State: {q['dominant_state']}")
    print(f"Quantum Stress Index: {decision['quantum_stress']:.4f}")
    print(f"Final Risk Band: {decision['final_risk_band']}")

    # ---------------- Action ----------------
    print("\n" + "=" * 80)
    print("RECOMMENDED ACTION")
    print("=" * 80)
    print(f"Action: {decision['recommended_action']}")

    # ---------------- NEW: Cost & Efficiency Metrics ----------------
    cost = decision["cost_metrics"]
    opt = decision["optimization"]
    rec = decision["recovery_projection"]

    print("\n" + "=" * 80)
    print("💰 COST & EFFICIENCY METRICS")
    print("=" * 80)

    print(f"\nOperational Cost:        ₹{cost['action_cost']:.2f}")
    print(f"Expected Recovery:       ₹{cost['expected_recovery']:.2f}")
    print(f"Net Value:               ₹{cost['net_value']:.2f}")
    print(f"ROI:                     {cost['roi']:.2f}%")
    print(f"Cost Efficiency Score:   {cost['cost_efficiency_score']:.2f}x")
    print(f"Action Effectiveness:    {cost['action_effectiveness']:.2f}")

    print("\n" + "-" * 80)
    print("OPTIMIZATION vs BASELINE")
    print("-" * 80)
    print(f"Baseline Action:         {opt['baseline_action']}")
    print(f"Baseline Cost:           ₹{opt['baseline_cost']:.2f}")
    print(f"💡 Cost Savings:          ₹{opt['cost_savings']:.2f}")
    print(f"💡 Cost Reduction:        {opt['cost_reduction_pct']:.2f}%")
    print(f"Baseline Recovery:       ₹{opt['baseline_expected_recovery']:.2f}")
    print(f"💡 Recovery Improvement:  ₹{opt['recovery_improvement']:.2f}")
    print(f"💡 Recovery Boost:        {opt['recovery_improvement_pct']:.2f}%")

    print("\n" + "-" * 80)
    print("RECOVERY PROJECTION")
    print("-" * 80)
    print(f"Expected Amount:         ₹{rec['expected_amount']:.2f}")
    print(f"Outstanding Balance:     ₹{rec['outstanding_balance']:.2f}")
    print(f"Recovery Rate:           {rec['recovery_rate']:.2f}%")
    print(f"Expected in Days:        {rec['expected_recovery_days']:.2f}")

    print("\n" + "=" * 80)

    # ---------------- Action Scores ----------------
    if "action_scores" in decision:
        print("\nAction scores:")
        for action, score in decision["action_scores"].items():
            print(f"{action:<20} : {score:.4f}")

if __name__ == "__main__":
    main()
