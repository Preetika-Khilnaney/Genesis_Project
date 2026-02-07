import sys
import os
import numpy as np

sys.path.insert(0, os.path.abspath('.'))

from src.ai.artha_ai_layer import ArthaIAILayer
from src.orchestration.decision_pipeline import ArthaIQDecisionPipeline


def main():
    print("=" * 80)
    print("ARTHAIQ - QBEL IMPROVEMENT TEST")
    print("=" * 80)

    print("\nLoading trained models...")
    ai_layer = ArthaIAILayer()
    ai_layer.load_model("artha_ai_artifacts.pkl")
    qbel_params = np.load("data/processed/qbel_params.npy")

    pipeline = ArthaIQDecisionPipeline(
        ai_layer=ai_layer,
        qbel_params=qbel_params
    )

    customers = [
        {
            "name": "Good Customer (Low Risk)",
            "current_dpd": 2,
            "missed_emi_6m": 0,
            "on_time_payment_ratio_12m": 0.95,
            "dpd_trend_slope_30d": -0.1,
            "response_rate": 1.0,
            "broken_ptp_count_90d": 0,
            "emi_amount": 4500,
            "outstanding_balance": 45000
        },
        {
            "name": "Struggling Customer (Medium Risk)",
            "current_dpd": 22,
            "missed_emi_6m": 2,
            "on_time_payment_ratio_12m": 0.65,
            "dpd_trend_slope_30d": 0.4,
            "response_rate": 0.65,
            "broken_ptp_count_90d": 1,
            "emi_amount": 9500,
            "outstanding_balance": 180000
        },
        {
            "name": "High-Risk Customer (Avoidant)",
            "current_dpd": 68,
            "missed_emi_6m": 5,
            "on_time_payment_ratio_12m": 0.25,
            "dpd_trend_slope_30d": 1.8,
            "response_rate": 0.08,
            "broken_ptp_count_90d": 4,
            "emi_amount": 15000,
            "outstanding_balance": 285000
        }
    ]

    print("\n" + "=" * 80)
    print("QBEL BEHAVIORAL STATE ANALYSIS")
    print("=" * 80)

    for customer in customers:
        decision = pipeline.run(customer)
        q = decision["quantum_layer"]

        print(f"\n{customer['name']}:")
        print(
            "  Raw QBEL features: "
            f"dpd={customer['current_dpd']}, "
            f"missed_emi_6m={customer['missed_emi_6m']}, "
            f"on_time_ratio={customer['on_time_payment_ratio_12m']:.2f}, "
            f"dpd_trend={customer['dpd_trend_slope_30d']:.2f}, "
            f"response={customer['response_rate']:.2f}, "
            f"broken_ptp={customer['broken_ptp_count_90d']}"
        )
        print(f"  WILLING:      {q['psi'][0]:>6.1%}")
        print(f"  CONSTRAINED:  {q['psi'][1]:>6.1%}")
        print(f"  AVOIDANT:     {q['psi'][2]:>6.1%}")
        print(f"  >> Dominant: {q['dominant_state']}")
        print(f"  >> Action: {decision['recommended_action']}")
        print(f"  >> Cost Savings: Rs.{decision['optimization']['cost_savings']:.2f}")

    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
