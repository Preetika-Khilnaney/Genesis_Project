"""
Test Script - ArthaIQ Decision Pipeline with Cost & Efficiency Metrics
Demonstrates output for different customer scenarios
"""

import numpy as np
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.abspath('.'))

from src.ai.artha_ai_layer import ArthaIAILayer
from src.orchestration.decision_pipeline import ArthaIQDecisionPipeline


def print_separator(title=""):
    print("\n" + "=" * 80)
    if title:
        print(f"{title:^80}")
        print("=" * 80)


def print_decision(customer_name, decision):
    """Print formatted decision output"""
    print_separator(f"CUSTOMER: {customer_name}")

    ai = decision["ai_layer"]
    q = decision["quantum_layer"]
    cost = decision["cost_metrics"]
    opt = decision["optimization"]
    rec = decision["recovery_projection"]

    # AI Layer
    print("\n📊 AI LAYER OUTPUTS")
    print("-" * 80)
    print(f"Risk Score:              {ai['risk_score']:.4f}")
    print(f"Risk Category:           {ai['risk_category']}")
    print(f"Payment Probability:     {ai['payment_probability']:.2%}")
    print(f"Expected Delay:          {ai['expected_delay_days']:.1f} days")

    # Quantum Layer
    print("\n🔬 QUANTUM BEHAVIORAL STATE")
    print("-" * 80)
    print(f"WILLING:      {q['psi'][0]:.2%}  {'█' * int(q['psi'][0] * 50)}")
    print(f"CONSTRAINED:  {q['psi'][1]:.2%}  {'█' * int(q['psi'][1] * 50)}")
    print(f"AVOIDANT:     {q['psi'][2]:.2%}  {'█' * int(q['psi'][2] * 50)}")
    print(f"\nDominant State:          {q['dominant_state']}")
    print(f"Quantum Stress Index:    {decision['quantum_stress']:.4f}")
    print(f"Final Risk Band:         {decision['final_risk_band']}")

    # Recommended Action
    print("\n🎯 RECOMMENDED ACTION")
    print("-" * 80)
    print(f"Action: {decision['recommended_action']}")

    # Cost & Efficiency Metrics
    print("\n💰 COST & EFFICIENCY METRICS")
    print("-" * 80)
    print(f"Operational Cost:        ₹{cost['action_cost']:.2f}")
    print(f"Expected Recovery:       ₹{cost['expected_recovery']:,.2f}")
    print(f"Net Value:               ₹{cost['net_value']:,.2f}")
    print(f"ROI:                     {cost['roi']:,.1f}%")
    print(f"Cost Efficiency Score:   {cost['cost_efficiency_score']:.2f}x")
    print(f"Action Effectiveness:    {cost['action_effectiveness']:.2%}")

    # Optimization vs Baseline
    print("\n⚖️  OPTIMIZATION vs BASELINE")
    print("-" * 80)
    print(f"Baseline Action:         {opt['baseline_action']}")
    print(f"Baseline Cost:           ₹{opt['baseline_cost']:.2f}")
    print(f"💡 Cost Savings:          ₹{opt['cost_savings']:.2f}")
    print(f"💡 Cost Reduction:        {opt['cost_reduction_pct']:.1f}%")
    print(f"Baseline Recovery:       ₹{opt['baseline_expected_recovery']:,.2f}")
    print(f"💡 Recovery Improvement:  ₹{opt['recovery_improvement']:,.2f}")
    print(f"💡 Recovery Boost:        {opt['recovery_improvement_pct']:.1f}%")

    # Recovery Projection
    print("\n📈 RECOVERY PROJECTION")
    print("-" * 80)
    print(f"Expected Amount:         ₹{rec['expected_amount']:,.2f}")
    print(f"Outstanding Balance:     ₹{rec['outstanding_balance']:,.2f}")
    print(f"Recovery Rate:           {rec['recovery_rate']:.1f}%")
    print(f"Expected in Days:        {rec['expected_recovery_days']:.1f}")

    print("\n" + "=" * 80)


def main():
    print_separator("ARTHAIQ DECISION PIPELINE - TEST EXAMPLES")
    print("\nLoading models...")

    # Load AI Layer
    ai_layer = ArthaIAILayer()
    try:
        ai_layer.load_model("artha_ai_artifacts.pkl")
        print("✅ AI Layer loaded successfully")
    except FileNotFoundError:
        print("❌ Model not found. Please train first:")
        print("   python scripts/train_ai_layer.py")
        return

    # Load QBEL params
    try:
        qbel_params = np.load("data/processed/qbel_params.npy")
        print("✅ QBEL parameters loaded successfully")
    except FileNotFoundError:
        print("❌ QBEL parameters not found. Please train first:")
        print("   python scripts/train_qbel.py")
        return

    # Initialize pipeline
    pipeline = ArthaIQDecisionPipeline(
        ai_layer=ai_layer,
        qbel_params=qbel_params
    )
    print("✅ Pipeline initialized\n")

    # ============================================================
    # TEST SCENARIO 1: Low-Risk, Willing Customer
    # ============================================================
    customer_1 = {
        "customer_id": "CUST001",
        "emi_amount": 5000,
        "outstanding_balance": 50000,
        "current_dpd": 3,
        "missed_emi_6m": 0,
        "on_time_payment_ratio_12m": 0.95,
        "dpd_trend_slope_30d": -0.1,
        "response_rate": 1.0,
        "broken_ptp_count_90d": 0,
        "credit_score": 750,
        "payment_date_variance_days": 2,
        "loan_amount_original": 100000,
        "tenure_months": 24,
        "tenure_remaining_months": 12,
        "interest_rate_annual": 0.12
    }

    decision_1 = pipeline.run(customer_1)
    print_decision("Scenario 1: Low-Risk, Willing Customer", decision_1)

    # ============================================================
    # TEST SCENARIO 2: Medium-Risk, Constrained Customer
    # ============================================================
    customer_2 = {
        "customer_id": "CUST002",
        "emi_amount": 8000,
        "outstanding_balance": 120000,
        "current_dpd": 25,
        "missed_emi_6m": 2,
        "on_time_payment_ratio_12m": 0.65,
        "dpd_trend_slope_30d": 0.5,
        "response_rate": 0.6,
        "broken_ptp_count_90d": 1,
        "credit_score": 650,
        "payment_date_variance_days": 15,
        "loan_amount_original": 200000,
        "tenure_months": 36,
        "tenure_remaining_months": 24,
        "interest_rate_annual": 0.15
    }

    decision_2 = pipeline.run(customer_2)
    print_decision("Scenario 2: Medium-Risk, Constrained Customer", decision_2)

    # ============================================================
    # TEST SCENARIO 3: High-Risk, Avoidant Customer
    # ============================================================
    customer_3 = {
        "customer_id": "CUST003",
        "emi_amount": 12000,
        "outstanding_balance": 250000,
        "current_dpd": 60,
        "missed_emi_6m": 5,
        "on_time_payment_ratio_12m": 0.3,
        "dpd_trend_slope_30d": 1.2,
        "response_rate": 0.1,
        "broken_ptp_count_90d": 4,
        "credit_score": 550,
        "payment_date_variance_days": 45,
        "loan_amount_original": 300000,
        "tenure_months": 48,
        "tenure_remaining_months": 36,
        "interest_rate_annual": 0.18
    }

    decision_3 = pipeline.run(customer_3)
    print_decision("Scenario 3: High-Risk, Avoidant Customer", decision_3)

    # ============================================================
    # TEST SCENARIO 4: Very Low-Risk, No Action Needed
    # ============================================================
    customer_4 = {
        "customer_id": "CUST004",
        "emi_amount": 3000,
        "outstanding_balance": 30000,
        "current_dpd": 1,
        "missed_emi_6m": 0,
        "on_time_payment_ratio_12m": 1.0,
        "dpd_trend_slope_30d": -0.5,
        "response_rate": 1.0,
        "broken_ptp_count_90d": 0,
        "credit_score": 800,
        "payment_date_variance_days": 1,
        "loan_amount_original": 50000,
        "tenure_months": 18,
        "tenure_remaining_months": 6,
        "interest_rate_annual": 0.10
    }

    decision_4 = pipeline.run(customer_4)
    print_decision("Scenario 4: Very Low-Risk, No Action Needed", decision_4)

    # ============================================================
    # COMPARATIVE SUMMARY
    # ============================================================
    print_separator("COMPARATIVE SUMMARY")

    scenarios = [
        ("Scenario 1 (Low-Risk, Willing)", decision_1),
        ("Scenario 2 (Medium-Risk, Constrained)", decision_2),
        ("Scenario 3 (High-Risk, Avoidant)", decision_3),
        ("Scenario 4 (Very Low-Risk)", decision_4)
    ]

    print("\n{:<40} {:>12} {:>10} {:>10} {:>12}".format(
        "Scenario", "Action", "Cost (₹)", "Recovery", "Savings (₹)"
    ))
    print("-" * 85)

    total_cost = 0
    total_recovery = 0
    total_savings = 0

    for name, decision in scenarios:
        action = decision["recommended_action"]
        cost = decision["cost_metrics"]["action_cost"]
        recovery = decision["cost_metrics"]["expected_recovery"]
        savings = decision["optimization"]["cost_savings"]

        total_cost += cost
        total_recovery += recovery
        total_savings += savings

        print("{:<40} {:>12} {:>10.2f} {:>10,.0f} {:>12.2f}".format(
            name, action, cost, recovery, savings
        ))

    print("-" * 85)
    print("{:<40} {:>12} {:>10.2f} {:>10,.0f} {:>12.2f}".format(
        "TOTAL", "", total_cost, total_recovery, total_savings
    ))

    print("\n📊 KEY INSIGHTS:")
    print(f"   • Total Cost (ArthaIQ):      ₹{total_cost:.2f}")
    print(f"   • Total Cost (Traditional):  ₹{sum(d['optimization']['baseline_cost'] for _, d in scenarios):.2f}")
    print(f"   • Total Savings:             ₹{total_savings:.2f}")
    print(f"   • Total Expected Recovery:   ₹{total_recovery:,.2f}")
    print(f"   • Average ROI:               {np.mean([d['cost_metrics']['roi'] for _, d in scenarios]):,.0f}%")
    print(f"   • Cost Reduction:            {total_savings / sum(d['optimization']['baseline_cost'] for _, d in scenarios) * 100:.1f}%")

    print("\n" + "=" * 80)
    print("✅ TEST COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
